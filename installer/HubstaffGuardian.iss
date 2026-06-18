; Inno Setup installer script for Hubstaff Guardian
; Creates a professional Windows installer

#define MyAppName "Hubstaff Guardian"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Hubstaff Guardian Team"
#define MyAppExeName "HubstaffGuardian.exe"
#define BuildDir "dist\HubstaffGuardian"

[Setup]
AppId={{6A9C5B3E-4F8D-4E9A-8B2C-5D7E9F1A3B5D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL=https://github.com/yourusername/hubstaff-guardian
AppSupportURL=https://github.com/yourusername/hubstaff-guardian/issues
AppUpdatesURL=https://github.com/yourusername/hubstaff-guardian/releases
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=LICENSE
; Uncomment the following line to run the installer with administrator rights
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=no
OutputDir=installer\output
OutputBaseFilename=HubstaffGuardianSetup
SetupIconFile=resources\icon.ico
Compression=lzma
SolidCompression=yes
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}
WizardStyle=modern
ShowLanguageDialog=no
LanguageDetectionMethod=uilanguage

; Create Windows Start Menu shortcuts
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 0,6.1
Name: "startupfolder"; Description: "Start {#MyAppName} with Windows"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checked

[Files]
; Copy application files
Source: "{#BuildDir}\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#BuildDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; Copy license and documentation
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "docs\*"; DestDir: "{app}\docs"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{autoquicklaunch}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: quicklaunchicon
Name: "{autostartup}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: startupfolder

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[InstallDelete]
; Clean up old versions
Type: filesandordirs; Name: "{app}\*"
