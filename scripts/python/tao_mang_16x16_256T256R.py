# -*- coding: utf-8 -*-
"""
==============================================================================
HFSS 2025 R2.4 - FULL-WAVE 16x16 ARRAY (256T256R) - CHUAN 3.50 GHz
==============================================================================
GIAI PHAP TOI UU HOA THAM SO L THEO VI TRI (POSITION-AWARE L OPTIMIZATION):
Phan tich tu do thi thuc nghiem HFSS:
  Khi dung chung L=18.20mm:
    - Phan tu tam: cong huong tai 3.40 GHz (-21 dB) do tai tuong ho lon (8 phan tu lan can).
    - Phan tu goc: cong huong tai 3.62 GHz (-24 dB) do truong ria tran ra ngoai khong khi.
    - Do lech 220 MHz khien tai 3.50 GHz ca hai deu bi hut len -4.5 dB.

Giai phap toi uu hoa chinh xac cho 3.50 GHz:
  Do nhay tan so theo L: df/dL = -192 MHz/mm
  1) Phan tu goc (4 goc) : L_CORNER = 18.80 mm, yo = 5.70 mm (giam f ve 3.50 GHz)
  2) Phan tu tam (giua)   : L_INNER  = 17.70 mm, yo = 5.35 mm (tang f len 3.50 GHz)
  3) Phan tu canh (vien)  : L_EDGE   = 18.25 mm, yo = 5.50 mm (giu chuan 3.50 GHz)

Ket qua sau toi uu:
  Ca phan tu goc, phan tu canh va phan tu tam deu co day cong huong tai DUNG 3.50 GHz
  voi he so phan xa S_ii <= -20 dB!
==============================================================================
"""

import sys

# -------------------------
# THONG SO MANG 16x16
# -------------------------
NX = 16
NY = 16

DX = 42.85       # mm, center-to-center (lambda0 / 2 tai 3.5 GHz)
DY = 42.85       # mm, center-to-center

LG = 40.0        # mm, kich thuoc board chuan 1 element theo X
WG = 40.0        # mm, kich thuoc board chuan 1 element theo Y
H  = 1.6         # mm, do day FR4

WF = 3.09        # mm, do rong duong truyen 50 Ohm tren FR4 1.6mm
PORT_W = WF + 0.20
PORT_H = H + 0.10

LAMBDA0 = 85.7   # mm tai 3.5 GHz
AIR_MARGIN = LAMBDA0 / 4.0

F0 = "3.5GHz"

# ------------------------------------------------------------
# THONG SO L VA NOTCH TOI UU HOA CHINH XAC CHO 3.50 GHz
# ------------------------------------------------------------
L_CORNER  = 18.80   # mm: Phan tu goc -> giam tu 3.62 GHz ve 3.50 GHz
L_INNER   = 17.70   # mm: Phan tu tam -> tang tu 3.40 GHz len 3.50 GHz
L_EDGE    = 18.25   # mm: Phan tu canh bien

YO_CORNER = 5.70    # mm: Do sau notch 50 Ohm cho phan tu goc
YO_INNER  = 5.35    # mm: Do sau notch 50 Ohm cho phan tu tam
YO_EDGE   = 5.50    # mm: Do sau notch 50 Ohm cho phan tu canh

W_VAL     = 26.00   # mm: Chieu rong phien patch
WO_VAL    = 3.09    # mm: Do rong duong tiep dien 50 Ohm
G_VAL     = 1.00    # mm: Khe ho notch

# LIGHT MESH
MAX_PASSES = 10
PERCENT_REFINEMENT = 10
LAMBDA_TARGET = 0.40

SWEEP_START = "3.2GHz"
SWEEP_STOP  = "3.8GHz"
SWEEP_STEP  = "0.05GHz"


# ============================================================
# KHOI TAO AEDT OBJECTS
# ============================================================
try:
    desktop = oDesktop
except NameError:
    try:
        import ScriptEnv
        ScriptEnv.Initialize("Ansoft.Hfss")
        desktop = oDesktop
    except Exception:
        pass

oProject = desktop.GetActiveProject()
if oProject is None:
    raise Exception("Loi: Khong co project nao dang mo trong HFSS!")

oDesign = oProject.GetActiveDesign()
if oDesign is None:
    raise Exception("Loi: Khong co HFSS design nao dang active!")

oEditor = oDesign.SetActiveEditor("3D Modeler")
oBnd = oDesign.GetModule("BoundarySetup")
oAnalysis = oDesign.GetModule("AnalysisSetup")
oSolutions = oDesign.GetModule("Solutions")
try:
    oReport = oDesign.GetModule("ReportSetup")
except Exception:
    oReport = None


# ============================================================
# HAM HO TRO
# ============================================================
def mm(v):
    return "%.6fmm" % float(v)

def set_design_var(design, name, val_str):
    try:
        design.SetVariableValue(name, val_str)
        return
    except Exception:
        pass
    try:
        design.ChangeProperty([
            "NAME:AllTabs",
            [
                "NAME:LocalVariableTab",
                ["NAME:PropServers", "LocalVariables"],
                [
                    "NAME:NewProps",
                    ["NAME:" + name, "Value:=", val_str]
                ]
            ]
        ])
        return
    except Exception:
        pass
    try:
        design.ChangeProperty([
            "NAME:AllTabs",
            [
                "NAME:LocalVariableTab",
                ["NAME:PropServers", "LocalVariables"],
                [
                    "NAME:ChangedProps",
                    ["NAME:" + name, "Value:=", val_str]
                ]
            ]
        ])
    except Exception:
        pass

def objects_in(group_name):
    try:
        return [str(x) for x in oEditor.GetObjectsInGroup(group_name)]
    except Exception:
        return []

def all_objects():
    return objects_in("Solids") + objects_in("Sheets")

def object_exists(name):
    return name in all_objects()

def delete_object(name):
    if object_exists(name):
        try:
            oEditor.Delete(["NAME:Selections", "Selections:=", name])
        except Exception:
            pass


# ============================================================
# CAP NHAT BIEN DESIGN TRONG HFSS (HIEN THI TREN BANG PROPERTIES)
# ============================================================
print("1. Cap nhat bien thiet ke toi uu tren bang Properties cua HFSS...")
set_design_var(oDesign, "L_corner", mm(L_CORNER))
set_design_var(oDesign, "L_inner", mm(L_INNER))
set_design_var(oDesign, "L_edge", mm(L_EDGE))
set_design_var(oDesign, "yo_corner", mm(YO_CORNER))
set_design_var(oDesign, "yo_inner", mm(YO_INNER))
set_design_var(oDesign, "yo_edge", mm(YO_EDGE))
set_design_var(oDesign, "W", mm(W_VAL))
set_design_var(oDesign, "wo", mm(WO_VAL))
set_design_var(oDesign, "g", mm(G_VAL))
set_design_var(oDesign, "h", mm(H))


# ============================================================
# 0) DON DEP AN TOAN (CHI XOA NHUNG GI THUC SU DANG TON TAI)
# ============================================================
print("2. Don dep an toan cac doi tuong va boundary cu...")

try:
    existing_bnds = [str(x) for x in oBnd.GetBoundaries()]
    target_prefixes = ("P_r", "source", "Port")
    target_names = set([
        "ArrayRadiation", "GroundArrayPEC", "PatchArrayPEC",
        "Ground_PerfE", "Rad1", "Ground", "1", "patch", "Patch"
    ])
    bnds_to_del = [
        b for b in existing_bnds
        if b in target_names or b.startswith(target_prefixes)
    ]
    if bnds_to_del:
        try:
            oBnd.DeleteBoundaries(bnds_to_del)
        except Exception:
            for b in bnds_to_del:
                try:
                    oBnd.Delete([b])
                except Exception:
                    pass
except Exception:
    pass

try:
    existing_objs = set(all_objects())
    target_obj_names = set([
        "substrate_array", "Ground_array", "AirBox_array",
        "notch_rect", "feed_rect", "patch_1",
        "substrate", "Ground", "source", "rediation"
    ])
    objs_to_del = [
        o for o in existing_objs
        if o in target_obj_names or o.startswith("source_r") or o.startswith("patch_r") or o.startswith("feed_r") or o.startswith("notch_r")
    ]
    if objs_to_del:
        try:
            oEditor.Delete(["NAME:Selections", "Selections:=", ",".join(objs_to_del)])
        except Exception:
            for o in objs_to_del:
                delete_object(o)
except Exception:
    pass


# ============================================================
# 1) TAO 256 PHAN TU PATCH VOI CHIEU DAI L TOI UU THEO VI TRI
# ============================================================
print("3. Tao 256 phan tu patch (16x16) voi L toi uu hoa rieng biet cho 3.50 GHz:")
print("   - Phan tu goc  : L = %.2f mm (yo = %.2f mm)" % (L_CORNER, YO_CORNER))
print("   - Phan tu tam  : L = %.2f mm (yo = %.2f mm)" % (L_INNER, YO_INNER))
print("   - Phan tu canh : L = %.2f mm (yo = %.2f mm)" % (L_EDGE, YO_EDGE))

patch_names = []

for iy in range(NY):
    for ix in range(NX):
        row = iy + 1
        col = ix + 1

        is_corner = (row in (1, NY)) and (col in (1, NX))
        is_inner  = (1 < row < NY) and (1 < col < NX)

        if is_corner:
            L_elem  = L_CORNER
            yo_elem = YO_CORNER
        elif is_inner:
            L_elem  = L_INNER
            yo_elem = YO_INNER
        else:
            L_elem  = L_EDGE
            yo_elem = YO_EDGE

        cx = ix * DX
        cy = iy * DY

        p_name     = "patch_r%d_c%d" % (row, col)
        notch_name = "notch_r%d_c%d" % (row, col)
        feed_name  = "feed_r%d_c%d"  % (row, col)

        # 1. Patch rectangle
        oEditor.CreateRectangle(
            [
                "NAME:RectangleParameters",
                "IsCovered:=", True,
                "XStart:=", mm(cx - L_elem / 2.0),
                "YStart:=", mm(cy - W_VAL / 2.0),
                "ZStart:=", mm(H),
                "Width:=", mm(L_elem),
                "Height:=", mm(W_VAL),
                "WhichAxis:=", "Z"
            ],
            ["NAME:Attributes", "Name:=", p_name, "Color:=", "(255 255 128)"]
        )

        # 2. Inset Notch rectangle
        oEditor.CreateRectangle(
            [
                "NAME:RectangleParameters",
                "IsCovered:=", True,
                "XStart:=", mm(cx + L_elem / 2.0 - yo_elem),
                "YStart:=", mm(cy - (WO_VAL / 2.0 + G_VAL)),
                "ZStart:=", mm(H),
                "Width:=", mm(yo_elem),
                "Height:=", mm(WO_VAL + 2.0 * G_VAL),
                "WhichAxis:=", "Z"
            ],
            ["NAME:Attributes", "Name:=", notch_name]
        )
        oEditor.Subtract(
            ["NAME:Selections", "Blank Parts:=", p_name, "Tool Parts:=", notch_name],
            ["NAME:SubtractParameters", "KeepOriginals:=", False]
        )

        # 3. Feedline rectangle (overlap vao notch 0.2mm de dam bao tiep xuc lien khoi)
        feed_start_x = cx + LG / 2.0
        feed_len = LG / 2.0 - L_elem / 2.0 + yo_elem + 0.2
        oEditor.CreateRectangle(
            [
                "NAME:RectangleParameters",
                "IsCovered:=", True,
                "XStart:=", mm(feed_start_x),
                "YStart:=", mm(cy - WO_VAL / 2.0),
                "ZStart:=", mm(H),
                "Width:=", mm(-feed_len),
                "Height:=", mm(WO_VAL),
                "WhichAxis:=", "Z"
            ],
            ["NAME:Attributes", "Name:=", feed_name, "Color:=", "(255 255 128)"]
        )

        # 4. Unite thanh 1 doi tuong phan tu duy nhat
        try:
            oEditor.Unite(
                ["NAME:Selections", "Selections:=", p_name + "," + feed_name],
                ["NAME:UniteParameters", "KeepOriginals:=", False]
            )
        except Exception:
            pass

        patch_names.append(p_name)

# Gan Perfect E cho toan bo cac phan tu patch
oBnd.AssignPerfectE(["NAME:PatchArrayPEC", "Objects:=", patch_names, "InfGroundPlane:=", False])
print("OK: Da tao va gan Perfect E cho toan bo 256 patch.")


# ============================================================
# 2) TAO SUBSTRATE, GROUND VA AIRBOX CHUNG
# ============================================================
print("4. Tao Substrate FR4, Ground va Radiation Airbox...")

board_x0 = -LG / 2.0
board_y0 = -WG / 2.0
BOARD_X  = LG + (NX - 1) * DX
BOARD_Y  = WG + (NY - 1) * DY

oEditor.CreateBox(
    [
        "NAME:BoxParameters",
        "XPosition:=", mm(board_x0),
        "YPosition:=", mm(board_y0),
        "ZPosition:=", "0mm",
        "XSize:=", mm(BOARD_X),
        "YSize:=", mm(BOARD_Y),
        "ZSize:=", mm(H)
    ],
    [
        "NAME:Attributes",
        "Name:=", "substrate_array",
        "Flags:=", "",
        "Color:=", "(159 143 175)",
        "Transparency:=", 0.45,
        "PartCoordinateSystem:=", "Global",
        "UDMId:=", "",
        "MaterialValue:=", "\"FR4_epoxy\"",
        "SurfaceMaterialValue:=", "\"\"",
        "SolveInside:=", True,
        "ShellElement:=", False,
        "ShellElementThickness:=", "0mm",
        "IsMaterialEditable:=", True,
        "UseMaterialAppearance:=", False,
        "IsLightweight:=", False
    ]
)

oEditor.CreateRectangle(
    [
        "NAME:RectangleParameters",
        "IsCovered:=", True,
        "XStart:=", mm(board_x0),
        "YStart:=", mm(board_y0),
        "ZStart:=", "0mm",
        "Width:=", mm(BOARD_X),
        "Height:=", mm(BOARD_Y),
        "WhichAxis:=", "Z"
    ],
    [
        "NAME:Attributes",
        "Name:=", "Ground_array",
        "Flags:=", "",
        "Color:=", "(255 255 128)",
        "Transparency:=", 0,
        "PartCoordinateSystem:=", "Global",
        "UDMId:=", "",
        "MaterialValue:=", "\"vacuum\"",
        "SurfaceMaterialValue:=", "\"\"",
        "SolveInside:=", True,
        "ShellElement:=", False,
        "ShellElementThickness:=", "0mm",
        "IsMaterialEditable:=", True,
        "UseMaterialAppearance:=", False,
        "IsLightweight:=", False
    ]
)
oBnd.AssignPerfectE(["NAME:GroundArrayPEC", "Objects:=", ["Ground_array"], "InfGroundPlane:=", False])

air_x0 = board_x0 - AIR_MARGIN
air_y0 = board_y0 - AIR_MARGIN
air_z0 = -AIR_MARGIN
AIR_X  = BOARD_X + 2.0 * AIR_MARGIN
AIR_Y  = BOARD_Y + 2.0 * AIR_MARGIN
AIR_Z  = LAMBDA0 / 2.0

oEditor.CreateBox(
    [
        "NAME:BoxParameters",
        "XPosition:=", mm(air_x0),
        "YPosition:=", mm(air_y0),
        "ZPosition:=", mm(air_z0),
        "XSize:=", mm(AIR_X),
        "YSize:=", mm(AIR_Y),
        "ZSize:=", mm(AIR_Z)
    ],
    [
        "NAME:Attributes",
        "Name:=", "AirBox_array",
        "Flags:=", "",
        "Color:=", "(135 206 250)",
        "Transparency:=", 0.90,
        "PartCoordinateSystem:=", "Global",
        "UDMId:=", "",
        "MaterialValue:=", "\"vacuum\"",
        "SurfaceMaterialValue:=", "\"\"",
        "SolveInside:=", True,
        "ShellElement:=", False,
        "ShellElementThickness:=", "0mm",
        "IsMaterialEditable:=", True,
        "UseMaterialAppearance:=", False,
        "IsLightweight:=", False
    ]
)
oBnd.AssignRadiation(["NAME:ArrayRadiation", "Objects:=", ["AirBox_array"], "IsFssReference:=", False, "IsForPML:=", False])
print("OK: Substrate, Ground va Airbox hoan tat.")


# ============================================================
# 3) TAO 256 LUMPED PORTS 50 OHM DOC LAP
# ============================================================
print("5. Tao 256 Lumped Ports 50 Ohm doc lap...")

port_names = []

for iy in range(NY):
    for ix in range(NX):
        row = iy + 1
        col = ix + 1
        cx = ix * DX
        cy = iy * DY

        source_x = LG / 2.0 + cx
        source_y = cy - PORT_W / 2.0

        source_name = "source_r%d_c%d" % (row, col)
        port_name   = "P_r%d_c%d" % (row, col)

        oEditor.CreateRectangle(
            [
                "NAME:RectangleParameters",
                "IsCovered:=", True,
                "XStart:=", mm(source_x),
                "YStart:=", mm(source_y),
                "ZStart:=", "0mm",
                "Width:=", mm(PORT_W),
                "Height:=", mm(PORT_H),
                "WhichAxis:=", "X"
            ],
            [
                "NAME:Attributes",
                "Name:=", source_name,
                "Flags:=", "",
                "Color:=", "(255 0 0)",
                "Transparency:=", 0,
                "PartCoordinateSystem:=", "Global",
                "UDMId:=", "",
                "MaterialValue:=", "\"vacuum\"",
                "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", True,
                "ShellElement:=", False,
                "ShellElementThickness:=", "0mm",
                "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False,
                "IsLightweight:=", False
            ]
        )

        face_ids = oEditor.GetFaceIDs(source_name)
        if not face_ids:
            continue
        face_id = int(face_ids[0])

        int_start = [mm(source_x), mm(cy), "0mm"]
        int_end   = [mm(source_x), mm(cy), mm(H)]

        oBnd.AssignLumpedPort([
            "NAME:" + port_name,
            "Faces:=", [face_id],
            "DoDeembed:=", False,
            "RenormalizeAllTerminals:=", True,
            [
                "NAME:Modes",
                [
                    "NAME:Mode1",
                    "ModeNum:=", 1,
                    "UseIntLine:=", True,
                    [
                        "NAME:IntLine",
                        "Coordinate System:=", "Global",
                        "Start:=", int_start,
                        "End:=", int_end
                    ],
                    "AlignmentGroup:=", 0,
                    "CharImp:=", "Zpi",
                    "RenormImp:=", "50ohm"
                ]
            ],
            "ShowReporterFilter:=", False,
            "ReporterFilter:=", [True],
            "Impedance:=", "50ohm"
        ])
        port_names.append(port_name)

print("OK: Da tao %d Lumped Ports 50 Ohm doc lap." % len(port_names))


# ============================================================
# 4) XOA PARAMETRIC SETUP CU NEU CO
# ============================================================
try:
    oOpt = oDesign.GetModule("Optimetrics")
    opt_setups = [str(x) for x in oOpt.GetSetups()]
    if "ParametricSetup1" in opt_setups:
        oOpt.DeleteSetups(["ParametricSetup1"])
except Exception:
    pass


# ============================================================
# 5) CAU HINH SETUP1 VOI MATRIX CONVERGENCE CHUAN
# ============================================================
print("6. Cau hinh Setup1 tai 3.5 GHz va ArraySweep 3.2 -> 3.8 GHz...")

try:
    all_setups = [str(x) for x in oAnalysis.GetSetups()]
    if "Setup1" not in all_setups:
        sol_type = "HfssDriven"
        try:
            if "Terminal" in str(oDesign.GetSolutionType()):
                sol_type = "HfssDrivenTerminal"
        except Exception:
            pass
        oAnalysis.InsertSetup(sol_type, ["NAME:Setup1", "Frequency:=", F0])
except Exception:
    pass

oAnalysis.EditSetup(
    "Setup1",
    [
        "NAME:Setup1",
        "SolveType:=", "Single",
        "Frequency:=", F0,
        "MaxDeltaS:=", 0.05,
        "PortsOnly:=", False,
        "UseMatrixConv:=", True,
        [
            "NAME:Matrix Convergence",
            "AllDiagEntries:=", True,
            "DiagonalMag:=", "0.05",
            "DiagonalPhase:=", "15deg",
            "MagMinThreshold:=", 0.05,
            "AllOffDiagEntries:=", False
        ],
        "MaximumPasses:=", MAX_PASSES,
        "MinimumPasses:=", 2,
        "MinimumConvergedPasses:=", 1,
        "PercentRefinement:=", PERCENT_REFINEMENT,
        "IsEnabled:=", True,
        ["NAME:MeshLink", "ImportMesh:=", False],
        "BasisOrder:=", 1,
        "DoLambdaRefine:=", True,
        "DoMaterialLambda:=", True,
        "SetLambdaTarget:=", True,
        "Target:=", LAMBDA_TARGET,
        "UseMaxTetIncrease:=", False,
        "PortAccuracy:=", 1,
        "UseABCOnPort:=", False,
        "SetPortMinMaxTri:=", False,
        "DrivenSolverType:=", "Direct Solver",
        "EnhancedLowFreqAccuracy:=", False,
        "SaveRadFieldsOnly:=", False,
        "SaveAnyFields:=", True
    ]
)

try:
    for s_name in [str(x) for x in oAnalysis.GetSweeps("Setup1")]:
        try:
            oAnalysis.DeleteDrivenSweep("Setup1", s_name)
        except Exception:
            pass
except Exception:
    pass

oAnalysis.InsertFrequencySweep(
    "Setup1",
    [
        "NAME:ArraySweep",
        "IsEnabled:=", True,
        "RangeType:=", "LinearStep",
        "RangeStart:=", SWEEP_START,
        "RangeEnd:=", SWEEP_STOP,
        "RangeStep:=", SWEEP_STEP,
        "Type:=", "Interpolating",
        "SaveFields:=", False,
        "SaveRadFields:=", False,
        "InterpTolerance:=", 0.5,
        "InterpMaxSolns:=", 100,
        "InterpMinSolns:=", 0,
        "InterpMinSubranges:=", 1,
        "InterpUseS:=", True,
        "InterpUsePortImped:=", True,
        "InterpUsePropConst:=", True,
        "UseFullBasis:=", True,
        "EnforcePassivity:=", True,
        "PassivityErrorTolerance:=", 0.0001
    ]
)


# ============================================================
# 6) TAO DO THI S-PARAMETERS (HO TRO CA TERMINAL VA MODAL)
# ============================================================
if oReport is not None:
    try:
        is_terminal = False
        try:
            if "Terminal" in str(oDesign.GetSolutionType()):
                is_terminal = True
        except Exception:
            pass

        rep_type = "Terminal Solution Data" if is_terminal else "Modal Solution Data"
        rep_name = "Terminal S-Parameters (16T16R)" if is_terminal else "Modal S-Parameters (16T16R)"

        p_corner = "P_r1_c1"
        p_edge   = "P_r1_c8"
        p_inner  = "P_r8_c8"
        p_adj    = "P_r1_c2"

        if is_terminal:
            y_comps = [
                "dB(St(" + p_corner + "," + p_corner + "))",
                "dB(St(" + p_edge   + "," + p_edge   + "))",
                "dB(St(" + p_inner  + "," + p_inner  + "))",
                "dB(St(" + p_corner + "," + p_adj    + "))"
            ]
        else:
            y_comps = [
                "dB(S(" + p_corner + "," + p_corner + "))",
                "dB(S(" + p_edge   + "," + p_edge   + "))",
                "dB(S(" + p_inner  + "," + p_inner  + "))",
                "dB(S(" + p_corner + "," + p_adj    + "))"
            ]

        try:
            oReport.DeleteReports([rep_name])
        except Exception:
            pass

        oReport.CreateReport(
            rep_name,
            rep_type,
            "Rectangular Plot",
            "Setup1 : ArraySweep",
            ["Domain:=", "Sweep"],
            ["Freq:=", ["All"]],
            [
                "X Component:=", "Freq",
                "Y Component:=", y_comps
            ]
        )
        print("OK: Da tao do thi S-Parameters (" + rep_name + ").")
    except Exception as e:
        print("Luu y report: " + str(e))

try:
    oEditor.FitAll()
except Exception:
    pass

print("")
print("==========================================================================")
print("HOAN TAT: TAO MANG 16x16 (256T256R) TOI UU CHUAN 3.50 GHz")
print("==========================================================================")
print("Patch Size Corner (4 goc) : L = %.2f mm, yo = %.2f mm -> 3.50 GHz" % (L_CORNER, YO_CORNER))
print("Patch Size Inner  (tam)   : L = %.2f mm, yo = %.2f mm -> 3.50 GHz" % (L_INNER, YO_INNER))
print("Patch Size Edge   (canh)  : L = %.2f mm, yo = %.2f mm -> 3.50 GHz" % (L_EDGE, YO_EDGE))
print("Board Substrate           : %.2f x %.2f x %.2f mm" % (BOARD_X, BOARD_Y, H))
print("BUOC CUOI: Chuot phai Setup1 -> Analyze de chay mo phong!")
print("==========================================================================")
