# -*- coding: utf-8 -*-
# ============================================================
# HFSS 2025 R2.4 - SINGLE ELEMENT -> FULL-WAVE 8x8 ARRAY (LIGHT MESH)
# ============================================================
#
# DUNG TREN PROJECT ANTEN DON GOC CUA BAN.
#
# Project goc du kien co:
#   substrate   : FR4 box 40 x 40 x 1.6 mm
#   Ground      : ground sheet
#   patch_1     : patch + inset feed da Unite
#   source      : lumped-port sheet cua anten don
#   rediation   : air box cua anten don
#   Setup1      : setup 3.5 GHz
#
# Script se:
#   1) Nhan patch_1 thanh mang 8x8, dx = dy = 42.85 mm.
#   2) Tao 1 substrate FR4 chung.
#   3) Tao 1 ground chung.
#   4) Tao 1 air box chung + Radiation.
#   5) Tao 64 Lumped Port 50 ohm.
#   6) Sua Setup1 cho mang 64-port (Matrix Convergence nhe hon).
#   7) Tao sweep 3.2 -> 3.8 GHz.
#   8) Giu cac Far-Field Sphere san co cua project goc.
#
# Sau khi script chay xong:
#   chi can Right-click Setup1 -> Analyze.
#
# LUU Y:
#   Day la FULL-WAVE 8x8 voi 64 port doc lap.
#   Khong phai corporate-feed 1 port vat ly.
#   BAN LIGHT MESH: chi giam MESH, GIU NGUYEN cau truc anten.
#   Lambda Target 0.40 va 10% refinement KHONG dam bao giai duoc
#   gioi han 64000 tets / do hoi tu trong HFSS Student.
#   Truoc khi chay hay SAVE AS project anten don ra ban sao.
#   Kiem tra FR4_epoxy trong project co tan(delta)=0.025 hay khong.
# ============================================================


# -------------------------
# THONG SO MANG
# -------------------------
PATCH_NAME = "patch_1"

NX = 8
NY = 8

DX = 42.85       # mm, center-to-center
DY = 42.85       # mm, center-to-center

LG = 40.0        # mm, kich thuoc board anten don theo X
WG = 40.0        # mm, kich thuoc board anten don theo Y
H  = 1.6         # mm, FR4 thickness

WF = 3.09        # mm, feed width
PORT_W = WF + 0.20
PORT_H = H + 0.10

LAMBDA0 = 85.7   # mm tai 3.5 GHz
AIR_MARGIN = LAMBDA0 / 4.0

F0 = "3.5GHz"

# LIGHT MESH: tang lambda target so voi mac dinh 0.3333;
# co the lam initial mesh thua hon; thay doi nay can kiem chung do chinh xac.
# 10% refinement chi giam so phan tu bo sung MOI PASS, khong giam initial mesh.
# Neu van vuot 64000 tets, KHONG nhoi them coarsening de lay so lieu bao cao.
MAX_PASSES = 10
PERCENT_REFINEMENT = 10
LAMBDA_TARGET = 0.40

# Sweep quanh 3.5 GHz, khong sweep rong 2.5-4.5 de giam tai may.
SWEEP_START = "3.2GHz"
SWEEP_STOP  = "3.8GHz"
SWEEP_STEP  = "0.05GHz"


# ============================================================
# KHOI TAO AEDT OBJECTS
# ============================================================
oProject = oDesktop.GetActiveProject()
if oProject is None:
    raise Exception("Khong co project dang mo.")

oDesign = oProject.GetActiveDesign()
if oDesign is None:
    raise Exception("Khong co HFSS design dang active.")

oEditor = oDesign.SetActiveEditor("3D Modeler")
oBnd = oDesign.GetModule("BoundarySetup")
oAnalysis = oDesign.GetModule("AnalysisSetup")
oSolutions = oDesign.GetModule("Solutions")


# ============================================================
# HAM HO TRO
# ============================================================
def mm(v):
    return "%.6fmm" % float(v)


def objects_in(group_name):
    try:
        return [str(x) for x in oEditor.GetObjectsInGroup(group_name)]
    except:
        return []


def all_objects():
    return objects_in("Solids") + objects_in("Sheets")


def object_exists(name):
    return name in all_objects()


def delete_object(name):
    if object_exists(name):
        oEditor.Delete([
            "NAME:Selections",
            "Selections:=", name
        ])


def delete_boundary(name):
    try:
        oBnd.Delete([name])
        return
    except:
        pass

    try:
        oBnd.DeleteBoundaries([name])
        return
    except:
        pass


# ============================================================
# 0) BAO VE: CHI CHAY TREN PROJECT ANTEN DON GOC
# ============================================================
required_objects = [
    "substrate",
    "Ground",
    PATCH_NAME,
    "source",
    "rediation"
]

missing = [x for x in required_objects if not object_exists(x)]

if len(missing) > 0:
    raise Exception(
        "Script nay phai chay tren PROJECT ANTEN DON GOC. "
        "Khong tim thay: " + ", ".join(missing)
    )

# Neu da co object cua script mang truoc do thi dung lai de tranh nhan chong.
if object_exists("substrate_array") or object_exists("Ground_array") or object_exists("AirBox_array"):
    raise Exception(
        "Phat hien geometry mang da ton tai. "
        "Hay mo lai ban anten don goc roi chay script."
    )

print("OK: Da xac nhan project anten don goc.")


# ============================================================
# 1) NHAN PATCH THANH 8x8
#
# CreateNewObjects=False giu tat ca geometry clone trong patch_1.
# Do do chi can 2 lenh DuplicateAlongLine.
# ============================================================

# 1 x 8 theo X
oEditor.DuplicateAlongLine(
    [
        "NAME:Selections",
        "Selections:=", PATCH_NAME,
        "NewPartsModelFlag:=", "Model"
    ],
    [
        "NAME:DuplicateToAlongLineParameters",
        "CreateNewObjects:=", False,
        "XComponent:=", mm(DX),
        "YComponent:=", "0mm",
        "ZComponent:=", "0mm",
        "NumClones:=", str(NX)
    ],
    [
        "NAME:Options",
        "DuplicateAssignments:=", True
    ],
    [
        "CreateGroupsForNewObjects:=", False
    ]
)

# 8 x 8 theo Y
oEditor.DuplicateAlongLine(
    [
        "NAME:Selections",
        "Selections:=", PATCH_NAME,
        "NewPartsModelFlag:=", "Model"
    ],
    [
        "NAME:DuplicateToAlongLineParameters",
        "CreateNewObjects:=", False,
        "XComponent:=", "0mm",
        "YComponent:=", mm(DY),
        "ZComponent:=", "0mm",
        "NumClones:=", str(NY)
    ],
    [
        "NAME:Options",
        "DuplicateAssignments:=", True
    ],
    [
        "CreateGroupsForNewObjects:=", False
    ]
)

print("OK: Da tao %d patch (8x8)." % (NX * NY))


# ============================================================
# 2) XOA SOURCE / GROUND / SUBSTRATE / AIR BOX CUA ANTEN DON
# ============================================================

# Boundary cua anten don.
delete_boundary("1")
delete_boundary("Ground")
delete_boundary("Rad1")

# Khong xoa boundary "patch":
# patch_1 van giu Perfect E va DuplicateAssignments=True
# de boundary ap dung len geometry da clone.

delete_object("source")
delete_object("Ground")
delete_object("substrate")
delete_object("rediation")

print("OK: Da xoa board/source don cu.")


# ============================================================
# 3) TAO SUBSTRATE FR4 CHUNG
# ============================================================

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

print("OK: Substrate chung = %.2f x %.2f x %.2f mm" % (BOARD_X, BOARD_Y, H))


# ============================================================
# 4) TAO GROUND CHUNG + PERFECT E
# ============================================================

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

oBnd.AssignPerfectE([
    "NAME:GroundArrayPEC",
    "Objects:=", ["Ground_array"],
    "InfGroundPlane:=", False
])

print("OK: Ground chung + Perfect E.")


# ============================================================
# 5) TAO AIR BOX CHUNG + RADIATION
# ============================================================

air_x0 = board_x0 - AIR_MARGIN
air_y0 = board_y0 - AIR_MARGIN
air_z0 = -AIR_MARGIN

AIR_X = BOARD_X + 2.0 * AIR_MARGIN
AIR_Y = BOARD_Y + 2.0 * AIR_MARGIN

# Giong logic air box cua anten don:
# bottom = -lambda/4
# top ~ +lambda/4
AIR_Z = LAMBDA0 / 2.0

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

oBnd.AssignRadiation([
    "NAME:ArrayRadiation",
    "Objects:=", ["AirBox_array"],
    "IsFssReference:=", False,
    "IsForPML:=", False
])

print("OK: Air box chung + Radiation.")


# ============================================================
# 6) TAO 64 SOURCE SHEET + 64 LUMPED PORT 50 OHM
#
# Anten don cua ban co source:
#   XStart = Lg/2
#   YStart = -ws/2
#   ZStart = 0
#   Width  = ws
#   Height = h+0.1
#   Axis   = X
#
# Moi element duoc dich ix*DX, iy*DY.
# ============================================================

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
            raise Exception("Khong lay duoc face ID cua " + source_name)

        face_id = int(face_ids[0])

        # Integration line: Ground z=0 -> Feed z=h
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

print("OK: Da tao %d Lumped Ports." % len(port_names))


# ============================================================
# 7) XOA PARAMETRIC SWEEP CU DE KHONG VO TINH CHAY NHIEU BIEN THE
# ============================================================

try:
    oOpt = oDesign.GetModule("Optimetrics")
    oOpt.DeleteSetups(["ParametricSetup1"])
    print("OK: Da xoa ParametricSetup1 cu.")
except:
    pass


# ============================================================
# 8) SUA SETUP1 CHO MANG 64-PORT
#
# Dung Matrix Convergence tren DUONG CHEO (reflection cua tung port),
# thay vi bat toan bo 4096 Sij phai hoi tu cung luc.
# ============================================================

oAnalysis.EditSetup(
    "Setup1",
    [
        "NAME:Setup1",

        "SolveType:=", "Single",
        "Frequency:=", F0,

        # Van de MaxDeltaS khong con la stopping criterion chinh
        # khi UseMatrixConv = True.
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

        [
            "NAME:MeshLink",
            "ImportMesh:=", False
        ],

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
        "SaveAnyFields:=", True,

        "IESolverType:=", "Auto",
        "LambdaTargetForIESolver:=", 0.15,
        "UseDefaultLambdaTgtForIESolver:=", True,
        "IE Solver Accuracy:=", "Balanced",
        "InfiniteSphereSetup:=", ""
    ]
)

print("OK: Da sua Setup1 cho 8x8 64-port.")
print("LIGHT MESH: Lambda target = %.2f; Percent refinement = %d%%" % (
    LAMBDA_TARGET, PERCENT_REFINEMENT))


# ============================================================
# 9) XOA SWEEP CU VA TAO SWEEP MOI 3.2 -> 3.8 GHz
# ============================================================

try:
    sweep_names = [str(x) for x in oAnalysis.GetSweeps("Setup1")]

    for sweep_name in sweep_names:
        try:
            oAnalysis.DeleteDrivenSweep("Setup1", sweep_name)
        except:
            pass
except:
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

        "UseDerivativeConvergence:=", False,
        "InterpDerivTolerance:=", 0.2,

        "UseFullBasis:=", True,

        "EnforcePassivity:=", True,
        "PassivityErrorTolerance:=", 0.0001,

        "SMatrixOnlySolveMode:=", "Auto"
    ]
)

print("OK: ArraySweep = 3.2 -> 3.8 GHz.")


# ============================================================
# 10) DAT 64 SOURCE CUNG BIEN DO / CUNG PHA CHO FAR-FIELD BROADSIDE
#
# Day la cai dat POST-PROCESSING fields.
# Neu AEDT khong chap nhan EditSources truoc khi co solution,
# script se bo qua; simulation van chay binh thuong.
# ============================================================

try:
    src = [
        [
            "FieldType:=", "NoIncidentWave",
            "UseIncidentVoltage:=", True,
            "IncludePortPostProcessing:=", False,
            "SpecifySystemPower:=", False
        ]
    ]

    for p in port_names:
        src.append([
            "Name:=", p + ":1",
            "Magnitude:=", "1V",
            "Phase:=", "0deg"
        ])

    oSolutions.EditSources(src)

    print("OK: Da dat 64 source cung pha 0 deg.")
except:
    print(
        "NOTE: EditSources chua duoc ap dung. "
        "Khong anh huong viec Analyze; co the dat sau khi solve."
    )


# ============================================================
# 11) FIT VIEW
# ============================================================

try:
    oEditor.FitAll()
except:
    pass


# ============================================================
# HOAN TAT
# ============================================================

print("")
print("======================================================")
print("HOAN TAT: SINGLE ELEMENT -> FULL-WAVE 8x8 ARRAY - LIGHT MESH")
print("======================================================")
print("Array             : 8 x 8")
print("Spacing X/Y       : %.2f / %.2f mm" % (DX, DY))
print("Board             : %.2f x %.2f x %.2f mm" % (BOARD_X, BOARD_Y, H))
print("Ports             : 64 x Lumped Port, 50 ohm")
print("Adaptive freq     : 3.5 GHz")
print("Sweep             : 3.2 -> 3.8 GHz, step 0.05 GHz")
print("Setup             : Setup1")
print("Lambda Target     : %.2f" % LAMBDA_TARGET)
print("Refinement / pass : %d%%" % PERCENT_REFINEMENT)
print("WARNING: Student 64000 tets limit; need check convergence.")
print("")
print("BUOC CUOI:")
print("Right-click Setup1 -> Analyze")
print("")
print("KHONG CHAY LAI SCRIPT NAY TREN PROJECT DA TAO MANG.")
print("======================================================")
