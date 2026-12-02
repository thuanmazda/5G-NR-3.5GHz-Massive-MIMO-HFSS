Ngôn ngữ: **Tiếng Việt** | [English](README.en.md)

# Thiết kế và mô phỏng anten vi dải 3,5 GHz cho mạng 5G NR

Kho lưu trữ này chứa các mô hình mô phỏng điện từ trên Ansys HFSS, bộ mã nguồn tự động dựng mảng và xuất đồ thị, cùng mã nguồn báo cáo LaTeX cho đề tài thiết kế anten vi dải đơn và các cấu hình mảng phẳng 4x4, 8x8, 16x16 hoạt động tại tần số trung tâm 3,5 GHz thuộc băng tần 5G NR n78.

## Cấu trúc thư mục

```text
.
├── hfss/
│   ├── single_element/
│   │   └── Single_Patch_3p5GHz.aedt
│   └── arrays/
│       ├── Array_4x4_16T16R.aedt
│       ├── Array_8x8_64T64R.aedt
│       └── Array_16x16_Tool_From_Single.aedt
├── scripts/
│   ├── python/
│   │   ├── HFSS_SINGLE_TO_8x8_LIGHT_MESH_FROM_SINGLE.py
│   │   ├── tao_mang_4x4_16T16R.py
│   │   ├── tao_mang_8x8_64T64R.py
│   │   ├── tao_mang_16x16_256T256R.py
│   │   ├── tao_mang_16x16_hoan_chinh.py
│   │   └── xuat_do_thi_8x8.py
│   └── vbs/
│       ├── tao_mang_4x4_16T16R.vbs
│       ├── tao_mang_8x8_64T64R.vbs
│       ├── tao_mang_16x16_256T256R.vbs
│       ├── xuat_do_thi_8x8.vbs
│       └── xuat_do_thi_16x16.vbs
├── report/
│   ├── main.tex
│   ├── main.pdf
│   ├── sec1_tongquan.tex ... sec6_ketluan.tex
│   ├── appendix.tex
│   ├── references.tex
│   └── figures/
├── README.md
├── README.en.md
└── .gitignore
```

## Thông số phần tử anten đơn

Phần tử anten cơ sở được thiết kế theo dạng phiến vi dải hình chữ nhật tiếp điện trực tiếp qua rãnh khía trên chất nền FR4:

- Tần số trung tâm: 3,50 GHz
- Hằng số điện môi: $\varepsilon_r = 4{,}4$, hệ số suy hao $\tan\delta = 0{,}02$, độ dày chất nền $h = 1{,}60$ mm
- Kích thước phiến bức xạ: $L = 19{,}60$ mm, $W = 28{,}00$ mm
- Kích thước tấm nền và mặt đất: $L_g \times W_g = 40{,}00 \times 40{,}00$ mm
- Đường tiếp điện 50 ohm: bề rộng $w_f = 3{,}09$ mm, độ sâu rãnh khía $y_0 = 6{,}00$ mm, khe hở cách ly $g = 1{,}00$ mm

## Tóm tắt kết quả mô phỏng trên Ansys HFSS

| Cấu hình | Số phần tử | Khoảng cách phần tử | Độ lợi | Góc mở nửa công suất | Mức búp phụ / Hệ số phản xạ |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Anten đơn | 1 | — | 4,40 dBi | $80{,}0^\circ \times 80{,}0^\circ$ | $S_{11} = -15{,}14$ dB tại 3,50 GHz |
| Mảng 4x4 | 16 | 42,85 mm | 14,75 dBi | $25{,}4^\circ \times 25{,}4^\circ$ | Mức búp phụ $-13{,}5$ dB |
| Mảng 8x8 | 64 | 42,85 mm | 19,82 dBi (thực tế 19,11 dBi) | $12{,}1^\circ \times 12{,}5^\circ$ | Mức búp phụ $-13{,}3$ dB |
| Mảng 16x16 | 256 | 42,85 mm | 25,40 dBi | $6{,}3^\circ \times 6{,}3^\circ$ | Tính theo hệ số mảng từ phần tử đơn |

## Hướng dẫn sử dụng

1. **Mở mô hình mô phỏng:** Mở các tệp `.aedt` trong thư mục `hfss/` bằng Ansys Electronics Desktop (Ansys HFSS). Thư mục đã được dọn bỏ bộ nhớ tạm kết quả để giữ gọn nhẹ, có thể chạy giải lại trực tiếp trong phần mềm.
2. **Chạy mã nguồn dựng mảng và xuất đồ thị:** Trong giao diện Ansys HFSS, chọn `Tools -> Run Script...` rồi trỏ tới tệp `.py` hoặc `.vbs` tương ứng trong `scripts/python/` hoặc `scripts/vbs/`.
3. **Xem và biên dịch báo cáo LaTeX:** Mở trực tiếp tệp `report/main.pdf` hoặc biên dịch lại từ mã nguồn bằng lệnh:

```bash
cd report
pdflatex main.tex
pdflatex main.tex
```
