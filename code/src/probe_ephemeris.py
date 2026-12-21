# -*- coding: utf-8 -*-
"""
探针：确认 DE441（de441.eph）被 Swiss Ephemeris 真正加载（而非静默退回 Moshier）。

星历目录可用环境变量 EPHE_PATH 指定，未设置时回退到 D:/ephe：
    Windows:  $env:EPHE_PATH = "D:/ephe"
    Linux:    export EPHE_PATH=/path/to/ephe

运行：
    python probe_ephemeris.py

通过标准：
    1) retflag 含 FLG_JPLEPH（=1）；
    2) get_current_file_data(0) 显示 EPHE_PATH/de441.eph；
    3) JD_TT 989018.528193 的月球几何位置与 DE441 参考值一致。
"""

import os
import swisseph as swe

EPHE_PATH = os.environ.get("EPHE_PATH", "D:/ephe")
JPL_FILE = os.environ.get("A3_JPL_FILE", "de441.eph")
JD_TT = 989018.528193

# DE441 参考值：JD_TT 989018.528193 地心月球几何位置（J2000 平赤道）
REF_RA = 237.8285996003831
REF_DEC = -19.73228014434457
REF_DIST_AU = 0.0024089881886950157


def main():
    fpath = os.path.join(EPHE_PATH, JPL_FILE)
    print("ephe path :", EPHE_PATH)
    print("file      :", fpath, os.path.getsize(fpath), "bytes")

    swe.set_ephe_path(EPHE_PATH)
    swe.set_jpl_file(JPL_FILE)

    flags = (swe.FLG_JPLEPH | swe.FLG_TRUEPOS | swe.FLG_EQUATORIAL
             | swe.FLG_J2000 | swe.FLG_NONUT)
    xx, ret = swe.calc(JD_TT, swe.MOON, flags)

    print("retflag   :", ret, " FLG_JPLEPH =", swe.FLG_JPLEPH,
          " -> JPLEPH used:", bool(int(ret) & int(swe.FLG_JPLEPH)))
    print("file used :", swe.get_current_file_data(0))
    print("Moon geometric J2000 @ JD_TT %.6f" % JD_TT)
    print("  RA  = %.10f deg" % xx[0])
    print("  Dec = %.10f deg" % xx[1])
    print("  dist= %.12f AU" % xx[2])

    dra = abs(xx[0] - REF_RA)
    dde = abs(xx[1] - REF_DEC)
    ddist = abs(xx[2] - REF_DIST_AU)
    print("vs DE441 ref: dRA=%.3e deg, dDec=%.3e deg, dDist=%.3e AU"
          % (dra, dde, ddist))

    if not (int(ret) & int(swe.FLG_JPLEPH)):
        raise SystemExit("FAIL: Swiss Ephemeris 未使用 JPL 星历（已静默退回内置解析星历）")
    if dra > 1e-3 or dde > 1e-3 or ddist > 1e-6:
        raise SystemExit("FAIL: 月球位置与 DE441 参考不符（可能是 Moshier 或其它星历）")
    print("SELF-CHECK: PASS  (DE441 loaded, no Moshier fallback)")


if __name__ == "__main__":
    main()
