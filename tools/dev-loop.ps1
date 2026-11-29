param(
    [int]$IntervalSeconds = 3
)

$repo = Split-Path -Parent $PSScriptRoot
$work = Join-Path $repo 'work'
$request = Join-Path $work 'build-request'
New-Item -ItemType Directory -Force -Path $work | Out-Null

Write-Host 'Ashfall dev loop is running. It builds whenever work\build-request appears.'
Write-Host 'Close this window to stop it.'

while ($true) {
    if (Test-Path $request) {
        Remove-Item $request -Force
        Write-Host ''
        Write-Host "Build requested at $(Get-Date -Format T)"
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1') -Pull
    }
    Start-Sleep -Seconds $IntervalSeconds
}
