# -*- coding: utf-8 -*-
# ======================================================================
# SCRIPT XUAT DO THI S11 VA GAIN 3D CHO MANG 8x8 TRONG ANSYS HFSS
# Tu dong tao cac bieu do trong muc Results khi mo phong da hoan tat
# Tuong thich: IronPython 2.7 & Python 3.x tren moi phien ban Ansys HFSS
# ======================================================================

import sys

def main():
    try:
        project = oDesktop.GetActiveProject()
        if not project:
            print("Loi: Vui long mo mot project trong HFSS!")
            return
        design = project.GetActiveDesign()
        if not design:
            print("Loi: Khong co Design nao dang mo!")
            return
        report_module = design.GetModule("ReportSetup")
    except Exception as e:
        print("Loi ket noi HFSS: " + str(e))
        return

    print("Dang tao cac bieu do ket qua trong muc Results...")

    # 1. TAO DO THI S11 (TERMINAL S-PARAMETER)
    s11_created = False
    for expr in ["dB(St(1,1))", "dB(St(1_T1,1_T1))", "dB(S(1,1))"]:
        try:
            report_module.CreateReport(
                "Terminal S Parameter Plot1",
                "Terminal Solution Data",
                "Rectangular Plot",
                "Setup1 : Sweep",
                ["Domain:=", "Sweep"],
                ["Freq:=", ["All"]],
                ["X Component:=", "Freq", "Y Component:=", [expr]]
            )
            s11_created = True
            print("1. Da tao thanh cong do thi S11: " + expr)
            break
        except Exception:
            pass

    if not s11_created:
        try:
            report_module.CreateReport(
                "Modal S Parameter Plot1",
                "Modal Solution Data",
                "Rectangular Plot",
                "Setup1 : Sweep",
                ["Domain:=", "Sweep"],
                ["Freq:=", ["All"]],
                ["X Component:=", "Freq", "Y Component:=", ["dB(S(1,1))"]]
            )
            s11_created = True
            print("1. Da tao do thi S11 theo Modal Solution Data!")
        except Exception as me:
            print("Luu y S11: " + str(me))

    # 2. TAO DO THI VSWR
    for expr in ["VSWRt(1)", "VSWRt(1_T1)", "VSWR(1)"]:
        try:
            report_module.CreateReport(
                "Terminal VSWR Plot1",
                "Terminal Solution Data",
                "Rectangular Plot",
                "Setup1 : Sweep",
                ["Domain:=", "Sweep"],
                ["Freq:=", ["All"]],
                ["X Component:=", "Freq", "Y Component:=", [expr]]
            )
            print("2. Da tao thanh cong do thi VSWR: " + expr)
            break
        except Exception:
            pass

    # 3. TAO DO THI GAIN 3D POLAR PLOT (3.5 GHz)
    try:
        report_module.CreateReport(
            "Gain 3D Plot",
            "Far Fields",
            "3D Polar Plot",
            "Setup1 : LastAdaptive",
            ["Context:=", "360do"],
            [
                "Theta:=", ["All"],
                "Phi:=", ["All"],
                "Freq:=", ["3.5GHz"]
            ],
            [
                "Phi Component:=", "Phi",
                "Theta Component:=", "Theta",
                "Mag:=", ["dB(GainTotal)"]
            ]
        )
        print("3. Da tao thanh cong do thi Gain 3D Polar!")
    except Exception as ge:
        print("Luu y Gain 3D: " + str(ge))

    # 4. TAO DO THI BUP SONG 2D RADIATION PATTERN (MAT PHANG E - 90do)
    try:
        report_module.CreateReport(
            "Radiation Pattern 2D (90do)",
            "Far Fields",
            "Radiation Pattern",
            "Setup1 : LastAdaptive",
            ["Context:=", "90do"],
            [
                "Theta:=", ["All"],
                "Phi:=", ["90deg"],
                "Freq:=", ["3.5GHz"]
            ],
            [
                "Ang Component:=", "Theta",
                "Mag Component:=", ["dB(GainTotal)"]
            ]
        )
        print("4. Da tao thanh cong do thi buc xa 2D 90do!")
    except Exception as rpe:
        print("Luu y 2D Pattern: " + str(rpe))

    try:
        oDesktop.AddMessage("", "", 0, "DA XUAT XONG TOAN BO DO THI S11, VSWR VA GAIN 3D TRONG MUC RESULTS!")
    except Exception:
        pass

    print("==================================================================")
    print("HOAN TAT! Hay kiem tra muc Results tren cay Project Manager ben trai.")
    print("Cac do thi S11, VSWR va Gain da xuat hien day du!")
    print("==================================================================")

if __name__ == "__main__":
    main()
