[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('start', 'stop')]
    [string]$Mode,

    [Parameter(Mandatory = $true)]
    [string]$RepoRoot,

    [string]$LegacyServiceName = 'ServerMMO'
)

$ErrorActionPreference = 'Stop'
$RepoRoot = [System.IO.Path]::GetFullPath($RepoRoot)
$ServerRoot = Join-Path $RepoRoot 'server'
$RuntimeRoot = Join-Path $ServerRoot '.runtime'
$TaskName = 'ServerMMO-Repository'
$PropertiesFile = Join-Path $ServerRoot 'server.properties'
$DownloadScript = Join-Path $ServerRoot 'scripts\download-paper.ps1'
$JavaCheck = Join-Path $ServerRoot 'scripts\check-java.ps1'
$PaperJar = Join-Path $ServerRoot 'paper.jar'
$Launcher = Join-Path $ServerRoot 'start.bat'

if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot '.git'))) {
    throw "The runner checkout is not a Git repository: $RepoRoot"
}
New-Item -ItemType Directory -Path $RuntimeRoot -Force | Out-Null

function Get-ServerPort {
    if (-not (Test-Path -LiteralPath $PropertiesFile -PathType Leaf)) {
        throw "Missing server properties: $PropertiesFile"
    }
    $line = Get-Content -LiteralPath $PropertiesFile | Where-Object { $_ -match '^\s*server-port\s*=' } | Select-Object -Last 1
    if ($line -and $line -match '^\s*server-port\s*=\s*(\d+)') { return [int]$Matches[1] }
    return 25565
}

function Test-LocalPort([int]$Port) {
    $client = [System.Net.Sockets.TcpClient]::new()
    try {
        $connect = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        if (-not $connect.AsyncWaitHandle.WaitOne(750)) { return $false }
        $client.EndConnect($connect)
        return $client.Connected
    }
    catch { return $false }
    finally { $client.Dispose() }
}

function Get-RepoTask {
    return Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
}

function Stop-LegacyService {
    if ([string]::IsNullOrWhiteSpace($LegacyServiceName)) { return }
    $service = Get-Service -Name $LegacyServiceName -ErrorAction SilentlyContinue
    if ($null -eq $service -or $service.Status -eq [System.ServiceProcess.ServiceControllerStatus]::Stopped) { return }

    Write-Host "Stopping Paper service '$LegacyServiceName' ..."
    Stop-Service -Name $service.Name -ErrorAction Stop
    $service = Get-Service -Name $service.Name
    $service.WaitForStatus(
        [System.ServiceProcess.ServiceControllerStatus]::Stopped,
        [TimeSpan]::FromSeconds(120))
}

function Stop-RepoServer {
    $port = Get-ServerPort
    $task = Get-RepoTask
    if (Test-LocalPort $port) {
        throw "Paper is still running on port $port. Use the visible Paper console and enter 'stop'; rerun the workflow after the port closes. The runner will not force-kill Paper."
    }

    if ($null -ne $task -and $task.State -eq 'Running') {
        throw 'The Paper console task is still active although the port is closed. Check the visible console and wait for it to exit; the runner will not terminate it.'
    }
}

function Ensure-RepoServerPrerequisites {
    $powershell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
    & $powershell -NoProfile -ExecutionPolicy Bypass -File $JavaCheck -JavaPath 'java' -MinMajor 25
    if ($LASTEXITCODE -ne 0) { throw "Java 25+ preflight failed with exit code $LASTEXITCODE." }

    if (-not (Test-Path -LiteralPath $PaperJar -PathType Leaf)) {
        Write-Host 'Paper jar is missing; downloading and verifying Paper 26.3 ...'
        & $powershell -NoProfile -ExecutionPolicy Bypass -File $DownloadScript -Version '26.3' -Destination $PaperJar
        if ($LASTEXITCODE -ne 0) { throw "Paper download failed with exit code $LASTEXITCODE." }
    }
}

function Register-VisibleConsoleTask {
    if (-not (Test-Path -LiteralPath $Launcher -PathType Leaf)) {
        throw "Repository launcher is missing: $Launcher"
    }

    $identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
    if ($identity.User.Value -eq 'S-1-5-18') {
        throw 'The runner is running as LocalSystem and has no interactive desktop. Start it with run.cmd from the signed-in Windows user session to show the Paper console.'
    }

    $session = Get-CimInstance Win32_ComputerSystem
    if ([string]::IsNullOrWhiteSpace($session.UserName) -or
        $session.UserName -ne $identity.Name) {
        throw "No interactive desktop session matches runner account '$($identity.Name)'. Keep the runner started with run.cmd in the signed-in Windows session."
    }

    $arguments = '/c ""' + $Launcher + '""'
    $action = New-ScheduledTaskAction `
        -Execute $env:ComSpec `
        -Argument $arguments `
        -WorkingDirectory $ServerRoot
    $principal = New-ScheduledTaskPrincipal `
        -UserId $identity.Name `
        -LogonType Interactive `
        -RunLevel Limited
    $settings = New-ScheduledTaskSettingsSet `
        -ExecutionTimeLimit ([TimeSpan]::Zero) `
        -MultipleInstances IgnoreNew `
        -StartWhenAvailable `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries

    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $action `
        -Principal $principal `
        -Settings $settings `
        -Description 'Visible Paper console for the ServerMMO repository checkout.' `
        -Force | Out-Null
}

function Start-RepoServer {
    $port = Get-ServerPort
    $task = Get-RepoTask
    if ($null -ne $task -and $task.State -eq 'Running' -and (Test-LocalPort $port)) {
        Write-Host "Repository Paper is already running on port $port; its visible console is open on the Windows desktop."
        return
    }

    $deadline = (Get-Date).AddSeconds(90)
    while ((Test-LocalPort $port) -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 2 }
    if (Test-LocalPort $port) {
        throw "Port $port remains occupied; refusing to start a second Paper server."
    }

    Register-VisibleConsoleTask
    Start-ScheduledTask -TaskName $TaskName
    Write-Host "Started '$TaskName'. A Paper console window should appear on the Windows desktop. Waiting for port $port ..."

    $startupDeadline = (Get-Date).AddMinutes(6)
    $taskLaunchDeadline = (Get-Date).AddSeconds(45)
    while ((Get-Date) -lt $startupDeadline) {
        if (Test-LocalPort $port) {
            Write-Host "Paper is accepting connections on port $port. Manage it in the visible Paper console."
            return
        }
        $task = Get-RepoTask
        if (($null -eq $task -or $task.State -ne 'Running') -and (Get-Date) -ge $taskLaunchDeadline) {
            $taskInfo = if ($null -ne $task) { Get-ScheduledTaskInfo -TaskName $TaskName -ErrorAction SilentlyContinue } else { $null }
            $result = if ($null -ne $taskInfo) { $taskInfo.LastTaskResult } else { 'no task' }
            throw "Visible Paper console exited before opening port $port (task result: $result). Check the console window on the Windows desktop."
        }
        Start-Sleep -Seconds 3
    }
    throw "Paper did not open port $port within six minutes. Check the visible console window; no process was force-killed."
}

if ($Mode -eq 'stop') {
    Stop-RepoServer
    return
}

Stop-RepoServer
Ensure-RepoServerPrerequisites
Stop-LegacyService
Start-RepoServer
