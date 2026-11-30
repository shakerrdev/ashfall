param(
    [switch]$Fullscreen
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$work = Join-Path $repo 'work'
$build = Join-Path $work 'build'

function Get-SteamLibraries {
    $steam = (Get-ItemProperty -Path 'HKCU:\Software\Valve\Steam' -Name SteamPath -ErrorAction SilentlyContinue).SteamPath
    $libraries = @()
    if ($steam) {
        $libraries += $steam
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            foreach ($line in Get-Content $vdf) {
                if ($line -match '"path"\s+"(.+)"') {
                    $libraries += $Matches[1] -replace '\\\\', '\'
                }
            }
        }
    }
    $libraries | Select-Object -Unique
}

$game = $null
foreach ($library in Get-SteamLibraries) {
    $candidate = Join-Path $library 'steamapps\common\Arma Reforger\ArmaReforgerSteam.exe'
    if (Test-Path $candidate) {
        $game = $candidate
        break
    }
}

if (-not $game) {
    throw 'Arma Reforger is not installed in any Steam library'
}

if (-not (Test-Path (Join-Path $build 'data.pak'))) {
    & (Join-Path $PSScriptRoot 'build.ps1')
    if ($LASTEXITCODE -ne 0) {
        throw 'Build failed, see work\last-build.txt'
    }
}

$gproj = Get-Content (Join-Path $repo 'addon.gproj') -Raw
if ($gproj -notmatch 'GUID "([0-9A-F]{16})"') {
    throw 'Could not read the addon GUID from addon.gproj'
}
$addonGuid = $Matches[1]

$workshopAddons = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\ArmaReforger\addons'
$arguments = @(
    "-addonsDir `"$work,$workshopAddons`"",
    "-addons $addonGuid",
    '-world Worlds/Ashfall_Arland.ent',
    "-logsDir `"$(Join-Path $work 'game-logs')`"",
    '-noSplash'
)
if (-not $Fullscreen) {
    $arguments += '-window'
}

Start-Process -FilePath $game -ArgumentList ($arguments -join ' ') -WorkingDirectory (Split-Path -Parent $game)
