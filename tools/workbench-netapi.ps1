$ErrorActionPreference = 'Continue'
$log = Join-Path $PSScriptRoot '..\work\workbench-netapi.txt'
Start-Transcript -Path $log -Force | Out-Null
$roots = @('HKCU:\Software\Bohemia Interactive', 'HKCU:\Software\BohemiaInteractive', 'HKCU:\Software\Bohemia')
foreach ($root in $roots) {
    if (-not (Test-Path $root)) { continue }
    Get-ChildItem -Path $root -Recurse | ForEach-Object {
        $key = $_
        foreach ($name in $key.GetValueNames()) {
            if ($name -match 'net|api|port' -or $key.Name -match 'Workbench$|Options|Settings') {
                Write-Host "$($key.Name) :: $name = $($key.GetValue($name))"
            }
        }
    }
    Get-ChildItem -Path $root -Recurse | ForEach-Object {
        foreach ($name in $_.GetValueNames()) {
            if ($name -match '^(?i)(enable)?net_?api(enabled)?$') {
                Set-ItemProperty -Path $_.PSPath -Name $name -Value 1
                Write-Host "SET $($_.Name) :: $name = 1"
            }
        }
    }
}
$workbench = Get-ChildItem -Path 'D:\SteamLibrary\steamapps\common\Arma Reforger Tools\Workbench' -Filter 'ArmaReforgerWorkbenchSteam.exe' -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if ($workbench -and -not (Get-Process ArmaReforgerWorkbenchSteam -ErrorAction SilentlyContinue)) {
    Start-Process -FilePath $workbench -WorkingDirectory (Split-Path $workbench)
    Write-Host "Started $workbench"
}
Stop-Transcript | Out-Null
