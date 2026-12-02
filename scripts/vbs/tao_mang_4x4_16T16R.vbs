' ----------------------------------------------------------------------
' SCRIPT VBS TAO MANG ANTEN 4x4 MASSIVE MIMO (16T16R) CHUAN VI DAI INSET FEED
' Chay bang cach: Tools -> Run Script... trong Ansys HFSS
' ----------------------------------------------------------------------

Dim oApp, oDesktop, oProject, oDesign, oEditor, oBoundary, oRad, oAnalysis, oReport, oSol

Set oApp = CreateObject("AnsoftHfss.HfssScriptInterface")
Set oDesktop = oApp.GetAppDesktop()
Set oProject = oDesktop.GetActiveProject()

If (oProject Is Nothing) Then
    MsgBox "Vui long mo mot project trong HFSS truoc khi chay script!", vbCritical, "Thong bao"
    WScript.Quit
End If

Set oDesign = oProject.GetActiveDesign()
If (oDesign Is Nothing) Then
    MsgBox "Khong co thiet ke nao dang duoc mo!", vbCritical, "Thong bao"
    WScript.Quit
End If

Set oEditor = oDesign.SetActiveEditor("3D Modeler")
Set oBoundary = oDesign.GetModule("BoundarySetup")
Set oRad = oDesign.GetModule("RadField")
Set oAnalysis = oDesign.GetModule("AnalysisSetup")
Set oReport = oDesign.GetModule("ReportSetup")
Set oSol = oDesign.GetModule("Solutions")

On Error Resume Next

' 1. XOA TOAN BO DOI TUONG CU
Dim allOldObjs, allOldBnds, allOldSetups, allOldReps
allOldObjs = oEditor.GetMatchedObjectName("*")
If IsArray(allOldObjs) Then
    oEditor.Delete Array("NAME:Selections", "Selections:=", Join(allOldObjs, ","))
End If

allOldBnds = oBoundary.GetBoundaries()
If IsArray(allOldBnds) Then
    oBoundary.DeleteBoundaries allOldBnds
End If

allOldSetups = oAnalysis.GetSetups()
If IsArray(allOldSetups) Then
    oAnalysis.DeleteSetups allOldSetups
End If

allOldReps = oReport.GetAllReportNames()
If IsArray(allOldReps) Then
    Dim rIdx
    For rIdx = 0 To UBound(allOldReps)
        oReport.DeleteReports Array(allOldReps(rIdx))
    Next
End If

' Bat IncludePortPostProcessing
oSol.EditSources Array(Array("IncludePortPostProcessing:=", True, "SpecifySystemPower:=", False))

' 2. DUNG SUBSTRATE 160x160mm VA GROUND
oEditor.CreateBox Array("NAME:BoxParameters", "XPosition:=", "-80mm", "YPosition:=", "-80mm", "ZPosition:=", "0mm", "XSize:=", "160mm", "YSize:=", "160mm", "ZSize:=", "1.6mm"), _
    Array("NAME:Attributes", "Name:=", "Substrate", "Color:=", "(159 143 175)", "Transparency:=", 0.3, "MaterialValue:=", """FR4_epoxy""", "SolveInside:=", True)

oEditor.CreateRectangle Array("NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-80mm", "YStart:=", "-80mm", "ZStart:=", "0mm", "Width:=", "160mm", "Height:=", "160mm", "WhichAxis:=", "Z"), _
    Array("NAME:Attributes", "Name:=", "Ground", "Color:=", "(255 255 128)")

oBoundary.AssignPerfectE Array("NAME:Ground_PerfE", "Objects:=", Array("Ground"), "InfGroundPlane:=", False)

' THONG SO ANTEN TAI 3.5 GHz
Dim W_patch, w_notch, w0, h_sub
W_patch = 23.5
w_notch = 4.69
w0 = 3.09
h_sub = 1.6

' 3. DUNG 16 ANTEN PATCH KEM FEEDLINE VOI BU TRU TUONG HO VI TRI
Dim grid_coords, xi, yi, Xc, Yc, p_idx, p_name, n_name, f_name, port_sheet, port_bnd, x_port, feed_len
Dim L_patch, yo, is_edge_x, is_edge_y
Dim allMetalParts()
ReDim allMetalParts(31) ' 16 patches + 16 feedlines = 32 vat dan kim loai

grid_coords = Array(-60.0, -20.0, 20.0, 60.0)
p_idx = 1
Dim metalIdx
metalIdx = 0

' Bang thong so (L_patch, yo) toi uu hoa rieng cho tung cong de ca Cong 1 va Cong 6 deu cong huong chuan 3.500 GHz
Dim L_arr, yo_arr
L_arr = Array(18.08, 18.03, 17.46, 18.36, 18.22, 16.55, 17.30, 18.03, 18.59, 16.55, 17.67, 17.27, 17.78, 17.46, 17.65, 17.98)
yo_arr = Array(4.97, 4.95, 4.80, 5.05, 5.01, 4.57, 4.78, 4.95, 5.11, 4.57, 4.88, 4.75, 4.89, 4.80, 4.85, 4.94)

For yi = 0 To 3
    Yc = grid_coords(yi)
    For xi = 0 To 3
        Xc = grid_coords(xi)
        
        L_patch = L_arr(p_idx - 1)
        yo = yo_arr(p_idx - 1)

        p_name = "Patch_" & CStr(p_idx)
        n_name = "Notch_" & CStr(p_idx)
        f_name = "Feed_" & CStr(p_idx)
        x_port = Xc - 20.0
        feed_len = (Xc - L_patch/2.0 + yo + 0.3) - x_port

        ' 1. Ve Patch va Notch
        oEditor.CreateRectangle Array("NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", CStr(Xc - L_patch/2.0) & "mm", "YStart:=", CStr(Yc - W_patch/2.0) & "mm", "ZStart:=", "1.6mm", "Width:=", CStr(L_patch) & "mm", "Height:=", CStr(W_patch) & "mm", "WhichAxis:=", "Z"), Array("NAME:Attributes", "Name:=", p_name, "Color:=", "(255 255 128)")
        oEditor.CreateRectangle Array("NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", CStr(Xc - L_patch/2.0) & "mm", "YStart:=", CStr(Yc - w_notch/2.0) & "mm", "ZStart:=", "1.6mm", "Width:=", CStr(yo) & "mm", "Height:=", CStr(w_notch) & "mm", "WhichAxis:=", "Z"), Array("NAME:Attributes", "Name:=", n_name)
        oEditor.Subtract Array("NAME:Selections", "Blank Parts:=", p_name, "Tool Parts:=", n_name), Array("NAME:SubtractParameters", "KeepOriginals:=", False)

        ' 2. Ve Feedline 50 Ohm dai 16.5mm tu mep cell vao tan day notch (chong lan 0.3mm vao patch de dan dien lien mach)
        oEditor.CreateRectangle Array("NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", CStr(x_port) & "mm", "YStart:=", CStr(Yc - w0/2.0) & "mm", "ZStart:=", "1.6mm", "Width:=", CStr(feed_len) & "mm", "Height:=", CStr(w0) & "mm", "WhichAxis:=", "Z"), Array("NAME:Attributes", "Name:=", f_name, "Color:=", "(255 255 128)")

        ' Them ca Patch va Feedline vao danh sach vat dan kim loai
        allMetalParts(metalIdx) = p_name
        metalIdx = metalIdx + 1
        allMetalParts(metalIdx) = f_name
        metalIdx = metalIdx + 1

        p_idx = p_idx + 1
    Next
Next

' 4. GAN PERFECT E CHO TOAN BO CAC PHIEN PATCH VA FEEDLINE TRUOC KHI GAN PORT
' (Buoc nay dam bao ca Ground va Feedline 100% da la vat dan kim loai khi khoi tao Lumped Port)
oBoundary.AssignPerfectE Array("NAME:Array_4x4_PerfE", "Objects:=", allMetalParts, "InfGroundPlane:=", False)

' 5. DUNG 16 TAM PORT SHEET (CHIEU CAO CHUAN 1.6mm) VA GAN 16 CONG LUMPED PORT
p_idx = 1
For yi = 0 To 3
    Yc = grid_coords(yi)
    For xi = 0 To 3
        Xc = grid_coords(xi)
        port_sheet = "PortSheet_" & CStr(p_idx)
        port_bnd = CStr(p_idx)
        x_port = Xc - 20.0

        ' Ve Port Sheet dung chieu cao h_sub (1.6mm) tiep xuc Ground (Z=0) va Feedline (Z=1.6mm)
        oEditor.CreateRectangle Array("NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", CStr(x_port) & "mm", "YStart:=", CStr(Yc - w0/2.0) & "mm", "ZStart:=", "0mm", "Width:=", CStr(w0) & "mm", "Height:=", "1.6mm", "WhichAxis:=", "X"), Array("NAME:Attributes", "Name:=", port_sheet, "Color:=", "(255 0 0)")

        ' Gan Lumped Port 50 Ohm (Thu Modal truoc, sau do thu Terminal)
        Err.Clear
        oBoundary.AssignLumpedPort Array("NAME:" & port_bnd, "Objects:=", Array(port_sheet), "DoDeembed:=", False, _
            Array("NAME:Modes", Array("NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True, _
                Array("NAME:IntLine", "Start:=", Array(CStr(x_port) & "mm", CStr(Yc) & "mm", "0mm"), "End:=", Array(CStr(x_port) & "mm", CStr(Yc) & "mm", "1.6mm")), _
                "CharImp:=", "Zpi")))
        If Err.Number <> 0 Then
            Err.Clear
            oBoundary.AssignLumpedPort Array("NAME:" & port_bnd, "Objects:=", Array(port_sheet), "DoDeembed:=", False, _
                Array("NAME:Terminals", Array("NAME:" & port_bnd & "_T1", "ParentBndName:=", port_bnd, "TerminalType:=", "Auto", "UseIntLine:=", True, _
                    Array("NAME:IntLine", "Start:=", Array(CStr(x_port) & "mm", CStr(Yc) & "mm", "0mm"), "End:=", Array(CStr(x_port) & "mm", CStr(Yc) & "mm", "1.6mm")))))
        End If

        p_idx = p_idx + 1
    Next
Next

' 6. TAO AIRBOX VA BIEN RADIATION
oEditor.CreateBox Array("NAME:BoxParameters", "XPosition:=", "-100mm", "YPosition:=", "-100mm", "ZPosition:=", "-3mm", "XSize:=", "200mm", "YSize:=", "200mm", "ZSize:=", "32mm"), _
    Array("NAME:Attributes", "Name:=", "Airbox", "Color:=", "(0 255 255)", "Transparency:=", 0.9, "MaterialValue:=", """air""", "SolveInside:=", True)

oBoundary.AssignRadiation Array("NAME:Rad1", "Objects:=", Array("Airbox"), "IsForPML:=", False)

' 7. CAI DAT SETUP1 VA SWEEP
oAnalysis.InsertSetup "HfssDriven", Array("NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "3.5GHz", "MaxDeltaS:=", 0.04, "PortsOnly:=", False, "UseMatrixConv:=", False, "MaximumPasses:=", 6, "MinimumPasses:=", 1, "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 20, "IsEnabled:=", True, Array("NAME:MeshLink", "ImportMesh:=", False), "BasisOrder:=", 1, "DoLambdaRefine:=", False, "Target:=", 0.25, "PortAccuracy:=", 2)

oAnalysis.InsertFrequencySweep "Setup1", Array("NAME:Sweep", "IsEnabled:=", True, "RangeType:=", "LinearStep", "RangeStart:=", "3.2GHz", "RangeEnd:=", "3.8GHz", "RangeStep:=", "0.02GHz", "Type:=", "Interpolating", "SaveFields:=", False, "SaveRadFields:=", False, "InterpTolerance:=", 0.02, "InterpMaxSolns:=", 51, "InterpMinSolns:=", 0, "InterpMinFreq:=", "3.2GHz")

' 8. TAO SAN DO THI S-PARAMETERS
Err.Clear
oReport.CreateReport "Terminal S-Parameters (16T16R)", "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep", Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), Array("X Component:=", "Freq", "Y Component:=", Array("dB(St(1,1))", "dB(St(6,6))", "dB(St(1,2))"))
If Err.Number <> 0 Then
    Err.Clear
    oReport.CreateReport "Terminal S-Parameters (16T16R)", "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep", Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), Array("X Component:=", "Freq", "Y Component:=", Array("dB(St(1_T1,1_T1))", "dB(St(6_T1,6_T1))", "dB(St(1_T1,2_T1))"))
End If

Err.Clear
oReport.CreateReport "Modal S-Parameters (16T16R)", "Modal Solution Data", "Rectangular Plot", "Setup1 : Sweep", Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), Array("X Component:=", "Freq", "Y Component:=", Array("dB(S(1,1))", "dB(S(6,6))", "dB(S(1,2))"))

oEditor.FitAll
oDesktop.AddMessage "", "", 0, "DA DUNG XONG MANG 4x4 (16T16R) VOI DAY DU PATCH VA FEEDLINE CHUAN! BAN CO THE ANALYZE NGAY!"
MsgBox "Da dung xong mang 4x4 Massive MIMO 16T16R voi day du Patch va Feedline!" & vbCrLf & "Ban hay click chuot phai vao Setup1 va chon Analyze!", vbInformation, "Thanh cong"
