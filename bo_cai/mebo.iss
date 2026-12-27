; Bộ cài Mebo (Inno Setup 6). Gọi: ISCC /DBan=0.3.0 /DNguon=<folder đã gom> /O<folder ra> mebo.iss
[Setup]
AppId={{6B7B6F0E-6C0C-4E0B-9C51-3C0D7A7E2B11}
AppName=Mebo
AppVersion={#Ban}
AppVerName=Mebo {#Ban}
AppPublisher=Sabole023
AppPublisherURL=https://github.com/Sabole023/Mebo
VersionInfoVersion={#Ban}
DefaultDirName={localappdata}\Programs\Mebo
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
DisableProgramGroupPage=yes
DisableWelcomePage=yes
AppMutex=BanDung-mot-cua-so
CloseApplications=no
WizardStyle=modern dark
SetupIconFile={#Nguon}\ui\mebo.ico
UninstallDisplayIcon={app}\ui\mebo.ico
OutputBaseFilename=Mebo-Cai-Dat
Compression=lzma2/max
SolidCompression=yes

[Messages]
SetupAppTitle=Cài đặt
SetupWindowTitle=Cài đặt %1
UninstallAppTitle=Gỡ cài đặt
UninstallAppFullTitle=Gỡ cài đặt %1
ButtonBack=< &Quay lại
ButtonNext=&Tiếp >
ButtonInstall=&Cài đặt
ButtonCancel=Hủy
ButtonFinish=&Xong
ButtonYes=&Có
ButtonNo=&Không
ButtonBrowse=&Chọn...
ButtonWizardBrowse=&Chọn...
ExitSetupTitle=Dừng cài đặt
ExitSetupMessage=Mebo chưa cài xong. Dừng lại bây giờ?
WizardSelectDir=Nơi cài đặt
SelectDirDesc=Mebo sẽ nằm ở đâu?
SelectDirLabel3=Mebo được cài vào folder dưới đây.
SelectDirBrowseLabel=Bấm Tiếp để dùng folder này, hoặc Chọn để đổi.
DiskSpaceGBLabel=Cần ít nhất [gb] GB trống.
DiskSpaceMBLabel=Cần ít nhất [mb] MB trống.
DirExists=Folder này đã có:%n%n%1%n%nCài vào đó?
DirExistsTitle=Folder đã có
WizardSelectTasks=Tùy chọn
SelectTasksDesc=Bạn muốn làm thêm gì?
SelectTasksLabel2=Chọn rồi bấm Tiếp.
WizardReady=Sẵn sàng cài
ReadyLabel1=Mebo sẵn sàng cài vào máy bạn.
ReadyLabel2a=Bấm Cài đặt để bắt đầu, hoặc Quay lại để xem lại.
ReadyLabel2b=Bấm Cài đặt để bắt đầu.
ReadyMemoDir=Nơi cài:
ReadyMemoTasks=Làm thêm:
WizardPreparing=Đang chuẩn bị
PreparingDesc=Đang chuẩn bị cài Mebo.
WizardInstalling=Đang cài
InstallingLabel=Chờ một chút trong lúc cài Mebo.
FinishedHeadingLabel=Đã cài xong Mebo
FinishedLabelNoIcons=Mebo đã có trên máy bạn.
FinishedLabel=Mở Mebo bằng biểu tượng vừa tạo, rồi vào Cài đặt để chọn AI và folder dự án.
ClickFinish=Bấm Xong để đóng.
RunEntryExec=Mở %1
StatusCreateDirs=Đang tạo folder...
StatusExtractFiles=Đang chép file...
StatusCreateIcons=Đang tạo biểu tượng...
StatusRunProgram=Đang hoàn tất...
StatusRollback=Đang hoàn tác...
SetupAborted=Chưa cài được Mebo.%n%nSửa lỗi rồi chạy lại.
SetupAppRunningError=Mebo (hoặc Bàn Dựng) đang mở.%n%nĐóng lại rồi bấm OK, hoặc Hủy để thoát.
UninstallAppRunningError=Mebo (hoặc Bàn Dựng) đang mở.%n%nĐóng lại rồi bấm OK, hoặc Hủy để thoát.
ConfirmUninstall=Gỡ %1 khỏi máy? Dự án, cài đặt và hồ sơ của bạn vẫn được giữ.
UninstallStatusLabel=Chờ một chút trong lúc gỡ %1.
WizardUninstalling=Đang gỡ
StatusUninstalling=Đang gỡ %1...
UninstalledAll=Đã gỡ %1.
UninstalledMost=Đã gỡ %1. Cài đặt và hồ sơ của bạn vẫn còn trong folder cài.

[Tasks]
Name: bieutuong; Description: "Tạo biểu tượng trên màn hình"
Name: ffmpeg; Description: "Tải và cài FFmpeg từ gyan.dev bằng winget (khoảng 110 MB, giấy phép GPL)"; Check: ThieuFFmpeg
Name: autoeditor; Description: "Tải Auto Editor từ GitHub để tìm khoảng lặng (44 MB, miễn phí)"

[Files]
Source: "{#Nguon}\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Mebo"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\mebo.pyw"""; WorkingDir: "{app}"; IconFilename: "{app}\ui\mebo.ico"; AppUserModelID: "Sabole.Mebo"
Name: "{autodesktop}\Mebo"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\mebo.pyw"""; WorkingDir: "{app}"; IconFilename: "{app}\ui\mebo.ico"; AppUserModelID: "Sabole.Mebo"; Tasks: bieutuong

[Run]
Filename: "{cmd}"; Parameters: "/c winget install --id Gyan.FFmpeg.Essentials --exact --source winget --accept-source-agreements --accept-package-agreements --disable-interactivity"; StatusMsg: "Đang tải FFmpeg, có thể mất vài phút..."; Flags: runhidden; Tasks: ffmpeg
Filename: "{app}\python\python.exe"; Parameters: "-X utf8 -m mebo.bo_sung auto_editor"; WorkingDir: "{app}"; StatusMsg: "Đang tải Auto Editor..."; Flags: runhidden; Tasks: autoeditor
Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\mebo.pyw"""; WorkingDir: "{app}"; Description: "Mở Mebo"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
; phần do app tự sinh hoặc tự cập nhật; caidat.json và hồ sơ người dùng không nằm ở đây
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\mebo"
Type: filesandordirs; Name: "{app}\ui"
Type: filesandordirs; Name: "{app}\bo-sung"

[Code]
function ThieuFFmpeg: Boolean;
begin
  Result := FileSearch('ffmpeg.exe', GetEnv('PATH')) = '';
end;