[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$RepoRoot
)

$ErrorActionPreference = 'Stop'
$RepoRoot = [System.IO.Path]::GetFullPath($RepoRoot)
$ServerRoot = Join-Path $RepoRoot 'server'
$RuntimeRoot = Join-Path $ServerRoot '.runtime'
$StopRequest = Join-Path $RuntimeRoot 'stop-request'
$StateFile = Join-Path $RuntimeRoot 'state.txt'
$LogFile = Join-Path $RuntimeRoot 'server-console.log'
$Launcher = Join-Path $ServerRoot 'start.bat'

New-Item -ItemType Directory -Path $RuntimeRoot -Force | Out-Null

function Set-State([string]$State) {
    $temporary = "$StateFile.tmp"
    [System.IO.File]::WriteAllText($temporary, $State, [System.Text.Encoding]::UTF8)
    Move-Item -LiteralPath $temporary -Destination $StateFile -Force
}

function Write-ServerLog([string]$Message) {
    $line = '[{0}] {1}{2}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Message, [Environment]::NewLine
    [System.IO.File]::AppendAllText($LogFile, $line, [System.Text.Encoding]::UTF8)
}

if (-not (Test-Path -LiteralPath $Launcher -PathType Leaf)) {
    Set-State 'failed'
    throw "Repository server launcher is missing: $Launcher"
}

if (Test-Path -LiteralPath $StopRequest) {
    Remove-Item -LiteralPath $StopRequest -Force
}
Set-State 'starting'
Write-ServerLog "Starting repository server from '$ServerRoot'."

$processInfo = [System.Diagnostics.ProcessStartInfo]::new()
$processInfo.FileName = $env:ComSpec
$processInfo.Arguments = '/d /c ""' + $Launcher + '""'
$processInfo.WorkingDirectory = $ServerRoot
$processInfo.UseShellExecute = $false
$processInfo.CreateNoWindow = $true
$processInfo.RedirectStandardInput = $true
$processInfo.RedirectStandardOutput = $true
$processInfo.RedirectStandardError = $true
$processInfo.StandardOutputEncoding = [System.Text.Encoding]::UTF8
$processInfo.StandardErrorEncoding = [System.Text.Encoding]::UTF8

$process = [System.Diagnostics.Process]::new()
$process.StartInfo = $processInfo
$outputQueue = [System.Collections.Concurrent.ConcurrentQueue[string]]::new()
$outputHandler = [System.Diagnostics.DataReceivedEventHandler]{
    param($sender, $eventArgs)
    if ($null -ne $eventArgs.Data) { $outputQueue.Enqueue($eventArgs.Data) }
}
$errorHandler = [System.Diagnostics.DataReceivedEventHandler]{
    param($sender, $eventArgs)
    if ($null -ne $eventArgs.Data) { $outputQueue.Enqueue($eventArgs.Data) }
}
$process.add_OutputDataReceived($outputHandler)
$process.add_ErrorDataReceived($errorHandler)

function Flush-ServerOutput {
    $line = $null
    while ($outputQueue.TryDequeue([ref]$line)) {
        Write-ServerLog $line
        $line = $null
    }
}

$stopSent = $false
try {
    if (-not $process.Start()) {
        throw 'Could not start start.bat.'
    }
    $process.BeginOutputReadLine()
    $process.BeginErrorReadLine()
    Set-State 'running'
    Write-ServerLog ("Launcher started (PID {0})." -f $process.Id)

    while (-not $process.HasExited) {
        if ((Test-Path -LiteralPath $StopRequest) -and -not $stopSent) {
            Remove-Item -LiteralPath $StopRequest -Force -ErrorAction SilentlyContinue
            Set-State 'stopping'
            Write-ServerLog 'Graceful stop requested; sending stop to the Paper console.'
            try { $process.StandardInput.WriteLine('stop'); $process.StandardInput.Flush() }
            catch { Write-ServerLog ("Could not write stop to console: {0}" -f $_.Exception.Message) }
            $stopSent = $true
        }
        Start-Sleep -Seconds 1
        Flush-ServerOutput
        $process.Refresh()
    }

    $process.WaitForExit()
    $process.WaitForExit(5000) | Out-Null
    Flush-ServerOutput
    if ($stopSent -or $process.ExitCode -eq 0) {
        Set-State 'stopped'
        Write-ServerLog ("Server launcher exited with code {0}." -f $process.ExitCode)
    }
    else {
        Set-State 'failed'
        Write-ServerLog ("Server launcher failed with code {0}." -f $process.ExitCode)
    }
}
catch {
    Set-State 'failed'
    Write-ServerLog ("Supervisor error: {0}" -f $_.Exception.Message)
    throw
}
finally {
    $process.Dispose()
}
