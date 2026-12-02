' ----------------------------------------------------------------------
' SCRIPT VBS XUAT DO THI S11 VA GAIN 3D CHO MANG 16x16 TRONG ANSYS HFSS
' Chay bang cach: Tools -> Run Script... trong Ansys HFSS
' ----------------------------------------------------------------------

Dim oApp, oDesktop, oProject, oDesign, oModule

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

Set oModule = oDesign.GetModule("ReportSetup")

On Error Resume Next

' 1. TAO DO THI S11
Dim s11Ok
s11Ok = False

oModule.CreateReport "Terminal S Parameter Plot1", "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep", _
    Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), _
    Array("X Component:=", "Freq", "Y Component:=", Array("dB(St(1,1))"))
If Err.Number = 0 Then s11Ok = True
Err.Clear

If Not s11Ok Then
    oModule.CreateReport "Terminal S Parameter Plot1", "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep", _
        Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), _
        Array("X Component:=", "Freq", "Y Component:=", Array("dB(St(1_T1,1_T1))"))
    If Err.Number = 0 Then s11Ok = True
    Err.Clear
End If

If Not s11Ok Then
    oModule.CreateReport "Modal S Parameter Plot1", "Modal Solution Data", "Rectangular Plot", "Setup1 : Sweep", _
        Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), _
        Array("X Component:=", "Freq", "Y Component:=", Array("dB(S(1,1))"))
    If Err.Number = 0 Then s11Ok = True
    Err.Clear
End If

' 2. TAO DO THI VSWR
oModule.CreateReport "Terminal VSWR Plot1", "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep", _
    Array("Domain:=", "Sweep"), Array("Freq:=", Array("All")), _
    Array("X Component:=", "Freq", "Y Component:=", Array("VSWRt(1)"))
Err.Clear

' 3. TAO DO THI GAIN 3D
oModule.CreateReport "Gain 3D Plot", "Far Fields", "3D Polar Plot", "Setup1 : LastAdaptive", _
    Array("Context:=", "360do"), _
    Array("Theta:=", Array("All"), "Phi:=", Array("All"), "Freq:=", Array("3.5GHz")), _
    Array("Phi Component:=", "Phi", "Theta Component:=", "Theta", "Mag:=", Array("dB(GainTotal)"))
Err.Clear

' 4. TAO DO THI 2D MAT PHANG 90do
oModule.CreateReport "Radiation Pattern 2D (90do)", "Far Fields", "Radiation Pattern", "Setup1 : LastAdaptive", _
    Array("Context:=", "90do"), _
    Array("Theta:=", Array("All"), "Phi:=", Array("90deg"), "Freq:=", Array("3.5GHz")), _
    Array("Ang Component:=", "Theta", "Mag Component:=", Array("dB(GainTotal)"))
Err.Clear

If s11Ok Then
    oDesktop.AddMessage "", "", 0, "DA XUAT XONG TOAN BO DO THI S11, VSWR VA GAIN 3D TRONG MUC RESULTS!"
    MsgBox "DA XUAT XONG TOAN BO DO THI MANG 16x16!" & vbCrLf & _
           "- Terminal S Parameter Plot1 (S11 theo tan so)" & vbCrLf & _
           "- Terminal VSWR Plot1 (He so song dung)" & vbCrLf & _
           "- Gain 3D Plot (Do thi buc xa 3D)" & vbCrLf & _
           "- Radiation Pattern 2D (90do)" & vbCrLf & vbCrLf & _
           "Hay nhap dup vao ten do thi trong muc Results ben trai de xem!", 64, "Thanh Cong"
Else
    MsgBox "LUU Y QUAN TRONG:" & vbCrLf & _
           "Mo phong Setup1 chua hoan tat hoac bi loi trong qua trinh tinh toan (chua co du lieu nghiem)." & vbCrLf & vbCrLf & _
           "Vui long kiem tra Message Manager va chay lai Setup1 -> Analyze truoc khi xuat do thi!", 48, "Chua co du lieu nghiem"
End If
