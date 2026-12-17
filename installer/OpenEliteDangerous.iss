; Inno Setup script for the Windows installer. Packs the PyInstaller folder (dist/OpenEliteDangerous).
;
; Build, from the repo root, after the PyInstaller build:
;   iscc /DAppVersion=0.1.0 installer\OpenEliteDangerous.iss
; Output: dist\OpenEliteDangerous-<version>-setup.exe
; Inno Setup 6: https://jrsoftware.org/isdl.php  (or: winget install JRSoftware.InnoSetup)
;
; Installs per user by default (no administrator prompt); the user can pick all users on the
; first page. The data folder (%LOCALAPPDATA%\OpenEliteDangerous: settings, keys, saved builds)
; is not touched by install or uninstall.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define AppName "OpenEliteDangerous"
#define AppExe "OpenEliteDangerous.exe"
#define Repo "https://github.com/AES256Afro/OpenEliteDangerous"

[Setup]
; AppId ties upgrades and uninstall together: never change it.
AppId={{EF7A1D75-14DD-46CB-801A-0EBF97BF5027}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=AES256Afro
AppPublisherURL={#Repo}
AppSupportURL={#Repo}/issues
AppUpdatesURL={#Repo}/releases
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputDir=..\dist
OutputBaseFilename={#AppName}-{#AppVersion}-setup
SetupIconFile=..\packaging\icon.ico
UninstallDisplayIcon={app}\{#AppExe}
LicenseFile=..\LICENSE
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\OpenEliteDangerous\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
; An upgrade replaces the bundled Python files wholesale so nothing stale is left behind.
Type: filesandordirs; Name: "{app}\_internal"

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
// The window is Edge WebView2. Windows 11 ships it; some Windows 10 machines lack it. Without it
// the app opens in the default browser instead, so this is a notice, not a stop.
function HasWebView2(): Boolean;
var
  Version: String;
begin
  Result :=
    (RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Version) and (Version <> '') and (Version <> '0.0.0.0')) or
    (RegQueryStringValue(HKCU, 'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Version) and (Version <> '') and (Version <> '0.0.0.0'));
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and (not HasWebView2()) and (not WizardSilent()) then
    MsgBox('The Microsoft Edge WebView2 runtime is not installed, so OpenEliteDangerous will open in your web browser instead of its own window.' + #13#10 + #13#10 +
      'To get the window, install the Evergreen runtime (free, from Microsoft):' + #13#10 +
      'https://developer.microsoft.com/microsoft-edge/webview2/', mbInformation, MB_OK);
end;
