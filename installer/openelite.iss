; Inno Setup 6 script for the Windows installer (OpenEliteDangerous-v<version>-windows-setup.exe).
;
; It wraps the PyInstaller one-folder build, so build that first:
;
;   uv run pyinstaller packaging/openelite.spec --noconfirm
;   uv run python packaging/third_party_notices.py dist/THIRD_PARTY_LICENSES.txt
;   powershell -ExecutionPolicy Bypass -File installer/build_installer.ps1
;
; Output: dist/OpenEliteDangerous-v<version>-windows-setup.exe
;
; What it does:
; - installs per user into %LOCALAPPDATA%\Programs\OpenEliteDangerous: no admin prompt, no
;   folder to choose;
; - adds a Start menu entry and, if ticked, a desktop shortcut;
; - registers an uninstaller under Settings > Apps > Installed apps;
; - installs a newer version over the old one in place (same AppId), clearing the old
;   _internal folder first so files a newer build dropped do not linger;
; - warns, without stopping, when the Microsoft Edge WebView2 Runtime that draws the window
;   is missing, and offers Microsoft's download page.
;
; The commander's data (settings, API keys, caches, the window's WebView2 profile) lives in
; %LOCALAPPDATA%\OpenEliteDangerous, a different folder this script never writes to, so
; upgrades and uninstalls leave it alone.
;
; The version is not written here: it is read from OpenEliteDangerous.exe, whose version
; resource packaging/openelite.spec fills from src/openelite/__init__.py (the single version
; source). Pass /DAppVersion=x.y.z to ISCC to override it.

#define AppName "OpenEliteDangerous"
#define AppExe "OpenEliteDangerous.exe"
#define RepoDir AddBackslash(SourcePath) + ".."
#define BuildDir RepoDir + "\dist\OpenEliteDangerous"

#if !FileExists(BuildDir + "\" + AppExe)
  #error dist\OpenEliteDangerous\OpenEliteDangerous.exe is missing: run the PyInstaller build first
#endif
#if !FileExists(RepoDir + "\dist\THIRD_PARTY_LICENSES.txt")
  #error dist\THIRD_PARTY_LICENSES.txt is missing: run packaging\third_party_notices.py first
#endif

#ifndef AppVersion
  #define AppVersion GetStringFileInfo(BuildDir + "\" + AppExe, "ProductVersion")
#endif
#if AppVersion == ""
  #error Could not read the version from OpenEliteDangerous.exe; pass /DAppVersion=x.y.z
#endif
; numeric a.b.c.d form for the setup file's own version resource
#define AppVersionNumbers GetVersionNumbersString(BuildDir + "\" + AppExe)

[Setup]
; Never change the AppId: Windows uses it to recognize an existing install, which is what
; makes upgrades replace the old version instead of installing a second copy.
AppId={{FED03B76-15FD-4089-8213-CCC315346792}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=OpenEliteDangerous contributors
AppPublisherURL=https://github.com/AES256Afro/OpenEliteDangerous
AppSupportURL=https://github.com/AES256Afro/OpenEliteDangerous/issues
AppUpdatesURL=https://github.com/AES256Afro/OpenEliteDangerous/releases
AppCopyright=MIT License
VersionInfoVersion={#AppVersionNumbers}
VersionInfoProductName={#AppName}
VersionInfoDescription={#AppName} Setup

; per-user install: {autopf} is %LOCALAPPDATA%\Programs in this mode
PrivilegesRequired=lowest
DefaultDirName={autopf}\{#AppName}
DisableDirPage=yes
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
UsePreviousAppDir=no

ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0

SetupIconFile={#RepoDir}\packaging\icon.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
WizardStyle=modern
; close a running OpenEliteDangerous (it holds its files open) before upgrading or uninstalling
CloseApplications=yes
RestartApplications=no

OutputDir={#RepoDir}\dist
OutputBaseFilename=OpenEliteDangerous-v{#AppVersion}-windows-setup
Compression=lzma2/max
SolidCompression=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
; an upgrade starts from a clean runtime folder
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#BuildDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#RepoDir}\LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion
Source: "{#RepoDir}\dist\THIRD_PARTY_LICENSES.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
const
  // Microsoft's documented detection keys for the Evergreen WebView2 Runtime
  WebView2Client = 'Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';
  WebView2Url = 'https://developer.microsoft.com/microsoft-edge/webview2/';

function HasVersion(Root: Integer; Key: String): Boolean;
var
  V: String;
begin
  Result := RegQueryStringValue(Root, Key, 'pv', V) and (V <> '') and (V <> '0.0.0.0');
end;

function WebView2Installed: Boolean;
begin
  Result := HasVersion(HKLM32, 'SOFTWARE\' + WebView2Client)
    or HasVersion(HKLM64, 'SOFTWARE\' + WebView2Client)
    or HasVersion(HKCU, 'Software\' + WebView2Client);
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  ErrorCode: Integer;
begin
  if (CurStep = ssPostInstall) and not WebView2Installed then
  begin
    if SuppressibleMsgBox(
      'OpenEliteDangerous draws its window with the Microsoft Edge WebView2 Runtime, which ' +
      'this PC does not seem to have. Windows 11 and most Windows 10 PCs already include it.' + #13#10#13#10 +
      'Get the Evergreen Bootstrapper from Microsoft: ' + WebView2Url + #13#10#13#10 +
      'Open that page now?', mbConfirmation, MB_YESNO, IDNO) = IDYES then
      ShellExec('open', WebView2Url, '', '', SW_SHOWNORMAL, ewNoWait, ErrorCode);
  end;
end;
