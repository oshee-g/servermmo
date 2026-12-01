$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.IO.Compression.FileSystem

function Select-Folder([string] $Description, [string] $InitialPath) {
    $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
    $dialog.Description = $Description
    $dialog.ShowNewFolderButton = $true
    if (Test-Path -LiteralPath $InitialPath -PathType Container) {
        $dialog.SelectedPath = $InitialPath
    }
    if ($dialog.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) {
        return $null
    }
    return [System.IO.Path]::GetFullPath($dialog.SelectedPath)
}

function Get-UniqueDestination([string] $Directory, [string] $FileName) {
    $leaf = [System.IO.Path]::GetFileName($FileName)
    $stem = [System.IO.Path]::GetFileNameWithoutExtension($leaf)
    $extension = [System.IO.Path]::GetExtension($leaf)
    $candidate = Join-Path $Directory $leaf
    $number = 2
    while (Test-Path -LiteralPath $candidate) {
        $candidate = Join-Path $Directory ("{0} ({1}){2}" -f $stem, $number, $extension)
        $number++
    }
    return $candidate
}

function Copy-LitematicStream([System.IO.Stream] $InputStream, [string] $FileName, [string] $Destination) {
    $target = Get-UniqueDestination -Directory $Destination -FileName $FileName
    $output = $null
    try {
        $output = [System.IO.File]::Open($target, [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
        $InputStream.CopyTo($output)
    }
    finally {
        if ($null -ne $output) { $output.Dispose() }
    }
    Write-Host ("  + {0}" -f [System.IO.Path]::GetFileName($target))
}

try {
    $downloads = Join-Path $env:USERPROFILE 'Downloads'
    $source = Select-Folder -Description 'Select the folder where you saved the downloaded .litematic files (ZIP archives are also scanned).' -InitialPath $downloads
    if (-not $source) {
        Write-Host 'Cancelled; nothing was copied.'
        exit 0
    }

    $minecraftRoot = Join-Path $env:APPDATA '.minecraft'
    if (-not (Test-Path -LiteralPath $minecraftRoot -PathType Container)) {
        $minecraftRoot = Select-Folder -Description 'Select your Minecraft Java game folder (the folder containing options.txt).' -InitialPath $env:APPDATA
        if (-not $minecraftRoot) {
            Write-Host 'Cancelled; nothing was copied.'
            exit 0
        }
    }

    $destination = Join-Path $minecraftRoot 'schematics'
    New-Item -ItemType Directory -Path $destination -Force | Out-Null

    Write-Host ("Source:      {0}" -f $source)
    Write-Host ("Destination: {0}" -f $destination)
    Write-Host 'Importing .litematic files...'

    $copied = 0
    $destinationPrefix = [System.IO.Path]::GetFullPath($destination).TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
    $files = Get-ChildItem -LiteralPath $source -File -Recurse -ErrorAction Stop

    foreach ($file in $files) {
        if ($file.Extension -ieq '.litematic') {
            $fullPath = [System.IO.Path]::GetFullPath($file.FullName)
            if ($fullPath.StartsWith($destinationPrefix, [System.StringComparison]::OrdinalIgnoreCase)) { continue }
            $stream = $null
            try {
                $stream = [System.IO.File]::OpenRead($file.FullName)
                Copy-LitematicStream -InputStream $stream -FileName $file.Name -Destination $destination
                $copied++
            }
            finally {
                if ($null -ne $stream) { $stream.Dispose() }
            }
        }
        elseif ($file.Extension -ieq '.zip') {
            $archive = $null
            try {
                $archive = [System.IO.Compression.ZipFile]::OpenRead($file.FullName)
                foreach ($entry in $archive.Entries) {
                    if ([System.IO.Path]::GetExtension($entry.Name) -ine '.litematic') { continue }
                    $stream = $null
                    try {
                        $stream = $entry.Open()
                        Copy-LitematicStream -InputStream $stream -FileName $entry.Name -Destination $destination
                        $copied++
                    }
                    finally {
                        if ($null -ne $stream) { $stream.Dispose() }
                    }
                }
            }
            catch {
                Write-Warning ("Couldn't read ZIP '{0}': {1}" -f $file.FullName, $_.Exception.Message)
            }
            finally {
                if ($null -ne $archive) { $archive.Dispose() }
            }
        }
    }

    if ($copied -eq 0) {
        Write-Host 'No .litematic files were found. If they are still inside an archive, make sure it is a .zip.'
        Write-Host 'This importer intentionally skips .schem/.schematic files; those are WorldEdit formats.'
    }
    else {
        Write-Host ''
        Write-Host ("Imported {0} schematic(s) into {1}" -f $copied, $destination)
        Write-Host 'Open Minecraft with Litematica installed, press M, choose Load Schematics, then select the build.'
        Write-Host 'This only imports the files into your client; it does not place blocks in a world.'
    }
}
catch {
    Write-Error $_
    exit 1
}
