# Cài thật bằng bộ cài, mở cửa sổ thật, rồi gỡ. Chỉ chạy trên máy ảo của GitHub.
param([Parameter(Mandatory)][string]$BoCai)
$ErrorActionPreference = 'Stop'
if (-not $env:GITHUB_ACTIONS) { throw 'Chỉ chạy trên GitHub Actions' }
function Hong($m) { Write-Host "::error::$m"; exit 1 }
$dich = Join-Path $env:RUNNER_TEMP 'Thư mục thử\Mebo'; $log = Join-Path $env:RUNNER_TEMP 'cai.log'
$p = Start-Process $BoCai "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /TASKS=`"bieutuong,ffmpeg,autoeditor`" /DIR=`"$dich`" /LOG=`"$log`"" -Wait -PassThru
if ($p.ExitCode) { Hong "bộ cài trả mã $($p.ExitCode): $((Get-Content $log -Tail 5) -join ' | ')" }
if (-not (Test-Path "$([Environment]::GetFolderPath('Desktop'))\Mebo.lnk")) { Hong 'thiếu biểu tượng trên màn hình' }

Set-Location $dich
$kq = & .\python\python.exe -X utf8 -c "import shutil, pathlib, webview, clr, numpy, PIL, opentimelineio; from mebo import caidat; caidat.them_duong(pathlib.Path('.').resolve()); print(shutil.which('python'), '|', shutil.which('ffmpeg'))"
if ($LASTEXITCODE) { Hong 'Python kèm theo thiếu thư viện' }
if ($kq -notlike "$dich\python\python.exe |*") { Hong "lệnh python trỏ sai: $kq" }
if ($kq -like '*None') { Hong "không có FFmpeg nên không thử được Auto Editor: $kq" }
Write-Host "::notice::$kq"
$env:PATH = "$(Split-Path ($kq -split ' \| ')[1])$([IO.Path]::PathSeparator)$env:PATH"  # app tự thêm đường dẫn này khi mở

$ae = "$dich\bo-sung\auto_editor\auto-editor.exe"
if (-not (Test-Path $ae)) { Hong 'bộ cài không tải được Auto Editor' }
$thu = Join-Path $env:RUNNER_TEMP 'thu tieng'; New-Item -ItemType Directory "$thu\Project\Docs\app" -Force | Out-Null
& .\python\python.exe -X utf8 -c @"
import json, math, pathlib, struct, sys, wave
d = pathlib.Path(sys.argv[1])
with wave.open(str(d / 'a.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes(b''.join(struct.pack('<h', int(9000 * math.sin(i / 3)) if i < 16000 or i > 48000 else 0) for i in range(64000)))
(d / 'Project/Docs/app/cong-cu.json').write_text(json.dumps({'auto_editor': sys.argv[2], 'whisper': None}), 'utf-8')
"@ $thu $ae
Push-Location $thu
$kq = & "$dich\python\python.exe" -X utf8 "$dich\quy-trinh\skills\dung-video\scripts\tieng_noi.py" lang a.wav 2>&1 | Out-String
$ma = $LASTEXITCODE; Pop-Location
if ($ma -or $kq -notlike '*Auto Editor, giu 2 doan*') { Hong "Auto Editor chưa cho đúng mốc cắt (mã $ma): $(($kq -replace '\s+', ' ').Trim())" }
Write-Host "::notice::$(($kq -replace '\s+', ' ').Trim())"

$app = Start-Process .\python\pythonw.exe '"mebo.pyw"' -PassThru
foreach ($i in 1..40) { Start-Sleep 1; $app.Refresh(); if ($app.HasExited -or $app.MainWindowTitle -eq 'Mebo') { break } }
if ($app.HasExited -or $app.MainWindowTitle -ne 'Mebo') { Hong "không mở được cửa sổ (thoát: $($app.HasExited), tên: $($app.MainWindowTitle))" }
Start-Sleep 5
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$b = [Windows.Forms.Screen]::PrimaryScreen.Bounds; $anh = New-Object Drawing.Bitmap $b.Width, $b.Height
[Drawing.Graphics]::FromImage($anh).CopyFromScreen(0, 0, 0, 0, $anh.Size); $anh.Save("$env:RUNNER_TEMP\cua-so.png")
Stop-Process -Id $app.Id -Force; Start-Sleep 3

Set-Content caidat.json '{}' -Encoding utf8
Set-Location $env:RUNNER_TEMP
$p = Start-Process "$dich\unins000.exe" '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -Wait -PassThru
if ($p.ExitCode) { Hong "gỡ cài đặt trả mã $($p.ExitCode)" }
foreach ($i in 1..20) { if (-not (Test-Path "$dich\python")) { break }; Start-Sleep 1 }
if (Test-Path "$dich\python") { Hong 'gỡ xong vẫn còn Python' }
if (-not (Test-Path "$dich\caidat.json")) { Hong 'gỡ cài đặt làm mất cài đặt của người dùng' }
Write-Host '::notice::Cài, mở cửa sổ và gỡ đều đạt'
exit 0