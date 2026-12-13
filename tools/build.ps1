param(
    [switch]$Pull
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$work = Join-Path $repo 'work'
$out = Join-Path $work 'build'
$logs = Join-Path $work 'logs'
$resultFile = Join-Path $work 'last-build.txt'
$logCopy = Join-Path $work 'last-build.log'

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

function Find-SteamApp([string]$relative) {
    foreach ($library in Get-SteamLibraries) {
        $candidate = Join-Path $library $relative
        if (Test-Path $candidate) {
            return $candidate
        }
    }
    return $null
}

function Write-Result([string]$status, [string[]]$details) {
    $commit = ''
    if (Get-Command git -ErrorAction SilentlyContinue) {
        $commit = (git -c "safe.directory=$($repo -replace '\\', '/')" -C $repo rev-parse --short HEAD 2>$null)
    }
    $lines = @("status: $status", "time: $(Get-Date -Format s)", "commit: $commit") + $details
    Set-Content -Path $resultFile -Value $lines -Encoding UTF8
    Write-Host ($lines -join [Environment]::NewLine)
}

New-Item -ItemType Directory -Force -Path $work | Out-Null

if ($Pull) {
    if (Get-Command git -ErrorAction SilentlyContinue) {
        $safe = "safe.directory=$($repo -replace '\\', '/')"
        git -c $safe -C $repo fetch --quiet
        $incoming = @(git -c $safe -C $repo diff --name-only HEAD '@{u}')
        if ($incoming.Count) {
            $conflicts = @()
            foreach ($line in @(git -c $safe -C $repo status --porcelain --untracked-files=all)) {
                $code = $line.Substring(0, 2)
                $path = $line.Substring(3).Trim('"')
                if ($incoming -notcontains $path) { continue }
                if ($path -match '\.(xob|txo|fbx)(\.meta)?$') {
                    if ($code -eq '??') {
                        Remove-Item -Path (Join-Path $repo $path) -Force
                    } else {
                        git -c $safe -C $repo checkout --quiet -- $path
                    }
                } else {
                    $conflicts += $path
                }
            }
            if ($conflicts.Count) {
                git -c $safe -C $repo stash push --include-untracked --quiet -m "dev-loop autostash $(Get-Date -Format s)" -- $conflicts
                Write-Host "Stashed local changes to $($conflicts.Count) files that GitHub also changed (git stash list)"
            }
            git -c $safe -C $repo merge --ff-only --quiet '@{u}'
            if ($LASTEXITCODE -ne 0) {
                Write-Host 'Local commits differ from GitHub, building the files as they are'
            }
        }
    } else {
        Write-Host 'git not found, building the files as they are'
    }
}

$focusRequest = Join-Path $work 'focus-game-request'
if (Test-Path $focusRequest) {
    Remove-Item $focusRequest -Force
    $shell = New-Object -ComObject WScript.Shell
    $shell.SendKeys('%')
    $shell.AppActivate('Arma Reforger') | Out-Null
    exit 0
}
function Test-WorkbenchApi {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $client.Connect('127.0.0.1', 5775)
        return $true
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}
$blenderRequest = Join-Path $work 'blender-request'
if (Test-Path $blenderRequest) {
    $request = (Get-Content $blenderRequest -Raw).Trim() -split '\s+'
    Remove-Item $blenderRequest -Force
    $blender = Get-ChildItem -Path 'D:\Tools' -Directory -Filter 'blender-*-windows-x64' | Sort-Object Name -Descending | Select-Object -First 1
    $script = Join-Path $repo $request[0]
    $log = Join-Path $work 'blender.txt'
    $ErrorActionPreference = 'Continue'
    Get-Process -Name 'blender' -ErrorAction SilentlyContinue | Stop-Process -Force
    if (-not (Test-WorkbenchApi)) {
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'workbench-netapi.ps1')
        $deadline = (Get-Date).AddSeconds(180)
        while (-not (Test-WorkbenchApi) -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 2 }
    }
    $arguments = "--background --python `"$script`" -- $($request[1..($request.Length)] -join ' ')"
    $process = Start-Process -FilePath (Join-Path $blender.FullName 'blender.exe') -ArgumentList $arguments -RedirectStandardOutput $log -RedirectStandardError "$log.err" -PassThru -WindowStyle Hidden
    $deadline = (Get-Date).AddMinutes(15)
    while (-not $process.HasExited) {
        if ((Get-Date) -gt $deadline -or -not (Get-Process | Where-Object { $_.Name -match 'ArmaReforgerWorkbench' })) {
            Start-Sleep -Seconds 20
            if (-not $process.HasExited) {
                $process | Stop-Process -Force
                Add-Content -Path $log -Value 'status: FAIL (Blender stopped: timeout or Workbench closed)'
            }
            break
        }
        Start-Sleep -Seconds 2
    }
    if (Test-Path "$log.err") { Get-Content "$log.err" | Add-Content -Path $log; Remove-Item "$log.err" -Force }
    $ErrorActionPreference = 'Stop'
    exit 0
}
$netRequest = Join-Path $work 'workbench-netapi-request'
if (Test-Path $netRequest) {
    Remove-Item $netRequest -Force
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'workbench-netapi.ps1')
    exit 0
}
$setupRequest = Join-Path $work 'setup-blender-request'
if (Test-Path $setupRequest) {
    Remove-Item $setupRequest -Force
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'setup-blender.ps1')
    exit 0
}

$workshopRequest = Join-Path $work 'workshop-request'
if (Test-Path $workshopRequest) {
    Remove-Item $workshopRequest -Force
    $plainGame = Find-SteamApp 'steamapps\common\Arma Reforger\ArmaReforgerSteam.exe'
    Write-Host 'Starting the game without the dev addon so the Workshop can download mods'
    Start-Process -FilePath $plainGame -ArgumentList '-window' -WorkingDirectory (Split-Path -Parent $plainGame)
    exit 0
}

$workbench = Find-SteamApp 'steamapps\common\Arma Reforger Tools\Workbench\ArmaReforgerWorkbenchSteamDiag.exe'
$gameAddons = Find-SteamApp 'steamapps\common\Arma Reforger\addons'

if (-not $workbench) {
    Write-Result 'FAIL' @('Arma Reforger Tools is not installed in any Steam library')
    exit 1
}
if (-not $gameAddons) {
    Write-Result 'FAIL' @('Arma Reforger is not installed in any Steam library')
    exit 1
}

$game = Get-Process -Name 'ArmaReforgerSteam', 'ArmaReforger' -ErrorAction SilentlyContinue
if ($game) {
    Write-Host 'Closing the running game so the pak can be rebuilt'
    $game | ForEach-Object { $_.CloseMainWindow() | Out-Null }
    $game | Wait-Process -Timeout 15 -ErrorAction SilentlyContinue
    Get-Process -Name 'ArmaReforgerSteam', 'ArmaReforger' -ErrorAction SilentlyContinue | Stop-Process -Force
    Start-Sleep -Seconds 2
}

if (Test-Path $out) {
    Remove-Item -Recurse -Force $out
}
New-Item -ItemType Directory -Force -Path $out, $logs | Out-Null

$workshopAddons = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\ArmaReforger\addons'
$arguments = @(
    '-wbModule=ResourceManager',
    "-addonsDir `"$gameAddons,$workshopAddons`"",
    "-gproj `"$(Join-Path $repo 'addon.gproj')`"",
    '-packAddon',
    "-packAddonDir `"$out`"",
    "-logsDir `"$logs`"",
    '-wbSilent',
    '-noThrow'
) -join ' '

Write-Host "Building with $workbench"
Start-Process -FilePath $workbench -ArgumentList $arguments -Wait -NoNewWindow

$latest = Get-ChildItem -Path $logs -Recurse -Filter 'console.log' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$errors = @()
if ($latest) {
    Copy-Item $latest.FullName $logCopy -Force
    $errors = @(Select-String -Path $latest.FullName -Pattern 'SCRIPT\s+\(E\)|Can''t compile|cannot be packed|\(E\).*(Ashfall|ASH_)' | ForEach-Object { $_.Line.Trim() })
}

$pak = Join-Path $out 'data.pak'
if ((Test-Path $pak) -and $errors.Count -eq 0) {
    Write-Result 'OK' @("pak: $((Get-Item $pak).Length) bytes")
    $playRequest = Join-Path $work 'play-request'
    if (Test-Path $playRequest) {
        Remove-Item $playRequest -Force
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'play.ps1')
    }
    exit 0
}

if (-not $latest) {
    $errors += 'no console.log was written'
}
if (-not (Test-Path $pak)) {
    $errors += 'no data.pak was produced'
}
Write-Result 'FAIL' $errors
exit 1
