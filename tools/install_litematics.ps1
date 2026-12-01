$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Web

# BuildSchematics exposes an island-themed catalog and public .litematic downloads.
$CatalogUrl = 'https://buildschematics.com/schematics/theme/island'
$Wanted = 100
$UserAgent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36'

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

function Get-Hrefs([string] $Html) {
    $matches = [regex]::Matches($Html, '(?is)href\s*=\s*["''](?<url>[^"'']+)["'']')
    foreach ($match in $matches) {
        $value = [System.Net.WebUtility]::HtmlDecode($match.Groups['url'].Value)
        if (-not [string]::IsNullOrWhiteSpace($value)) { $value }
    }
}

function Get-PresetUrls([string] $Html, [string] $PageUrl) {
    $base = [Uri]$PageUrl
    foreach ($href in (Get-Hrefs $Html)) {
        try {
            $uri = [Uri]::new($base, $href)
            if ($uri.Host -eq 'buildschematics.com' -and $uri.AbsolutePath -match '^/presets/[a-z0-9-]+/?$') {
                $uri.GetLeftPart([UriPartial]::Path)
            }
        }
        catch { }
    }
}

function Get-DownloadUrl([string] $Html, [string] $PageUrl) {
    $base = [Uri]$PageUrl
    foreach ($href in (Get-Hrefs $Html)) {
        try {
            $uri = [Uri]::new($base, $href)
            $query = [System.Web.HttpUtility]::ParseQueryString($uri.Query)
            if ($uri.Host -eq 'dl2.buildschematics.com' -and
                $uri.AbsolutePath -eq '/dl2.php' -and
                $query.Get('file') -match '(?i)\.litematic$') {
                return $uri.AbsoluteUri
            }
        }
        catch { }
    }
    return $null
}

function Get-DownloadName([string] $DownloadUrl, [string] $PresetUrl) {
    $uri = [Uri]$DownloadUrl
    $query = [System.Web.HttpUtility]::ParseQueryString($uri.Query)
    $name = $query.Get('file')
    if ([string]::IsNullOrWhiteSpace($name)) {
        $slug = ([Uri]$PresetUrl).AbsolutePath.TrimEnd('/').Split('/')[-1]
        $name = "$slug.litematic"
    }
    $name = [System.IO.Path]::GetFileName([Uri]::UnescapeDataString($name))
    if ([System.IO.Path]::GetExtension($name) -ine '.litematic') {
        $name = [System.IO.Path]::GetFileNameWithoutExtension($name) + '.litematic'
    }
    return $name
}

function Get-UniquePath([string] $Directory, [string] $FileName) {
    $stem = [System.IO.Path]::GetFileNameWithoutExtension($FileName)
    $extension = [System.IO.Path]::GetExtension($FileName)
    $candidate = Join-Path $Directory $FileName
    $number = 2
    while (Test-Path -LiteralPath $candidate) {
        $candidate = Join-Path $Directory ("{0} ({1}){2}" -f $stem, $number, $extension)
        $number++
    }
    return $candidate
}

try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

    $defaultGameDir = Join-Path $env:APPDATA '.minecraft'
    if (Test-Path -LiteralPath $defaultGameDir -PathType Container) {
        $choice = [System.Windows.Forms.MessageBox]::Show(
            "Use the default Minecraft folder?`n`n$defaultGameDir`n`nChoose No if your launcher uses a custom game folder.",
            'Minecraft schematics destination',
            [System.Windows.Forms.MessageBoxButtons]::YesNoCancel,
            [System.Windows.Forms.MessageBoxIcon]::Question)
        if ($choice -eq [System.Windows.Forms.DialogResult]::Cancel) {
            Write-Host 'Cancelled; nothing was downloaded.'
            exit 0
        }
        if ($choice -eq [System.Windows.Forms.DialogResult]::Yes) {
            $gameDir = $defaultGameDir
        }
        else {
            $gameDir = Select-Folder -Description 'Select your Minecraft Java game folder (the folder containing options.txt).' -InitialPath $env:APPDATA
        }
    }
    else {
        $gameDir = Select-Folder -Description 'Select your Minecraft Java game folder (the folder containing options.txt).' -InitialPath $env:APPDATA
    }
    if (-not $gameDir) {
        Write-Host 'Cancelled; nothing was downloaded.'
        exit 0
    }

    $destination = Join-Path $gameDir 'schematics'
    New-Item -ItemType Directory -Path $destination -Force | Out-Null
    $manifestPath = Join-Path $destination 'island_schematics_manifest.csv'
    $records = @()
    if (Test-Path -LiteralPath $manifestPath -PathType Leaf) {
        $records = @(Import-Csv -LiteralPath $manifestPath -ErrorAction SilentlyContinue)
    }
    $done = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)
    foreach ($record in $records) {
        if ($record.Slug -and $record.File -and (Test-Path -LiteralPath (Join-Path $destination $record.File) -PathType Leaf)) {
            [void]$done.Add($record.Slug)
        }
    }
    if ($done.Count -ge $Wanted) {
        Write-Host "The manifest already records $($done.Count) island schematics in $destination. Nothing to do."
        exit 0
    }

    Write-Host "Catalog: $CatalogUrl"
    Write-Host "Install folder: $destination"
    Write-Host "Target: $Wanted island-themed Litematica files"
    Write-Host ''

    $presetUrls = New-Object 'System.Collections.Generic.List[string]'
    $presetSet = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)
    $firstPage = Invoke-WebRequest -Uri $CatalogUrl -Headers @{ 'User-Agent' = $UserAgent } -UseBasicParsing -TimeoutSec 45
    $pageCount = 1
    $pageMatch = [regex]::Match($firstPage.Content, '(?i)Page\s+1\s+of\s+(\d+)')
    if ($pageMatch.Success) { $pageCount = [Math]::Min([int]$pageMatch.Groups[1].Value, 10) }

    foreach ($presetUrl in (Get-PresetUrls $firstPage.Content $CatalogUrl)) {
        if ($presetSet.Add($presetUrl)) { $presetUrls.Add($presetUrl) }
    }

    for ($page = 2; $page -le $pageCount; $page++) {
        $pageUrl = "$CatalogUrl?page=$page"
        try {
            Start-Sleep -Milliseconds 250
            $response = Invoke-WebRequest -Uri $pageUrl -Headers @{ 'User-Agent' = $UserAgent } -UseBasicParsing -TimeoutSec 45
            $before = $presetSet.Count
            foreach ($presetUrl in (Get-PresetUrls $response.Content $pageUrl)) {
                if ($presetSet.Add($presetUrl)) { $presetUrls.Add($presetUrl) }
            }
            if ($presetSet.Count -eq $before) {
                Write-Warning "Catalog page $page did not return new entries; stopping pagination."
                break
            }
        }
        catch {
            Write-Warning ("Couldn't read catalog page {0}: {1}" -f $page, $_.Exception.Message)
            break
        }
    }

    if ($presetUrls.Count -lt $Wanted) {
        Write-Warning "Catalog yielded $($presetUrls.Count) unique build pages; will download all available ones, up to $Wanted."
    }

    $downloaded = 0
    $checked = 0
    foreach ($presetUrl in $presetUrls) {
        if ($done.Count -ge $Wanted) { break }
        $slug = ([Uri]$presetUrl).AbsolutePath.TrimEnd('/').Split('/')[-1]
        if ($done.Contains($slug)) { continue }
        $checked++
        Write-Progress -Activity 'Downloading island schematics' -Status "$checked / $($presetUrls.Count): $slug" -PercentComplete ([Math]::Min(99, [int](100 * $done.Count / $Wanted)))

        $temporary = $null
        try {
            Start-Sleep -Milliseconds 200
            $page = Invoke-WebRequest -Uri $presetUrl -Headers @{ 'User-Agent' = $UserAgent } -UseBasicParsing -TimeoutSec 45
            $downloadUrl = Get-DownloadUrl $page.Content $presetUrl
            if (-not $downloadUrl) {
                Write-Warning "No public .litematic link on $presetUrl; skipped."
                continue
            }

            $fileName = Get-DownloadName $downloadUrl $presetUrl
            $target = Get-UniquePath -Directory $destination -FileName $fileName
            $temporary = "$target.download"
            Start-Sleep -Milliseconds 200
            Invoke-WebRequest -Uri $downloadUrl -Headers @{ 'User-Agent' = $UserAgent; 'Referer' = $presetUrl } -OutFile $temporary -UseBasicParsing -TimeoutSec 120

            $info = Get-Item -LiteralPath $temporary
            if ($info.Length -lt 16) { throw 'Downloaded file is unexpectedly small.' }
            $stream = $null
            try {
                $stream = [System.IO.File]::OpenRead($temporary)
                $b1 = $stream.ReadByte()
                $b2 = $stream.ReadByte()
            }
            finally {
                if ($null -ne $stream) { $stream.Dispose() }
            }
            if ($b1 -eq 60 -and $b2 -eq 33) { throw 'The site returned an HTML page instead of a schematic.' }

            Move-Item -LiteralPath $temporary -Destination $target
            $records += [pscustomobject]@{ Slug = $slug; File = [System.IO.Path]::GetFileName($target); Source = $presetUrl }
            $records | Export-Csv -LiteralPath $manifestPath -NoTypeInformation -Encoding UTF8
            [void]$done.Add($slug)
            $downloaded++
            Write-Host ("[{0}/{1}] Downloaded {2}" -f $done.Count, $Wanted, [System.IO.Path]::GetFileName($target))
        }
        catch {
            if ($temporary -and (Test-Path -LiteralPath $temporary)) {
                Remove-Item -LiteralPath $temporary -Force -ErrorAction SilentlyContinue
            }
            Write-Warning ("Skipped {0}: {1}" -f $presetUrl, $_.Exception.Message)
        }
    }

    Write-Progress -Activity 'Downloading island schematics' -Completed
    Write-Host ''
    Write-Host "New files downloaded this run: $downloaded"
    Write-Host "Unique catalog entries recorded: $($done.Count) / $Wanted"
    Write-Host "Folder: $destination"
    if ($done.Count -lt $Wanted) {
        Write-Warning 'The site did not provide 100 accessible .litematic files during this run. You can run the script again later or inspect the manifest.'
    }
    else {
        Write-Host 'Done. Start Minecraft with Litematica installed, press M, then Load Schematics.'
        Write-Host 'This places the files in the client folder; it does not paste blocks into the world.'
    }
}
catch {
    Write-Error $_
    exit 1
}
