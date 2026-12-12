param(
    [string]$Version = '4.2.23',
    [string]$Root = 'D:\Tools'
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$repo = Split-Path -Parent $PSScriptRoot
$log = Join-Path $repo 'work\setup-blender.txt'
Start-Transcript -Path $log -Force | Out-Null

function Find-SteamFile([string]$relative) {
    $steam = (Get-ItemProperty -Path 'HKCU:\Software\Valve\Steam' -Name SteamPath -ErrorAction SilentlyContinue).SteamPath
    $libraries = @($steam)
    $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
    if (Test-Path $vdf) {
        foreach ($line in Get-Content $vdf) {
            if ($line -match '"path"\s+"(.+)"') {
                $libraries += $Matches[1] -replace '\\\\', '\'
            }
        }
    }
    foreach ($library in $libraries | Select-Object -Unique) {
        $candidate = Join-Path $library $relative
        if (Test-Path $candidate) {
            return $candidate
        }
    }
    return $null
}

try {
    New-Item -ItemType Directory -Force -Path $Root | Out-Null
    $name = "blender-$Version-windows-x64"
    $folder = Join-Path $Root $name
    $blender = Join-Path $folder 'blender.exe'

    if (-not (Test-Path $blender)) {
        $zip = Join-Path $Root "$name.zip"
        $url = "https://download.blender.org/release/Blender4.2/$name.zip"
        Write-Host "Downloading $url"
        Start-BitsTransfer -Source $url -Destination $zip
        Write-Host 'Extracting'
        Expand-Archive -Path $zip -DestinationPath $Root -Force
        Remove-Item $zip -Force
    }
    Write-Host "Blender: $blender"

    $toolsBlender = Find-SteamFile 'steamapps\common\Arma Reforger Tools\Blender'
    if (-not $toolsBlender) {
        throw 'Arma Reforger Tools\Blender folder not found'
    }
    Get-ChildItem -Path $toolsBlender -Recurse | ForEach-Object { Write-Host "  $($_.FullName) $($_.Length)" }
    $zips = Get-ChildItem -Path $toolsBlender -Recurse -Filter '*.zip'
    $plugin = ($zips | Where-Object { $_.Name -notmatch 'Data' } | Select-Object -First 1).FullName
    if (-not $plugin) {
        throw 'No Enfusion Blender Tools add-on zip in Arma Reforger Tools\Blender'
    }
    Write-Host "EBT plugin: $plugin"

    $data = ($zips | Where-Object { $_.Name -match 'Data' } | Select-Object -First 1).FullName
    $dataFolder = Join-Path $Root 'EnfusionBlenderTools-Data'
    if ($data) {
        Expand-Archive -Path $data -DestinationPath $dataFolder -Force
        Write-Host "EBT data: $dataFolder"
    }

    $script = Join-Path $env:TEMP 'ash_install_ebt.py'
    @"
import bpy, addon_utils
before = {m.__name__ for m in addon_utils.modules()}
bpy.ops.preferences.addon_install(filepath=r'$plugin', overwrite=True)
after = {m.__name__ for m in addon_utils.modules(refresh=True)}
new = sorted(after - before) or sorted(n for n in after if 'enfusion' in n.lower() or 'ebt' in n.lower())
print('EBT modules:', new)
for module in new:
    bpy.ops.preferences.addon_enable(module=module)
bpy.ops.wm.save_userpref()
print('Enabled:', [m for m in bpy.context.preferences.addons.keys()])
"@ | Set-Content -Path $script -Encoding UTF8

    & $blender --background --python $script 2>&1 | ForEach-Object { Write-Host $_ }

    $shortcut = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Blender 4.2 (Reforger).lnk'
    $shell = New-Object -ComObject WScript.Shell
    $link = $shell.CreateShortcut($shortcut)
    $link.TargetPath = $blender
    $link.WorkingDirectory = $folder
    $link.Save()
    Write-Host 'status: OK'
}
catch {
    Write-Host "status: FAIL $_"
}
finally {
    Stop-Transcript | Out-Null
}
