[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$RepoRoot
)

$ErrorActionPreference = 'Stop'
$RepoRoot = [System.IO.Path]::GetFullPath($RepoRoot)
$ServerRoot = [System.IO.Path]::GetFullPath((Join-Path $RepoRoot 'server'))
$Archive = Join-Path $RepoRoot 'servermmo-islands-datapack.zip'
$Properties = Join-Path $ServerRoot 'server.properties'

if (-not (Test-Path -LiteralPath $Archive -PathType Leaf)) {
    throw "Datapack archive not found in repository root: $Archive"
}
if (-not (Test-Path -LiteralPath $Properties -PathType Leaf)) {
    throw "Server properties not found in repository: $Properties"
}

# Derive the world's folder from the repo-tracked server.properties, not a PC-specific path.
$LevelName = 'world'
$Latin1Encoding = [System.Text.Encoding]::GetEncoding(28591)
foreach ($line in [System.IO.File]::ReadAllLines($Properties, $Latin1Encoding)) {
    if ($line -match '^\s*level-name\s*=(.*)$') {
        $value = $Matches[1].Trim()
        if (-not [string]::IsNullOrWhiteSpace($value)) {
            $LevelName = $value
        }
        break
    }
}
$WorldRoot = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($ServerRoot, $LevelName))
$ServerPrefix = $ServerRoot.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
if (-not $WorldRoot.StartsWith($ServerPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "The level-name must resolve to a world folder inside the repository's server directory: $LevelName"
}

$DatapacksRoot = Join-Path $WorldRoot 'datapacks'
$Target = Join-Path $DatapacksRoot 'ServerMMO_Islands'
New-Item -ItemType Directory -Force -Path $DatapacksRoot | Out-Null
if (Test-Path -LiteralPath $Target) {
    Remove-Item -LiteralPath $Target -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $Target | Out-Null
Expand-Archive -LiteralPath $Archive -DestinationPath $Target -Force

if (-not (Test-Path -LiteralPath (Join-Path $Target 'pack.mcmeta') -PathType Leaf)) {
    throw "Extracted datapack is missing pack.mcmeta: $Target"
}
Write-Host "Installed datapack from the repository into '$Target'."
Write-Host 'If the server is running, use /reload to load the updated datapack.'
