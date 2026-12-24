; -*- coding: utf-8 -*-
; 生蚝破甲 v2.2 · Inno Setup 安装脚本
; 用法: ISCC.exe 生蚝破甲-v2.2.0-setup.iss

#define MyAppVersion "2.2.0"
#define MyAppName "生蚝破甲"
#define MyAppPublisher "生蚝网络"
#define MyAppExeName "生蚝破甲-v2.2.0.exe"

[Setup]
AppId={{ShenghaoPoJiaV22-7E1B-4A2C-9D3F-5B8C0A1E2F3D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\生蚝破甲
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
SetupIconFile=D:\生蚝\生蚝破甲\policy\生蚝破甲.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesAllowed=x64compatible
Compression=lzma2/max
SolidCompression=yes
PrivilegesRequired=lowest
CloseApplications=force
WizardStyle=modern
ShowLanguageDialog=no
DisableDirPage=no
OutputBaseFilename=生蚝破甲-v2.2.0-Setup
OutputDir=D:\生蚝\生蚝破甲3

[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加任务："; Flags: checkedonce
Name: "startmenu"; Description: "创建开始菜单快捷方式"; GroupDescription: "附加任务："; Flags: checkedonce

[Files]
Source: "D:\生蚝\生蚝破甲3\生蚝破甲-v2.2.0.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: startmenu
Name: "{group}\卸载 {#MyAppName}"; Filename: "{uninstallexe}"; Tasks: startmenu
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon; IconFilename: "{app}\{#MyAppExeName}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "立即运行 {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  ResultCode: Integer;
begin
  Result := '';
  Exec(ExpandConstant('{cmd}'),
    '/c taskkill /f /im 生蚝破甲-v2.2.0.exe >nul 2>&1',
    '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
end;

[UninstallRun]
Filename: "{cmd}"; Parameters: "/c taskkill /f /im 生蚝破甲-v2.2.0.exe >nul 2>&1"; \
    Flags: runhidden runascurrentuser waituntilterminated; RunOnceId: "KillPoJiaV22"
