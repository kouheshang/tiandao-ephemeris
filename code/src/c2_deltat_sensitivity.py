# -*- coding: utf-8 -*-
"""C-2 ΔT 敏感性（固定其余全部参数，仅改 ΔT）。

A 组：SMH2016 = 47334.300 s
B 组：Espenak & Meeus 2006 = 46778.702 s
C 组：论文主管线实际取值（a3_release/output/a3_results.csv, BC2006 行 dt_s = 47334.299625 s）

另做口径排查：论文主管线 0.970288 与本仓库 0.971757 的差是否来自太阳链路
（VSOP87D 几何 + 一阶光行差 vs DE441+SE 视位置），并非 ΔT。
"""

# [说明] 本文件为历史敏感性核对脚本，保留存档：
#   其 M_MAG / M_LOCAL_UT / M_LOCAL_ALT / M_LUO_ALT 四个基线常量取自当时试算输出，
#   与现行 V12 正文及附录 A 的任何数值无引用关系（现行数值一律由 code/src/a3_zhongkang_eclipse.py 生成）；
#   它引用的 a3_core / a3_eclipse 与 a3_release/ 目录属旧布局，本仓库不再分发，直接运行会 ImportError；
#   核验结论与数据见 docs/核验_DeltaT敏感性.md。

import math
import os
import sys

import numpy as np
import swisseph as swe

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PARENT = os.path.dirname(ROOT)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PARENT, "a3_release", "src"))

import a3_zhongkang_eclipse as a3          # noqa: E402
import a3_core                              # noqa: E402
import a3_eclipse                           # noqa: E402

A_DT = 47334.300
B_DT = 46778.702
C_DT = 47334.299625          # a3_release/output/a3_results.csv: BC2006 dt_s
M_MAG = 0.9702883238828596   # a3_release/output/a3_results.csv: gon_local_mag
M_LOCAL_UT = "-2005-10-14 12:24:00.9"
M_LOCAL_ALT = 15.081548144562609
M_LUO_ALT = -25.169242470894346

GON = (38.2132, 62.0370)
LUO = (34.69, 112.69)


def set_dt(value):
    a3.delta_t_seconds = lambda jd, v=value: v


def group(value):
    set_dt(value)
    tg, _ = a3.global_max(989018.0)
    gon = a3.local_max(tg, *GON)
    luo = a3.local_max(tg, *LUO)
    return dict(dt=value, tg=tg, gon=gon, luo=luo)


def j2000_apparent(jd, body):
    xx, _ = swe.calc(jd, body,
                     swe.FLG_JPLEPH | swe.FLG_EQUATORIAL
                     | swe.FLG_J2000 | swe.FLG_NONUT)
    return a3.unit(xx[0], xx[1]) * xx[2] * a3.AU_KM


def vsop_sun(vsop, jd_tt):
    g, _ = vsop.sun_geometric_j2000(jd_tt)
    xx, _ = swe.calc(jd_tt, swe.SUN,
                     swe.FLG_JPLEPH | swe.FLG_TRUEPOS | swe.FLG_XYZ
                     | swe.FLG_EQUATORIAL | swe.FLG_J2000 | swe.FLG_NONUT)
    v_earth = -np.array(xx[3:6], float) * a3.AU_KM
    return a3_core.aberrate(np.array(g, float), v_earth)


def main():
    a3.setup_ephemeris()
    original = a3.delta_t_seconds
    rows = [group(A_DT), group(B_DT), group(C_DT)]
    a3.delta_t_seconds = original

    base = rows[0]
    print("=" * 90)
    print("C-2 ΔT 敏感性（BC2006-10-14，固定其余参数）")
    print("=" * 90)
    print("%-4s %-12s %-24s %9s %9s %10s %9s" %
          ("组", "ΔT(s)", "Gonur 本地极大 UT", "食分", "高度(°)", "洛阳高度(°)", "ΔUT(s)"))
    for r in rows:
        g = r["gon"]
        ut = a3.tt_to_ut(g["jd_tt"])
        dut = (ut - a3.tt_to_ut(base["gon"]["jd_tt"])) * 86400.0
        print("%-4s %-12.3f %-24s %9.5f %9.3f %10.3f %+9.1f" %
              (("A" if r is base else ("B" if r is rows[1] else "C")),
               r["dt"], a3.fmt_jd(ut), g["mag"], g["alt"], r["luo"]["alt"], dut))

    # ---- 口径排查：太阳链路（统一到 J2000 赤道坐标） ----
    print("\n" + "-" * 90)
    print("口径排查：同一 Gonur 本地极大 TT，比较 SE 太阳与 VSOP87D 太阳（J2000 坐标系）")
    print("-" * 90)
    vsop = a3_core.VSOP87D(os.path.join(PARENT, "a3_release", "data", "VSOP87D.ear"))

    def compare_at(tt, tag):
        jd_ut = a3.tt_to_ut(tt)
        rvec, _ = a3_eclipse.observer_gcrs(*GON, jd_ut, tt)
        Sj = j2000_apparent(tt, swe.SUN)
        Mj = j2000_apparent(tt, swe.MOON)
        sv = vsop_sun(vsop, tt)
        mag_se = a3.magnitude_from_vectors(Sj - rvec, Mj - rvec)[0]
        mag_vs = a3.magnitude_from_vectors(sv - rvec, Mj - rvec)[0]
        c = float(Sj @ sv) / np.linalg.norm(Sj) / np.linalg.norm(sv)
        ang = math.degrees(math.acos(max(-1.0, min(1.0, c)))) * 3600.0
        print("%s TT %.6f (UT %s)：" % (tag, tt, a3.fmt_jd(jd_ut)))
        print("  SE 太阳 vs VSOP87D 太阳 方向差 = %.2f 角秒" % ang)
        print("  食分：SE 太阳 %.6f | VSOP87D 太阳 %.6f" % (mag_se, mag_vs))
        return mag_se, mag_vs, ang

    tt = base["gon"]["jd_tt"]
    seA, vsA, angA = compare_at(tt, "A 组本地极大")
    print("  A 组（SE 口径）食分 = %.6f；论文主管线本地极大食分 = %.6f" % (seA, M_MAG))

    jd_ut_m = a3.label_to_jd(M_LOCAL_UT)
    tt_m = jd_ut_m + 47334.299625 / 86400.0
    seM, vsM, angM = compare_at(tt_m, "论文主管线本地极大")
    st_m = a3.local_state(tt_m, *GON)
    print("  论文主管线：食分 %.6f，高度 %.3f°；本仓库同刻 SE 高度 %.3f°"
          % (M_MAG, M_LOCAL_ALT, st_m["alt"]))

    print("\n结论：A 组与 C 组 ΔT 相同（差 0.0004 s），均给 0.97176；B 组 ΔT 差 556 s，"
          "食分反升到 0.97671，均不能复现 0.9703。0.9703 不是 ΔT 口径。")


if __name__ == "__main__":
    main()
