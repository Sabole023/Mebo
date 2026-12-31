# 3b. Hiệu ứng, chuyển cảnh, bộ lọc và chữ

Đọc khi bản dựng cần một trong các thứ này. Mỗi thứ là một ô trong `plan.csv`, người dùng thấy và sửa được từng thứ trong app. Không vẽ sẵn thành file `.mov` nếu bảng dưới đã có. Motion graphic (tiêu đề đồ họa, số liệu, bảng tên, giấy khen, khung ảnh) ở `3c-do-hoa.md`.

## Khi nào dùng

- Mỗi hiệu ứng phải trả lời được: người xem cảm thấy gì ở đúng giây này? Không trả lời được thì cắt thẳng.
- Phim kể chuyện, du lịch, gia đình: phần lớn là cắt thẳng, chuyển cảnh để dành cho đổi ngày, đổi nơi, đổi mạch. Một phim thường chỉ hai tới ba kiểu chuyển cảnh.
- Recap, vlog, phim vui: chỗ sang phần mới hoặc đổi nơi nên có chuyển cảnh, khoảng 2 tới 5 cái mỗi phút, lấy từ cột chuyển cảnh hợp của bộ đồ họa đang dùng (`3c-do-hoa.md`). Cắt thẳng cả phim thì nhịp bị phẳng. Trong lòng một phần, trước câu chốt của miếng hài và quanh cảnh xúc động vẫn cắt thẳng.
- Hài: hiệu ứng rơi đúng nhịp của câu đùa hoặc phản ứng, ngắn (0,3 tới 1 giây), rồi trả lại hình bình thường ngay. Dùng cùng một trò tới lần thứ ba thì phải đổi.
- Vút, lao, xoáy cần hai cảnh cùng chiều chuyển động. Chớp và rung đặt trùng phách nhạc.
- Bộ lọc không thay cho khâu chỉnh màu. Chỉ dùng khi cảnh cố ý khác hẳn: hồi tưởng, giấc mơ, băng cũ.
- Độ mạnh 1 là nhiều nhất. Bắt đầu ở 0.4 tới 0.6, trừ khi cố ý lố.

## Âm thanh và sticker có sẵn

Khi app đã đặt file `Project/Docs/kho/danh-sach.txt` thì đọc nó trước lúc thêm SFX hay sticker: mỗi dòng là đường dẫn chép thẳng vào cột `file`, tên, nhóm, độ dài. Nhóm **Của tôi** là đồ người dùng tự thêm, hợp cảnh thì ưu tiên.

- Tiếng: đặt ở A2 trở lên, `gain` khoảng -14 tới -8 khi có lời nói, đúng khung xảy ra hành động. Tiếng vụt đặt sớm hơn chỗ cắt 3 tới 5 khung.
- Phim hài: tiếng meme rơi ngay sau câu đùa, để nửa giây im trước nó. Tiếng "im lặng" như dế kêu dùng khi không ai cười. Mỗi tiếng meme một, hai lần trong cả phim.
- Phim lắng, kỷ niệm, tài liệu: không dùng nhóm Meme, Hài. Thường chỉ cần tiếng thật.
- Sticker: lớp trên V1, `hinh` là `co:0.3 x:0.25 y:-0.2` rồi chỉnh để không che mặt và chữ. Hiện 1 tới 3 giây. Cho nảy ra: `co:0@0~em>0.36@0.15~em>0.3@0.25`. Tối đa hai sticker cùng lúc.

Mã `rieng_…` ở cuối `kho/danh-sach.txt` là hiệu ứng và chuyển cảnh người dùng tự thêm vào app. Dùng y như mã có sẵn, ghi vào cột `fx` hoặc `chuyen`. Người dùng đã tự chọn nên ưu tiên khi hợp cảnh. Không tự đặt ra mã mới.

## Cách viết

```
track,file,in,out,start,fade,note,fx,chuyen,chu,kieu,hinh
V1+A1,../../Video raw/A roll/A2.mp4,1,4,,12,SC02,rung:0.5 hat_phim:0.3,vut_trai,,,
V3,,0,1.2,6.5,,Dí mặt,phong_cuoi:0.8,,,,
V4,,0,3,0.5,,Tiêu đề,,,Phở bò *nóng hổi*,k:tieu_de mau:ffffff,
```

- `fx`: `tên:độ mạnh`, cách nhau bằng dấu cách, chạy từ trái sang. `tên/2:0.5` là nhanh gấp đôi. Đổi dần theo giây của clip: `rung:0@0~em>1@0.5`. Đặt ở dòng clip thì chỉ clip đó đổi. Dòng riêng ở lớp cao hơn, để trống `file`, thì phủ lên mọi lớp bên dưới.
- `chuyen`: kiểu chuyển từ clip trước sang, chỉ ở V1 và cần `fade` (số khung, chẵn). Trống là mờ dần. Hai clip không còn hình dư ở chỗ cắt thì viết `vut_trai:giu`, hình đứng lại ở mép.
- `chu`: nội dung, để trống `file`. `\n` là xuống dòng, `*từ*` là tô màu nhấn. `in` là 0, `out` là số giây hiện.
- `kieu`: bắt đầu bằng `k:` và một kiểu có sẵn, rồi thêm mục nào muốn khác. `phong` (tên phông, dấu cách đổi thành `_`), `co` cỡ (phần trăm cạnh ngắn của khung), `dam` `ng` `hoa` là 0 hoặc 1 (đậm, nghiêng, viết hoa), `mau` `mau2` `maut` màu chữ, màu thứ hai, màu nhấn (6 ký tự hex, không có dấu thăng), `vien` `mauv` viền, `bong` `sang` `maub` bóng và phát sáng, `nen` `hop`/`dong` với `maun` `don` `bo`, `can` `trai`/`giua`/`phai`, `vt` chỗ đặt: hàng `t` `g` `d` (trên, giữa, dưới) rồi cột `t` `g` `p` (trái, giữa, phải), `ley` `le` cách mép, `rong` bề ngang tối đa, `gc` giãn chữ, `gd` giãn dòng, `dong` số dòng tối đa.
  - Chuyển động: `vao` và `ra` (`mo`, `len`, `xuong`, `trai`, `phai`, `phong`, `thu`, `nay`, `xoay`, `lat`, `nhoe`, `go`, `tung_tu`, `tung_chu`, `nay_chu`, `roi`), dài `tv` và `tr` giây. `lap`: `tho`, `rung`, `lac`, `song`, `nhap_nhay`, `cau_vong`. `tu` tô từ đang nói: `mau`, `nen`, `hien`, `to`.
- `hinh` thêm mục `hoa`, cách hòa với lớp dưới: `nhan` tối lại, `sang` bỏ nền đen (lửa, khói, vệt sáng quay trên nền đen), `chong` đậm hơn, `cong` cộng sáng, `toi` lấy chỗ tối. Không dùng ở V1.
- Phụ đề: một dòng duy nhất do `tieng_noi.py gan` ghi, `chu` là `@phu-de.srt`. Không viết từng câu thành từng dòng.

## Chữ đọc được

- Video dọc: chữ nằm trong khoảng cách mép trên 7%, dưới 20%, phải 13%, trái 6%, vì nút của TikTok và Reels che phần còn lại.
- Tiêu đề hiện ít nhất 1,5 giây, và đủ để đọc hai lần. Cùng lúc chỉ một thứ để đọc.
- Phim chỉ nên có một phông cho tiêu đề và một phông cho phụ đề.
- Xem lại bằng `vedit.py preview` ở đúng giây có chữ: không đè mặt, không tràn khung.

## Kiểu chữ có sẵn

- Tiêu đề: `don_gian` Đơn giản, `tieu_de` Tiêu đề lớn, `dien_anh` Điện ảnh, `tap_chi` Tạp chí, `toi_gian` Tối giản, `hien_dai` Hiện đại, `the_thao` Thể thao, `retro` Hoài cổ, `cong_nghe` Công nghệ
- Giới thiệu: `chuong` Tên chương, `ten_nguoi` Tên người, `dia_diem` Địa điểm, `ngay_gio` Ngày giờ máy quay, `trich_dan` Trích dẫn, `credit` Cuối phim
- Vlog: `viet_tay` Viết tay, `nhat_ky` Nhật ký, `de_thuong` Dễ thương, `keo_ngot` Kẹo ngọt, `thu_phap` Bay bướm, `nhan_dan` Nhãn dán
- Hài: `meme` Meme, `het_hon` Hết hồn, `truyen_tranh` Truyện tranh, `ngo_ngac` Ngơ ngác, `thua_roi` Thua rồi, `cau_vong` Cầu vồng, `neon` Đèn neon
- Phụ đề: `pd_gon` Gọn, `pd_nen` Nền đen, `pd_vang` Vàng dễ đọc, `pd_phim` Phim rạp, `pd_tiktok` TikTok, `pd_nhay` Nền chạy theo lời, `pd_tung_tu` Hiện theo lời, `pd_to` Phóng từ đang nói

## Hiệu ứng (`fx`)

- Chuyển động: `rung` Rung máy, `rung_manh` Rung mạnh, `nhip_dap` Đập theo nhịp, `tho` Phóng nhè nhẹ, `lac` Lắc lư, `giat` Giật từng nấc
- Hài: `phong_cuoi` Dí sát mặt, `phong_mat` Phồng giữa hình, `bop_mat` Bóp giữa hình, `mat_ca` Mắt cá, `tia_truyen` Tia truyện tranh, `nhay_hinh` Nhảy hình
- Mờ: `mo` Làm mờ, `mo_vien` Mờ quanh viền, `mo_tren_duoi` Mờ trên dưới, `mo_tam` Mờ lao tới, `mo_ngang` Mờ vệt ngang, `mo_xoay` Mờ xoáy
- Ánh sáng: `phat_sang` Phát sáng, `mo_ao` Mơ màng, `lot_sang` Vệt sáng phim, `tia_nang` Tia nắng, `chop` Chớp trắng, `chop_cat` Chớp ở đầu clip, `dom_sang` Đốm sáng, `lap_lanh` Lấp lánh
- Hoài cổ: `vhs` Băng VHS, `hat_phim` Hạt phim, `phim_cu` Phim xưa, `crt` Màn hình cũ, `nhieu_tv` Nhiễu sóng, `may_quay` Khung máy quay
- Lỗi hình: `quang_sai` Lệch màu, `glitch` Nhiễu số, `vo_khoi` Vỡ khối, `lech_dong` Lệch dòng, `pixel` Ô vuông to
- Vẽ lại: `tram` Chấm báo in, `net_ve` Nét bút chì, `hoat_hinh` Hoạt hình, `tach_mau` Tách mảng màu, `am_ban` Âm bản, `nhiet` Camera nhiệt, `nhin_dem` Nhìn đêm
- Khung: `vien_toi` Tối bốn góc, `dien_anh` Dải đen điện ảnh, `khung_trang` Khung ảnh trắng, `guong_doc` Gương trái phải, `guong_ngang` Gương trên dưới, `kinh_van_hoa` Kính vạn hoa, `chia_ba` Chia ba khung, `chia_bon` Chia bốn khung
- Biến dạng: `gon_song` Gợn sóng, `xoan` Xoắn, `hoi_nong` Hơi nóng
- Thời tiết: `mua` Mưa, `tuyet` Tuyết, `suong` Sương mù, `bui` Bụi bay
- Cắt hình: `mn_tron` Mặt nạ tròn, `mn_o` Mặt nạ bo góc, `mn_ngang` Mặt nạ dải ngang, `mn_cheo` Mặt nạ chéo, `mn_tim` Mặt nạ trái tim, `mn_mem` Viền tan mềm, `xoa_xanh_la` Xóa phông xanh lá, `xoa_xanh_duong` Xóa phông xanh dương

## Bộ lọc (`fx`, mỗi clip một cái, viết đầu tiên)

- `trong` Trong trẻo, `da_sang` Da sáng, `kem` Kem, `hong_phan` Hồng phấn, `han_quoc` Phim Hàn, `nhat_ban` Phim Nhật, `am` Ấm, `mat` Mát, `nang_som` Nắng sớm, `hoang_hon` Hoàng hôn, `mua_thu` Mùa thu, `mua_dong` Mùa đông, `teal_cam` Xanh cam điện ảnh, `rung_xanh` Rừng xanh, `bien` Biển, `sa_mac` Sa mạc, `mon_ngon` Món ngon, `dam_da` Đậm đà, `bac_mau` Bạc màu, `phim_nhua` Phim nhựa, `co_dien` Thập niên 70, `polaroid` Ảnh lấy liền, `nau_xua` Nâu xưa, `ca_phe` Cà phê, `den_trang` Đen trắng, `den_trang_gat` Đen trắng gắt, `u_toi` U tối, `dem_xanh` Đêm xanh, `neon` Đèn neon, `matrix` Xanh máy tính

## Chuyển cảnh (`chuyen`)

- Cơ bản: `mo` Mờ dần, `toi` Qua màn đen, `trang` Qua màn trắng, `mo_net` Nhòe rồi rõ, `chop_trang` Chớp trắng, `sang_bung` Bừng sáng
- Trượt: `truot_trai` Trượt đè trái, `truot_phai` Trượt đè phải, `truot_len` Trượt đè lên, `truot_xuong` Trượt đè xuống, `day_trai` Đẩy trái, `day_phai` Đẩy phải, `day_len` Đẩy lên, `day_xuong` Đẩy xuống, `keo_trai` Kéo đi trái, `keo_phai` Kéo đi phải, `keo_len` Kéo đi lên, `keo_xuong` Kéo đi xuống, `day_nay` Đẩy có đà nảy
- Vút nhanh: `vut_trai` Vút trái, `vut_phai` Vút phải, `vut_len` Vút lên, `vut_xuong` Vút xuống, `xoay_vut` Xoáy vút, `rung_cat` Rung giật, `lia_cheo` Lia chéo, `lan_khung` Lăn khung hình, `lac_tay` Lắc tay máy
- Zoom: `phong_vao` Zoom in nhanh, `phong_ra` Zoom out nhanh, `zoom_vao_muot` Zoom in mượt, `zoom_ra_muot` Zoom out mượt, `zoom_giat` Zoom giật theo nhịp, `zoom_nay` Zoom nảy, `zoom_xoay` Zoom xoáy, `zoom_xuyen` Zoom xuyên qua điểm chọn
- Chất phim: `chay_cuon` Cháy cuộn phim, `giat_phim` Giật cuộn phim, `may_chieu` Máy chiếu slide, `mo_sang` Mơ sáng
- Nhịp nhanh: `chop_hai` Chớp hai cảnh theo phách
- Hình khối: `chia_ba_khung` Chia ba khung, `tron_mo` Vòng tròn mở, `tron_dong` Vòng tròn đóng, `thoi` Hình thoi, `tim` Trái tim, `sao` Ngôi sao, `o_co` Bàn cờ, `o_ngau` Ô ngẫu nhiên, `dai_lech` Dải so le, `dai_doc` Cột so le, `mat_nham` Chớp mắt, `thu_lai` Thu nhỏ rồi mở
- Đặc biệt: `bong_ma` Bóng ma, `guong_doi` Gương đôi, `hat` Tan thành hạt, `chay` Cháy giấy, `pixel` Vỡ ô vuông, `glitch` Nhiễu số, `nhieu_tv` Đổi kênh tivi, `song_nuoc` Gợn nước, `xoan` Xoắn vào nhau, `lech_mau` Tách màu, `lot_sang` Vệt sáng phim, `theo_sang` Theo vùng sáng, `muc_loang` Mực loang
- Giấy: `xe_giay` Xé giấy, `vo_giay` Vò giấy, `polaroid_bay` Ảnh polaroid bay, `vet_co` Vệt cọ sơn
- Gạt: `gat_trai` Gạt trái, `gat_phai` Gạt phải, `gat_len` Gạt lên, `gat_xuong` Gạt xuống, `gat_cheo` Gạt chéo, `gat_cheo_nguoc` Gạt chéo ngược, `mo_cua` Mở cửa ngang, `mo_cua_doc` Mở cửa dọc, `dong_cua` Khép cửa, `rem_doc` Rèm dọc, `rem_ngang` Rèm ngang, `kim_dong_ho` Kim đồng hồ, `man_san_khau` Màn sân khấu
- Không gian: `lat` Lật thẻ, `khoi_lap` Khối lập phương, `roi` Rơi xuống, `nay` Rơi nảy, `lat_trang` Lật trang
- Hay dùng. Phim: `mo` `toi` `trang` `mo_sang` `mo_net` `lot_sang` `chay_cuon` `tron_dong`. Vlog: `zoom_vao_muot` `vut_trai` `vut_phai` `lia_cheo` `xe_giay` `polaroid_bay` `may_chieu` `lac_tay`. TikTok: `zoom_giat` `zoom_nay` `zoom_xoay` `chop_hai` `lan_khung` `chia_ba_khung` `glitch` `day_nay`.
- `zoom_xuyen@0.3,0.6` là xuyên qua điểm ở 30% bề ngang, 60% bề cao của clip trước; bỏ trống là giữa khung. Chọn điểm có lỗ hay khoảng trống: cửa sổ, vòng tay, ống kính.
- Kiểu có nhịp (`zoom_giat` ba nhịp, `chop_hai` ba lần chớp) dài đúng một ô nhịp của nhạc thì các nhịp mới rơi vào phách. Zoom và lia hợp nhất khi hai cảnh cùng chiều máy.
- Độ dài: mờ và mơ 0,6 tới 1,2 giây; zoom, lia, lăn 0,3 tới 0,5 giây; giấy, polaroid, máy chiếu 0,8 tới 1,2 giây.
