# Smoke-test the Windows installer (release workflow).
#
#   pwsh installer/smoke_test.ps1 dist/OpenEliteDangerous-v0.1.0-windows-setup.exe
#
# Installs silently, checks the files, shortcuts and uninstall entry, runs the installed CLI,
# installs again over itself (the upgrade path), then uninstalls and checks that the data
# folder was left alone. It changes the current user's profile, so run it on a CI runner or a
# throwaway VM, not on a PC with a real OpenEliteDangerous install.

param([Parameter(Mandatory = $true)][string]$Setup)

$ErrorActionPreference = 'Stop'
$Setup = (Resolve-Path $Setup).Path
if ((Split-Path -Leaf $Setup) -notmatch '^OpenEliteDangerous-v(.+)-windows-setup\.exe$') {
    throw "Unexpected installer name: $Setup"
}
$version = $Matches[1]

$app = Join-Path $env:LOCALAPPDATA 'Programs\OpenEliteDangerous'
$data = Join-Path $env:LOCALAPPDATA 'OpenEliteDangerous'
$startMenu = Join-Path ([Environment]::GetFolderPath('Programs')) 'OpenEliteDangerous.lnk'
$desktop = Join-Path ([Environment]::GetFolderPath('Desktop')) 'OpenEliteDangerous.lnk'
$uninstallKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\{FED03B76-15FD-4089-8213-CCC315346792}_is1'
$logDir = Join-Path ([IO.Path]::GetTempPath()) 'openelite-installer-smoke'
New-Item -ItemType Directory -Force $logDir | Out-Null

function Step($msg) { Write-Host "==> $msg" -ForegroundColor Cyan }
function Check($ok, $msg) { if (-not $ok) { throw "FAILED: $msg" }; Write-Host "  ok  $msg" }

function Install($name) {
    $log = Join-Path $logDir "$name.log"
    $p = Start-Process -FilePath $Setup -Wait -PassThru -ArgumentList @(
        '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/CURRENTUSER', '/TASKS=desktopicon', "/LOG=`"$log`"")
    if ($p.ExitCode -ne 0) { Get-Content $log -ErrorAction SilentlyContinue | Out-Host; throw "setup exited $($p.ExitCode)" }
}

if (Test-Path $uninstallKey) { throw 'OpenEliteDangerous is already installed for this user; run this on a clean machine' }

# stands in for the commander's settings and keys
New-Item -ItemType Directory -Force $data | Out-Null
$marker = Join-Path $data 'installer-smoke-marker.txt'
Set-Content $marker 'keep me'

Step "Install $version"
Install 'install'
foreach ($f in 'OpenEliteDangerous.exe', 'openelite-cli.exe', '_internal', 'unins000.exe', 'LICENSE.txt',
    'THIRD_PARTY_LICENSES.txt', '_internal\openelite\app\static\index.html', '_internal\openelite\kb_data\vendor') {
    Check (Test-Path (Join-Path $app $f)) "$app\$f"
}
Check (Test-Path $startMenu) "Start menu shortcut $startMenu"
Check (Test-Path $desktop) "desktop shortcut $desktop"
$entry = Get-ItemProperty $uninstallKey
Check ($entry.DisplayVersion -eq $version) "uninstall entry version $($entry.DisplayVersion)"
Check ($entry.DisplayName -eq 'OpenEliteDangerous') "uninstall entry name $($entry.DisplayName)"

$out = & (Join-Path $app 'openelite-cli.exe') --version
Check ($LASTEXITCODE -eq 0 -and "$out".Trim() -eq $version) "openelite-cli --version: $out"

Step 'Install again over the existing copy (upgrade path)'
$stale = Join-Path $app '_internal\stale-from-an-older-version.txt'
Set-Content $stale 'old'
Install 'upgrade'
Check (-not (Test-Path $stale)) 'old _internal files are cleared'
Check (Test-Path (Join-Path $app 'OpenEliteDangerous.exe')) 'app still installed'
Check (-not (Test-Path (Join-Path $app 'unins001.exe'))) 'one uninstaller, not a second install'

Step 'Uninstall'
Get-Process OpenEliteDangerous -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Process -FilePath (Join-Path $app 'unins000.exe') -Wait -ArgumentList '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART'
# the uninstaller re-launches itself from %TEMP% and returns at once, so wait for it
$deadline = (Get-Date).AddSeconds(120)
while (((Test-Path $uninstallKey) -or (Test-Path (Join-Path $app 'OpenEliteDangerous.exe'))) -and (Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 2
}
Check (-not (Test-Path $uninstallKey)) 'uninstall entry removed'
Check (-not (Test-Path (Join-Path $app 'OpenEliteDangerous.exe'))) 'program files removed'
Check (-not (Test-Path $startMenu)) 'Start menu shortcut removed'
Check (-not (Test-Path $desktop)) 'desktop shortcut removed'
Check ((Get-Content $marker -ErrorAction SilentlyContinue) -eq 'keep me') "data folder $data kept"
Remove-Item $marker

Write-Host 'Installer smoke test passed.' -ForegroundColor Green
