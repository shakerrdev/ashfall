param(
    [string]$Version = '4.5.17',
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
        $url = "https://download.blender.org/release/Blender$($Version.Split('.')[0..1] -join '.')/$name.zip"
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
    $scripts = Join-Path $toolsBlender 'scripts'
    if (-not (Test-Path (Join-Path $scripts 'addons\EnfusionBlenderTools'))) {
        throw 'EnfusionBlenderTools add-on folder not found in Arma Reforger Tools\Blender\scripts\addons'
    }

    $addon = Join-Path $scripts 'addons\EnfusionBlenderTools'
    Get-ChildItem -Path $addon -Recurse -Include 'requirements*.txt' | ForEach-Object { Write-Host "requirements: $($_.FullName)"; Get-Content $_ | ForEach-Object { Write-Host "  $_" } }
    Select-String -Path (Join-Path $addon 'setup\*.py'), (Join-Path $addon '__init__.py') -Pattern 'pip|import ' -ErrorAction SilentlyContinue | Select-Object -First 40 | ForEach-Object { Write-Host "  $($_.Filename):$($_.LineNumber) $($_.Line.Trim())" }

    $python = Get-ChildItem -Path $folder -Recurse -Filter 'python.exe' | Where-Object { $_.FullName -match '\\python\\bin\\' } | Select-Object -First 1 -ExpandProperty FullName
    Write-Host "Blender python: $python"
    $ErrorActionPreference = 'Continue'
    & cmd /c "`"$python`" -m pip uninstall -y PySide6 PySide6_Addons PySide6_Essentials PySide6_Pdf PySide6_WebEngine shiboken6 2>&1" | Out-Null
    & cmd /c "`"$python`" -m ensurepip 2>&1" | ForEach-Object { Write-Host $_ }
    & cmd /c "`"$python`" -m pip install --no-warn-script-location -r `"$(Join-Path $addon 'requirements.txt')`" 2>&1" | Select-Object -Last 5 | ForEach-Object { Write-Host $_ }
    $ErrorActionPreference = 'Stop'

    $data = (Get-ChildItem -Path $toolsBlender -Filter '*Data*.zip' | Select-Object -First 1).FullName
    $dataFolder = Join-Path $Root 'EnfusionBlenderTools-Data'
    if ($data) {
        Expand-Archive -Path $data -DestinationPath $dataFolder -Force
        Write-Host "EBT data: $dataFolder"
    }

    $script = Join-Path $env:TEMP 'ash_install_ebt.py'
    @"
import bpy, addon_utils, sys
paths = bpy.context.preferences.filepaths.script_directories
if not any(d.directory.rstrip('\\/').lower() == r'$scripts'.lower() for d in paths):
    entry = paths.new()
    entry.name = 'Arma Reforger Tools'
    entry.directory = r'$scripts'
bpy.utils.refresh_script_paths()
addon_utils.modules(refresh=True)
bpy.ops.preferences.addon_enable(module='EnfusionBlenderTools')
bpy.ops.wm.save_userpref()
print('Enabled:', 'EnfusionBlenderTools' in bpy.context.preferences.addons.keys())
"@ | Set-Content -Path $script -Encoding UTF8

    $ErrorActionPreference = 'Continue'
    $output = & cmd /c "`"$blender`" --background --factory-startup --python `"$script`" 2>&1"
    $ErrorActionPreference = 'Stop'
    $output | ForEach-Object { Write-Host $_ }
    if (-not ($output -match 'Enabled: True')) {
        throw 'EnfusionBlenderTools did not enable'
    }

    $shortcut = Join-Path ([Environment]::GetFolderPath('Desktop')) "Blender $($Version.Split('.')[0..1] -join '.') (Reforger).lnk"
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
