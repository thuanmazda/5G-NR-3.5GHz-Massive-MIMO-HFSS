Language: [Tiếng Việt](README.md) | **English**

# 3.5 GHz 5G NR Microstrip Patch and Massive MIMO Antenna Array

This repository contains Ansys HFSS simulation models, Python and VBScript automation scripts for array generation and report plotting, and the LaTeX report source for a 3.5 GHz (5G NR n78) microstrip patch single element and 4x4, 8x8, and 16x16 planar antenna arrays.

## Repository Structure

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

## Single-Element Specifications

The baseline radiator is an inset-fed rectangular microstrip patch antenna designed on an FR4 substrate:

- Center frequency: 3.50 GHz
- Substrate: FR4 ($\varepsilon_r = 4.4$, $\tan\delta = 0.02$, thickness $h = 1.60$ mm)
- Patch dimensions: $L = 19.60$ mm, $W = 28.00$ mm
- Substrate and ground plane size: $L_g \times W_g = 40.00 \times 40.00$ mm
- 50-ohm microstrip inset feed: feed width $w_f = 3.09$ mm, inset depth $y_0 = 6.00$ mm, gap width $g = 1.00$ mm

## Summary of Ansys HFSS Simulation Results

| Configuration | Elements | Element Spacing | Gain | Half-Power Beamwidth | Sidelobe Level / Return Loss |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Single element | 1 | — | 4.40 dBi | $80.0^\circ \times 80.0^\circ$ | $S_{11} = -15.14$ dB at 3.50 GHz |
| 4x4 array | 16 | 42.85 mm | 14.75 dBi | $25.4^\circ \times 25.4^\circ$ | SLL $-13.5$ dB |
| 8x8 array | 64 | 42.85 mm | 19.82 dBi (Realized 19.11 dBi) | $12.1^\circ \times 12.5^\circ$ | SLL $-13.3$ dB |
| 16x16 array | 256 | 42.85 mm | 25.40 dBi | $6.3^\circ \times 6.3^\circ$ | Array Factor from single element |

## Usage

1. **Open HFSS models:** Open the `.aedt` project files in `hfss/` using Ansys Electronics Desktop (Ansys HFSS). Simulation result caches (`.aedtresults`) have been removed to keep the repository lightweight; run **Analyze** in HFSS to regenerate field solutions.
2. **Run automation scripts:** In Ansys HFSS, go to `Tools -> Run Script...` and select the desired `.py` or `.vbs` script inside `scripts/python/` or `scripts/vbs/`.
3. **View or compile the LaTeX report:** Read the pre-built `report/main.pdf` or recompile from source:

```bash
cd report
pdflatex main.tex
pdflatex main.tex
```
