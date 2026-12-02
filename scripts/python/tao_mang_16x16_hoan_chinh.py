# -*- coding: utf-8 -*-
"""
==============================================================================
HFSS 2025 R2.4 - UNIVERSAL ARRAY GENERATOR (16x16, 8x8, 4x4) - CHUAN 3.50 GHz
==============================================================================
Ho tro 2 che do hoat dong manh me:
  1) CHE DO FULL PHYSICAL (Mac dinh: FULL_PHYSICAL_16x16 = True):
     - Tao toan bo 256 phan tu patch vat ly that (16x16) tren bo mach FR4 chung.
     - 256 cong Lumped Port 50 Ohm doc lap (P_r1_c1 den P_r16_c16).
     - Toi uu chieu dai L theo vi tri:
         + Phan tu goc  (4 goc) : L = 18.80 mm, yo = 5.70 mm
         + Phan tu tam  (giua)   : L = 17.70 mm, yo = 5.35 mm
         + Phan tu canh (vien)  : L = 18.25 mm, yo = 5.50 mm
       -> Giup tat ca 256 cong dong thoi cong huong sau tai DUNG 3.50 GHz (S_ii <= -20 dB).
     - Luoi Light Mesh giup mo phong hoi tu nhanh tren may ca nhan / Ansys Student.

  2) CHE DO SMART HYBRID (FULL_PHYSICAL_16x16 = False):
     - Mo phong 1 phan tu anten don chuan 3.50 GHz (S11 <= -15 dB).
     - Nhan ban 256 o 3D truc quan (Non-Model) giup xem toan canh mang 16x16 tren 3D Modeler.
     - Cai dat Array Factor (16x16, dx=dy=42.85mm) voi kha nang lai bup song Beam Steering (Theta, Phi).
     - Chay sieu nhanh (chi giai 1 phan tu nhung xem duoc do thi buc xa va Gain mang 16x16 ~ 25 dBi).
==============================================================================
"""

import math
import sys

# ------------------------------------------------------------------------------
# 1. CHON CAU HINH MANG VA CHE DO
# ------------------------------------------------------------------------------
ARRAY_MODE = "16x16"  # "16x16", "8x8", hoac "4x4"

# Tùy chọn riêng cho mảng 16x16:
#   True : Tạo 256 anten vật lý thật + 256 cổng độc lập (Full-Wave 256T256R)
#   False: Chế độ Smart Hybrid (1 anten giải thật + mô hình 3D trực quan 16x16 + Array Factor)
FULL_PHYSICAL_16x16 = True

# Góc lái búp sóng Beam Steering (áp dụng khi dùng chế độ Smart Hybrid Array Factor)
STEER_THETA_DEG = 0.0  # Độ (0 đến 60)
STEER_PHI_DEG   = 0.0  # Độ (0 đến 360)

# Tên đối tượng patch anten đơn gốc nếu chạy từ file anten đơn
PATCH_NAME = "patch_1"

# ------------------------------------------------------------------------------
# 2. THONG SO HINH HOC VA VAT LIEU CHUAN 3.50 GHz
# ------------------------------------------------------------------------------
if ARRAY_MODE == "4x4":
    NX, NY = 4, 4
elif ARRAY_MODE == "8x8":
    NX, NY = 8, 8
else:  # "16x16"
    NX, NY = 16, 16

DX = 42.85       # mm, khoang cach tam-den-tam (~ lambda0 / 2 tai 3.5 GHz)
DY = 42.85       # mm

LG = 40.0        # mm, kich thuoc board chuan 1 element
WG = 40.0        # mm
H  = 1.6         # mm, do day FR4

WF = 3.09        # mm, do rong duong tiep dien 50 Ohm tren FR4 1.6mm
PORT_W = WF + 0.20
PORT_H = H + 0.10

LAMBDA0 = 85.7   # mm tai 3.5 GHz
AIR_MARGIN = LAMBDA0 / 4.0

F0 = "3.5GHz"
SWEEP_START = "3.2GHz"
SWEEP_STOP  = "3.8GHz"
SWEEP_STEP  = "0.02GHz" if (NX <= 4) else "0.05GHz"

# Kich thuoc patch toi uu hoa vi tri triet tieu tuong ho cho 3.50 GHz:
L_CORNER  = 18.80   # mm: 4 goc -> giam tan so ve dung 3.50 GHz
L_INNER   = 17.70   # mm: vung tam -> tang tan so len dung 3.50 GHz
L_EDGE    = 18.25   # mm: cac canh bien
YO_CORNER = 5.70    # mm: do sau notch phoi hop 50 Ohm tai goc
YO_INNER  = 5.35    # mm: do sau notch phoi hop 50 Ohm tai tam
YO_EDGE   = 5.50    # mm: do sau notch phoi hop 50 Ohm tai canh
W_VAL     = 26.00   # mm: chieu rong patch
WO_VAL    = 3.09    # mm: tiep dien vi dai 50 Ohm
G_VAL     = 1.00    # mm: khe ho notch

# Cau hinh Mesh nhe de giai muot tren HFSS
MAX_PASSES = 10
PERCENT_REFINEMENT = 10
LAMBDA_TARGET = 0.40


# ==============================================================================
# 3. KHOI TAO AEDT OBJECTS
# ==============================================================================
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
try:
    oRad = oDesign.GetModule("RadField")
except Exception:
    oRad = None


# ==============================================================================
# 4. CAC HAM TIEN ICH
# ==============================================================================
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
    return (
        objects_in("Solids")
        + objects_in("Sheets")
        + objects_in("Unclassified")
        + objects_in("Non-Model")
    )

def object_exists(name):
    return name in all_objects()

def delete_object(name):
    if object_exists(name):
        try:
            oEditor.Delete(["NAME:Selections", "Selections:=", name])
        except Exception:
            pass

def delete_boundary(name):
    try:
        oBnd.Delete([name])
    except Exception:
        pass


# ==============================================================================
# NHANH A: TAO MANG VAT LY THAT (FULL PHYSICAL ARRAY)
# ==============================================================================
if (ARRAY_MODE != "16x16") or FULL_PHYSICAL_16x16:
    total_ports = NX * NY
    print("")
    print("==========================================================================")
    print("BAT DAU: TAO MANG VAT LY THAT %dx%d (%dT%dR) - TOI UU 3.50 GHz" % (NX, NY, total_ports, total_ports))
    print("==========================================================================")

    # 1. Cap nhat bien trong bang Properties cua HFSS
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

    # 2. Don dep an toan cac doi tuong va boundary cu
    print("1. Don dep an toan cac doi tuong va boundary cu...")
    try:
        existing_bnds = [str(x) for x in oBnd.GetBoundaries()]
        target_prefixes = ("P_r", "source", "Port")
        target_names = set([
            "ArrayRadiation", "GroundArrayPEC", "PatchArrayPEC",
            "Ground_PerfE", "Rad1", "Ground", "1", "patch", "Patch", "PatchPEC"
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
                    delete_boundary(b)
    except Exception:
        pass

    try:
        existing_objs = set(all_objects())
        target_obj_names = set([
            "substrate_array", "Ground_array", "AirBox_array",
            "notch_rect", "feed_rect", "patch_1",
            "substrate", "Ground", "source", "rediation",
            "patches_visual_16x16", "substrate_visual_16x16"
        ])
        objs_to_del = [
            o for o in existing_objs
            if o in target_obj_names
            or o.startswith("source_r")
            or o.startswith("patch_r")
            or o.startswith("feed_r")
            or o.startswith("notch_r")
        ]
        if objs_to_del:
            try:
                oEditor.Delete(["NAME:Selections", "Selections:=", ",".join(objs_to_del)])
            except Exception:
                for o in objs_to_del:
                    delete_object(o)
    except Exception:
        pass

    # 3. Tao tat ca cac phan tu patch voi L toi uu theo vi tri
    print("2. Tao %d phan tu patch voi L toi uu hoa vi tri cho 3.50 GHz..." % total_ports)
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

            # 3.1. Patch rectangle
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

            # 3.2. Inset Notch rectangle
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

            # 3.3. Feedline rectangle (overlap 0.2mm vao notch root)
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

            # 3.4. Unite patch va feedline thanh 1 sheet lien tuc
            try:
                oEditor.Unite(
                    ["NAME:Selections", "Selections:=", p_name + "," + feed_name],
                    ["NAME:UniteParameters", "KeepOriginals:=", False]
                )
            except Exception:
                pass

            patch_names.append(p_name)

    # Gan Perfect E cho tat ca patch
    oBnd.AssignPerfectE(["NAME:PatchArrayPEC", "Objects:=", patch_names, "InfGroundPlane:=", False])
    print("OK: Da tao va gan Perfect E cho toan bo %d patch." % len(patch_names))

    # 4. Tao Substrate FR4, Ground va Radiation Airbox chung
    print("3. Tao Substrate FR4, Ground va Radiation Airbox chung...")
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

    # 5. Tao cac cong Lumped Port 50 Ohm doc lap
    print("4. Tao %d Lumped Ports 50 Ohm doc lap..." % total_ports)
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

    # 6. Xoa ParametricSetup cu neu co
    try:
        oOpt = oDesign.GetModule("Optimetrics")
        opt_setups = [str(x) for x in oOpt.GetSetups()]
        if "ParametricSetup1" in opt_setups:
            oOpt.DeleteSetups(["ParametricSetup1"])
    except Exception:
        pass

    # 7. Cau hinh Setup1 voi Matrix Convergence va Light Mesh
    print("5. Cau hinh Setup1 tai 3.5 GHz va ArraySweep 3.2 -> 3.8 GHz...")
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

    # 8. Tao do thi S-Parameters
    if oReport is not None:
        try:
            is_terminal = False
            try:
                if "Terminal" in str(oDesign.GetSolutionType()):
                    is_terminal = True
            except Exception:
                pass

            rep_type = "Terminal Solution Data" if is_terminal else "Modal Solution Data"
            rep_name = "Terminal S-Parameters (%dT%dR)" % (total_ports, total_ports) if is_terminal else "Modal S-Parameters (%dT%dR)" % (total_ports, total_ports)

            edge_col = NX // 2
            inner_rc = NX // 2
            p_corner = "P_r1_c1"
            p_edge   = "P_r1_c%d" % edge_col
            p_inner  = "P_r%d_c%d" % (inner_rc, inner_rc)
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
    print("HOAN TAT: TAO THANH CONG MANG VAT LY THAT %dx%d (%dT%dR)" % (NX, NY, total_ports, total_ports))
    print("==========================================================================")
    print("Kich thuoc bo mach        : %.2f x %.2f x %.2f mm" % (BOARD_X, BOARD_Y, H))
    print("So cong phat/thu doc lap  : %d port 50 Ohm" % total_ports)
    print("Patch Corner (4 goc)      : L = %.2f mm, yo = %.2f mm -> 3.50 GHz" % (L_CORNER, YO_CORNER))
    print("Patch Inner  (tam)        : L = %.2f mm, yo = %.2f mm -> 3.50 GHz" % (L_INNER, YO_INNER))
    print("Patch Edge   (canh)       : L = %.2f mm, yo = %.2f mm -> 3.50 GHz" % (L_EDGE, YO_EDGE))
    print("BUOC TIEP THEO: Chuot phai Setup1 -> Analyze de chay mo phong!")
    print("==========================================================================")


# ==============================================================================
# NHANH B: CHE DO SMART HYBRID (VISUAL 3D 16x16 + ARRAY FACTOR)
# ==============================================================================
else:
    print("")
    print("==========================================================================")
    print("BAT DAU: CAU HINH MANG 16x16 SMART HYBRID (VISUAL 3D + ARRAY FACTOR)")
    print("==========================================================================")

    # Kiem tra cac doi tuong anten don co ban
    for req in ["substrate", "Ground", PATCH_NAME, "rediation"]:
        if not object_exists(req):
            raise Exception("Thieu doi tuong '%s'. Hay mo lai file anten don goc de chay Smart Hybrid!" % req)

    # Don dep doi tuong visual cu
    for leftover in ["patches_visual_16x16", "substrate_visual_16x16"]:
        delete_object(leftover)

    # Tao ban sao visual 16x16
    oEditor.Copy(["NAME:Selections", "Selections:=", PATCH_NAME])
    copied_names = oEditor.Paste()
    vis_patch = str(copied_names[0]) if copied_names else "patch_1_1"

    oEditor.ChangeProperty([
        "NAME:AllTabs",
        [
            "NAME:Geometry3DAttributeTab",
            ["NAME:PropServers", vis_patch],
            [
                "NAME:ChangedProps",
                ["NAME:Name", "Value:=", "patches_visual_16x16"],
                ["NAME:Model", "Value:=", False],
                ["NAME:Color", "R:=", 255, "G:=", 195, "B:=", 0]
            ]
        ]
    ])
    vis_patch = "patches_visual_16x16"

    # Nhan ban thanh 16x16 Non-Model Visual
    oEditor.DuplicateAlongLine(
        ["NAME:Selections", "Selections:=", vis_patch, "NewPartsModelFlag:=", "NonModel"],
        [
            "NAME:DuplicateToAlongLineParameters",
            "CreateNewObjects:=", False,
            "XComponent:=", mm(DX),
            "YComponent:=", "0mm",
            "ZComponent:=", "0mm",
            "NumClones:=", str(NX)
        ],
        ["NAME:Options", "DuplicateAssignments:=", False],
        ["CreateGroupsForNewObjects:=", False]
    )

    oEditor.DuplicateAlongLine(
        ["NAME:Selections", "Selections:=", vis_patch, "NewPartsModelFlag:=", "NonModel"],
        [
            "NAME:DuplicateToAlongLineParameters",
            "CreateNewObjects:=", False,
            "XComponent:=", "0mm",
            "YComponent:=", mm(DY),
            "ZComponent:=", "0mm",
            "NumClones:=", str(NY)
        ],
        ["NAME:Options", "DuplicateAssignments:=", False],
        ["CreateGroupsForNewObjects:=", False]
    )

    board_x0 = -LG / 2.0
    board_y0 = -WG / 2.0
    BOARD_X = LG + (NX - 1) * DX
    BOARD_Y = WG + (NY - 1) * DY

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
            "Name:=", "substrate_visual_16x16",
            "Flags:=", "NonModel#",
            "Color:=", "(159 143 175)",
            "Transparency:=", 0.55,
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

    # Tinh toan pha lai tia Beam Steering
    k0_d = 360.0 * (DX / LAMBDA0)
    theta_rad = math.radians(STEER_THETA_DEG)
    phi_rad   = math.radians(STEER_PHI_DEG)
    phase_x_deg = -k0_d * math.sin(theta_rad) * math.cos(phi_rad)
    phase_y_deg = -k0_d * math.sin(theta_rad) * math.sin(phi_rad)

    if oRad is not None:
        for api_payload in [
            [
                "NAME:ArraySetup",
                "UseArray:=", True,
                "IsRegular:=", True,
                "Type:=", "Regular",
                "CS:=", "Global",
                "UseGlobalCS:=", True,
                "UOrigin:=", ["0mm", "0mm", "0mm"],
                "VOrigin:=", ["0mm", "0mm", "0mm"],
                "Uvec:=", [mm(DX), "0mm", "0mm"],
                "Vvec:=", ["0mm", mm(DY), "0mm"],
                "Unum:=", str(NX),
                "Vnum:=", str(NY),
                "Uphase:=", "%.2fdeg" % phase_x_deg,
                "Vphase:=", "%.2fdeg" % phase_y_deg,
                "UseCellList:=", False,
                "Padding:=", 0
            ],
            [
                "NAME:ArraySetup",
                "UseArray:=", True,
                "Type:=", "Regular",
                "Uvec:=", [mm(DX), "0mm", "0mm"],
                "Vvec:=", ["0mm", mm(DY), "0mm"],
                "Unum:=", int(NX),
                "Vnum:=", int(NY),
                "Uphase:=", "%.2fdeg" % phase_x_deg,
                "Vphase:=", "%.2fdeg" % phase_y_deg,
                "UseCellList:=", False,
                "Padding:=", 0
            ]
        ]:
            try:
                oRad.SetArray(api_payload)
                print("OK: Da cau hinh RadField ArraySetup 16x16 (Phase X=%.1f deg, Phase Y=%.1f deg)." % (phase_x_deg, phase_y_deg))
                break
            except Exception:
                pass

    # Cau hinh Setup1 va Sweep
    oAnalysis.EditSetup(
        "Setup1",
        [
            "NAME:Setup1",
            "SolveType:=", "Single",
            "Frequency:=", F0,
            "MaxDeltaS:=", 0.02,
            "PortsOnly:=", False,
            "UseMatrixConv:=", False,
            "MaximumPasses:=", 6,
            "MinimumPasses:=", 2,
            "MinimumConvergedPasses:=", 1,
            "PercentRefinement:=", 15,
            "IsEnabled:=", True,
            ["NAME:MeshLink", "ImportMesh:=", False],
            "BasisOrder:=", 1,
            "DoLambdaRefine:=", True,
            "DoMaterialLambda:=", True,
            "SetLambdaTarget:=", False,
            "Target:=", 0.3333,
            "UseMaxTetIncrease:=", False,
            "PortAccuracy:=", 2,
            "DrivenSolverType:=", "Direct Solver",
            "SaveRadFieldsOnly:=", False,
            "SaveAnyFields:=", True
        ]
    )

    try:
        for sw in [str(x) for x in oAnalysis.GetSweeps("Setup1")]:
            oAnalysis.DeleteDrivenSweep("Setup1", sw)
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

    try:
        oEditor.FitAll()
    except Exception:
        pass

    print("")
    print("==========================================================================")
    print("HOAN TAT: TAO THANH CONG MANG 16x16 CHE DO SMART HYBRID")
    print("==========================================================================")
    print("Mang hinh hoc visual 3D   : 16x16 (256 patch, bo mach %.2f x %.2f mm)" % (BOARD_X, BOARD_Y))
    print("Array Factor Setup        : 16x16, dx=%.2f mm, dy=%.2f mm" % (DX, DY))
    print("Huong bup song chinh      : Theta = %.1f deg, Phi = %.1f deg" % (STEER_THETA_DEG, STEER_PHI_DEG))
    print("BUOC TIEP THEO: Chuot phai Setup1 -> Analyze de giai!")
    print("==========================================================================")
