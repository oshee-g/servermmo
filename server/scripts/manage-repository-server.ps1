[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('start', 'restart', 'stop')]
    [string]$Mode,

    [Parameter(Mandatory = $true)]
    [string]$RepoRoot,

    [string]$LegacyServiceName = 'ServerMMO'
)

$ErrorActionPreference = 'Stop'
$RepoRoot = [System.IO.Path]::GetFullPath($RepoRoot)
$ServerRoot = Join-Path $RepoRoot 'server'
$RuntimeRoot = Join-Path $ServerRoot '.runtime'
$StopRequest = Join-Path $RuntimeRoot 'stop-request'
$StateFile = Join-Path $RuntimeRoot 'state.txt'
$Supervisor = Join-Path $ServerRoot 'scripts\run-repository-server.ps1'
$TaskName = 'ServerMMO-Repository'
$PropertiesFile = Join-Path $ServerRoot 'server.properties'
$DownloadScript = Join-Path $ServerRoot 'scripts\download-paper.ps1'
$PaperJar = Join-Path $ServerRoot 'paper.jar'
$LogFile = Join-Path $RuntimeRoot 'server-console.log'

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

function Wait-RepoStopped([int]$TimeoutSeconds = 180) {
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        $state = ''
        if (Test-Path -LiteralPath $StateFile -PathType Leaf) {
            $state = (Get-Content -LiteralPath $StateFile -Raw).Trim()
        }
        $task = Get-RepoTask
        if ($state -in @('stopped', 'failed') -and ($null -eq $task -or $task.State -ne 'Running')) {
            return
        }
        Start-Sleep -Seconds 2
    }
    throw "Repository server did not stop within $TimeoutSeconds seconds; it was not force-killed. Check '$LogFile'."
}

function Stop-RepoServer {
    $task = Get-RepoTask
    if ($null -eq $task) {
        Write-Host 'Repository server task is not installed.'
        return
    }

    $state = if (Test-Path -LiteralPath $StateFile -PathType Leaf) { (Get-Content -LiteralPath $StateFile -Raw).Trim() } else { '' }
    $portOpen = Test-LocalPort (Get-ServerPort)
    if ($task.State -eq 'Running' -or ($portOpen -and $state -in @('starting', 'running', 'stopping'))) {
        Write-Host 'Requesting a graceful Paper shutdown in the repository checkout ...'
        [System.IO.File]::WriteAllText($StopRequest, 'stop', [System.Text.Encoding]::ASCII)
        Wait-RepoStopped 180
    }
    elseif ($portOpen) {
        throw 'The repository task is not active, but the Minecraft port is open; refusing to start or stop an unmanaged process.'
    }
    else {
        Write-Host "Repository server task is not running (state: $($task.State))."
    }
}

function Stop-LegacyService {
    if ([string]::IsNullOrWhiteSpace($LegacyServiceName)) { return }
    $service = Get-Service -Name $LegacyServiceName -ErrorAction SilentlyContinue
    if ($null -eq $service) {
        Write-Host "No existing Paper service named '$LegacyServiceName'; continuing with repository server."
        return
    }
    if ($service.Status -eq [System.ServiceProcess.ServiceControllerStatus]::Stopped) {
        Write-Host "Existing Paper service '$LegacyServiceName' is already stopped."
        return
    }

    Write-Host "Stopping existing Paper service '$LegacyServiceName' before switching to the repository checkout ..."
    Stop-Service -Name $service.Name -ErrorAction Stop
    $service = Get-Service -Name $service.Name
    $service.WaitForStatus(
        [System.ServiceProcess.ServiceControllerStatus]::Stopped,
        [TimeSpan]::FromSeconds(120))
}

function Register-RepoTask {
    $powershell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
    $arguments = '-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' + $Supervisor + '" -RepoRoot "' + $RepoRoot + '"'
    $action = New-ScheduledTaskAction -Execute $powershell -Argument $arguments -WorkingDirectory $ServerRoot
    $settings = New-ScheduledTaskSettingsSet `
        -ExecutionTimeLimit ([TimeSpan]::Zero) `
        -MultipleInstances IgnoreNew `
        -StartWhenAvailable `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries

    $identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
    if ($identity.User.Value -eq 'S-1-5-18') {
        $principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
    }
    else {
        $principal = New-ScheduledTaskPrincipal -UserId $identity.Name -LogonType S4U -RunLevel Limited
    }

    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $action `
        -Principal $principal `
        -Settings $settings `
        -Description 'Runs Paper from the ServerMMO GitHub Actions repository checkout.' `
        -Force | Out-Null
}

function Ensure-RepoServerPrerequisites {
    $powershell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
    $javaCheck = Join-Path $ServerRoot 'scripts\check-java.ps1'
    & $powershell -NoProfile -ExecutionPolicy Bypass -File $javaCheck -JavaPath 'java' -MinMajor 25
    if ($LASTEXITCODE -ne 0) { throw "Java 25+ preflight failed with exit code $LASTEXITCODE." }

    if (-not (Test-Path -LiteralPath $PaperJar -PathType Leaf)) {
        Write-Host 'Paper jar is missing in the runner checkout; downloading and verifying the latest configured build ...'
        & $powershell -NoProfile -ExecutionPolicy Bypass -File $DownloadScript -Version '26.3' -Destination $PaperJar
        if ($LASTEXITCODE -ne 0) { throw "Paper download failed with exit code $LASTEXITCODE." }
    }
}

function Start-RepoServer {
    $port = Get-ServerPort
    $task = Get-RepoTask
    if ($null -ne $task -and $task.State -eq 'Running') {
        if (Test-LocalPort $port) {
            Write-Host "Repository Paper is already listening on port $port."
            return
        }
        throw "The repository server task is already running but port $port is not accepting connections; use restart-repository-server to replace it safely."
    }

    $portWaitDeadline = (Get-Date).AddSeconds(90)
    while ((Test-LocalPort $port) -and (Get-Date) -lt $portWaitDeadline) {
        Start-Sleep -Seconds 2
    }
    if (Test-LocalPort $port) {
        throw "Port $port is still occupied after stopping the existing Paper service; refusing to start a second server."
    }

    Remove-Item -LiteralPath $StateFile -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $StopRequest -Force -ErrorAction SilentlyContinue
    Start-ScheduledTask -TaskName $TaskName
    Write-Host "Started scheduled task '$TaskName' from '$ServerRoot'. Waiting for Paper on port $port ..."

    $deadline = (Get-Date).AddMinutes(6)
    $launchDeadline = (Get-Date).AddSeconds(45)
    while ((Get-Date) -lt $deadline) {
        if (Test-LocalPort $port) {
            Write-Host "Repository Paper is accepting connections on port $port."
            Write-Host "Supervisor log: $(Join-Path $RuntimeRoot 'server-console.log')"
            return
        }
        $task = Get-RepoTask
        $state = if (Test-Path -LiteralPath $StateFile) { (Get-Content -LiteralPath $StateFile -Raw).Trim() } else { 'no status' }
        $taskNotRunning = $null -eq $task -or $task.State -ne 'Running'
        if ($state -in @('failed', 'stopped') -or ($taskNotRunning -and (Get-Date) -ge $launchDeadline)) {
            $taskInfo = if ($null -ne $task) { Get-ScheduledTaskInfo -TaskName $TaskName -ErrorAction SilentlyContinue } else { $null }
            $result = if ($null -ne $taskInfo) { $taskInfo.LastTaskResult } else { 'no task' }
            $log = Join-Path $RuntimeRoot 'server-console.log'
            $tail = if (Test-Path -LiteralPath $log) { (Get-Content -LiteralPath $log -Tail 60 | Out-String).Trim() } else { 'no supervisor log' }
            throw "Repository server did not open port $port (state: $state, task: $(if ($null -ne $task) { $task.State } else { 'missing' }), last result: $result). Log: $tail"
        }
        Start-Sleep -Seconds 3
    }

    [System.IO.File]::WriteAllText($StopRequest, 'stop', [System.Text.Encoding]::ASCII)
    try { Wait-RepoStopped 90 } catch { Write-Warning $_.Exception.Message }
    throw "Repository Paper did not open port $port within six minutes. A graceful stop was requested; inspect '$RuntimeRoot'."
}

switch ($Mode) {
    'stop' {
        Stop-RepoServer
    }
    'start' {
        Ensure-RepoServerPrerequisites
        $task = Get-RepoTask
        if ($null -ne $task -and $task.State -eq 'Running' -and -not (Test-LocalPort (Get-ServerPort))) {
            throw 'The repository server task is already running but not healthy; use restart-repository-server.'
        }
        if ($null -eq $task -or $task.State -ne 'Running') { Register-RepoTask }
        Stop-LegacyService
        Start-RepoServer
    }
    'restart' {
        Stop-RepoServer
        Ensure-RepoServerPrerequisites
        Register-RepoTask
        Stop-LegacyService
        Start-RepoServer
    }
}
