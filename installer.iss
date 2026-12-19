[Setup]
AppName=Calculator
AppVersion=1.0.0
DefaultDirName={autopf}\Calculator
DefaultGroupName=Calculator
OutputDir=installer_out
OutputBaseFilename=calculator_setup
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\calculator.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Calculator"; Filename: "{app}\calculator.exe"
