' ----------------------------------------------------------------------
' SCRIPT VBS TAO MANG ANTEN 16x16 MASSIVE MIMO (256T256R) CHUAN VI DAI INSET FEED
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

' 2. DUNG SUBSTRATE 640x640mm VA GROUND
oEditor.CreateBox Array("NAME:BoxParameters", "XPosition:=", "-320mm", "YPosition:=", "-320mm", "ZPosition:=", "0mm", "XSize:=", "640mm", "YSize:=", "640mm", "ZSize:=", "1.6mm"), _
    Array("NAME:Attributes", "Name:=", "Substrate", "Color:=", "(159 143 175)", "Transparency:=", 0.3, "MaterialValue:=", """FR4_epoxy""", "SolveInside:=", True)

oEditor.CreateRectangle Array("NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-320mm", "YStart:=", "-320mm", "ZStart:=", "0mm", "Width:=", "640mm", "Height:=", "640mm", "WhichAxis:=", "Z"), _
    Array("NAME:Attributes", "Name:=", "Ground", "Color:=", "(255 255 128)")

oBoundary.AssignPerfectE Array("NAME:Ground_PerfE", "Objects:=", Array("Ground"), "InfGroundPlane:=", False)

' THONG SO ANTEN TAI 3.5 GHz
Dim W_patch, w_notch, w0, h_sub
W_patch = 23.5
w_notch = 4.69
w0 = 3.09
h_sub = 1.6

' 3. DUNG 256 ANTEN PATCH KEM FEEDLINE VOI BU TRU TUONG HO VI TRI
Dim grid_coords, xi, yi, Xc, Yc, p_idx, p_name, n_name, f_name, port_sheet, port_bnd, x_port, feed_len
Dim L_patch, yo, is_edge_x, is_edge_y
Dim allMetalParts()
ReDim allMetalParts(511) ' 256 patches + 256 feedlines = 512 vat dan kim loai

grid_coords = Array(-300.0, -260.0, -220.0, -180.0, -140.0, -100.0, -60.0, -20.0, 20.0, 60.0, 100.0, 140.0, 180.0, 220.0, 260.0, 300.0)
p_idx = 1
Dim metalIdx
metalIdx = 0

For yi = 0 To 15
    Yc = grid_coords(yi)
    For xi = 0 To 15
        Xc = grid_coords(xi)
        
        is_edge_x = (xi = 0 Or xi = 15)
        is_edge_y = (yi = 0 Or yi = 15)
        If is_edge_x And is_edge_y Then
            L_patch = 17.98
            yo = 4.94
        ElseIf is_edge_x Or is_edge_y Then
            L_patch = 17.65
            yo = 4.85
        Else
            L_patch = 17.30
            yo = 4.78
        End If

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
' (Dam bao ca Ground va Feedline 100% da la vat dan kim loai khi khoi tao Lumped Port)
oBoundary.AssignPerfectE Array("NAME:Array_16x16_PerfE", "Objects:=", allMetalParts, "InfGroundPlane:=", False)

' 5. DUNG 256 TAM PORT SHEET (CHIEU CAO CHUAN 1.6mm) VA GAN 256 CONG LUMPED PORT
p_idx = 1
For yi = 0 To 15
    Yc = grid_coords(yi)
    For xi = 0 To 15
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
oEditor.CreateBox Array("NAME:BoxParameters", "XPosition:=", "-335mm", "YPosition:=", "-335mm", "ZPosition:=", "-3mm", "XSize:=", "670mm", "YSize:=", "670mm", "ZSize:=", "30mm"), _
    Array("NAME:Attributes", "Name:=", "Airbox", "Color:=", "(0 255 255)", "Transparency:=", 0.9, "MaterialValue:=", """air""", "SolveInside:=", True)

oBoundary.AssignRadiation Array("NAME:Rad1", "Objects:=", Array("Airbox"), "IsForPML:=", False)

' 7. CAI DAT SETUP1 VA SWEEP
oAnalysis.InsertSetup "HfssDriven", Array("NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "3.5GHz", "MaxDeltaS:=", 0.05, "PortsOnly:=", False, "UseMatrixConv:=", False, "MaximumPasses:=", 2, "MinimumPasses:=", 1, "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 10, "IsEnabled:=", True, Array("NAME:MeshLink", "ImportMesh:=", False), "BasisOrder:=", 1, "DoLambdaRefine:=", False, "Target:=", 0.25, "PortAccuracy:=", 2)

oAnalysis.InsertFrequencySweep "Setup1", Array("NAME:Sweep", "IsEnabled:=", True, "RangeType:=", "LinearStep", "RangeStart:=", "3.3GHz", "RangeEnd:=", "3.7GHz", "RangeStep:=", "0.04GHz", "Type:=", "Interpolating", "SaveFields:=", False, "SaveRadFields:=", False, "InterpTolerance:=", 0.04, "InterpMaxSolns:=", 21, "InterpMinSolns:=", 0, "InterpMinFreq:=", "3.3GHz")

' 8. TAO SAN DO THI S-PARAMETERS
Err.Clear
oReport.CreateReport "Terminal S-Parameters (256T256R)", "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep", Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), Array("X Component:=", "Freq", "Y Component:=", Array("dB(St(1,1))", "dB(St(120,120))", "dB(St(1,2))"))
If Err.Number <> 0 Then
    Err.Clear
    oReport.CreateReport "Terminal S-Parameters (256T256R)", "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep", Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), Array("X Component:=", "Freq", "Y Component:=", Array("dB(St(1_T1,1_T1))", "dB(St(120_T1,120_T1))", "dB(St(1_T1,2_T1))"))
End If

Err.Clear
oReport.CreateReport "Modal S-Parameters (256T256R)", "Modal Solution Data", "Rectangular Plot", "Setup1 : Sweep", Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), Array("X Component:=", "Freq", "Y Component:=", Array("dB(S(1,1))", "dB(S(120,120))", "dB(S(1,2))"))

oEditor.FitAll
oDesktop.AddMessage "", "", 0, "DA DUNG XONG MANG 16x16 (256T256R) VOI DAY DU PATCH VA FEEDLINE CHUAN! BAN CO THE ANALYZE NGAY!"
MsgBox "Da dung xong mang 16x16 Massive MIMO 256T256R voi day du Patch va Feedline!" & vbCrLf & "Ban hay click chuot phai vao Setup1 va chon Analyze!", vbInformation, "Thanh cong"
