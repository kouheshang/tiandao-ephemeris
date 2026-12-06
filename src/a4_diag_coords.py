# -*- coding: utf-8 -*-
"""a4_diag_coords.py -- 黄经/赤经口径诊断（BC2006-10-14 同一 TT 时刻）。

输出五项：
    lon_tropical_ofdate  太阳视黄经（当日平春分点，apparent）
    lon_j2000            太阳视黄经（J2000 黄道）
    ra_ofdate            太阳视赤经（当日真赤道，含章动）
    ra_j2000             太阳视赤经（J2000 平赤道，不施章动）
    DeltaT_used          SMH2016 在该时刻的 ΔT（秒）

用途：解释论文表 1 的 184.2° 与附录表 A1 的 237.703° 为何相差约 53.5°。
运行：python src/a4_diag_coords.py
"""
import math
import os

import swisseph as swe

EPHE_PATH = os.environ.get("EPHE_PATH", "D:/ephe")
JPL_FILE = os.environ.get("A3_JPL_FILE", "de441.eph")
SEED_TT = 989018.528193          # BC2006-10-14 全球食甚（TT）

OBLIQ_J2000 = math.radians(23.439291111111)   # IAU 2006 J2000 平黄赤交角
ARCSEC = 3600.0


# ---- 与 a3 一致的时间函数（避免跨文件依赖） ----
def jd_to_julian(jd):
    jd += 0.5
    z = int(math.floor(jd)); f = jd - z
    c = z + 1524
    d = int((c - 122.1) / 365.25)
    e = int(365.25 * d)
    g = int((c - e) / 30.6001)
    day = c - e - int(30.6001 * g) + f
    month = g - 1 if g < 14 else g - 13
    year = d - 4716 if month > 2 else d - 4715
    return year, month, day


def year_of_jd(jd):
    y, m, d = jd_to_julian(jd)
    return y + (m - 1) / 12.0 + (d - 1) / 365.25


def delta_t_smh2016(jd_tt):
    y = year_of_jd(jd_tt)
    u = (y - 1825.0) / 100.0
    return -320.0 + 32.5 * u * u


def delta_t_em2006(jd_tt):
    y = year_of_jd(jd_tt)
    u = (y - 1820.0) / 100.0
    return -20.0 + 32.0 * u * u


def setup():
    swe.set_ephe_path(EPHE_PATH)
    swe.set_jpl_file(JPL_FILE)
    xx, ret = swe.calc(SEED_TT, swe.MOON,
                       swe.FLG_JPLEPH | swe.FLG_TRUEPOS | swe.FLG_EQUATORIAL
                       | swe.FLG_J2000 | swe.FLG_NONUT)
    if not (int(ret) & int(swe.FLG_JPLEPH)):
        raise RuntimeError("DE441 未加载（retflag=%d）" % int(ret))
    return xx


def ecl_from_equatorial(ra_deg, dec_deg, eps_rad):
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    x = math.cos(dec) * math.cos(ra)
    y = math.cos(dec) * math.sin(ra) * math.cos(eps_rad) + math.sin(dec) * math.sin(eps_rad)
    z = -math.cos(dec) * math.sin(ra) * math.sin(eps_rad) + math.sin(dec) * math.cos(eps_rad)
    lon = math.degrees(math.atan2(y, x)) % 360.0
    lat = math.degrees(math.asin(max(-1.0, min(1.0, z))))
    return lon, lat


def main():
    setup()

    # 1) 太阳视黄经（当日平春分点，apparent）
    xx, _ = swe.calc(SEED_TT, swe.SUN, swe.FLG_JPLEPH)
    lon_tropical = xx[0] % 360.0

    # 2) 太阳视赤经（当日真赤道，含章动）
    xx, _ = swe.calc(SEED_TT, swe.SUN, swe.FLG_JPLEPH | swe.FLG_EQUATORIAL)
    ra_ofdate, dec_ofdate = xx[0] % 360.0, xx[1]

    # 3) 太阳视赤经（J2000 平赤道，不施章动）
    xx, _ = swe.calc(SEED_TT, swe.SUN,
                     swe.FLG_JPLEPH | swe.FLG_EQUATORIAL | swe.FLG_J2000 | swe.FLG_NONUT)
    ra_j2000, dec_j2000 = xx[0] % 360.0, xx[1]

    # 4) J2000 黄经（由 J2000 赤经/赤纬换算）
    lon_j2000, lat_j2000 = ecl_from_equatorial(ra_j2000, dec_j2000, OBLIQ_J2000)

    dt_smh = delta_t_smh2016(SEED_TT)
    dt_em = delta_t_em2006(SEED_TT)
    precession_ra = (ra_ofdate - ra_j2000 + 180.0) % 360.0 - 180.0

    print("=" * 78)
    print("坐标口径诊断：BC2006-10-14 全球食甚（TT JD = %.6f）" % SEED_TT)
    print("=" * 78)
    print("  lon_tropical_ofdate = %.6f°   (当日平春分点，apparent)" % lon_tropical)
    print("  lon_j2000           = %.6f°   (J2000 黄道)" % lon_j2000)
    print("  ra_ofdate           = %.6f°   (当日真赤道，含章动)" % ra_ofdate)
    print("  ra_j2000            = %.6f°   (J2000 平赤道)" % ra_j2000)
    print("  DeltaT_used(SMH2016)= %.3f s；对照 EM2006 = %.3f s" % (dt_smh, dt_em))
    print()
    print("  ra_ofdate − ra_j2000 = %+.4f° = %+.1f′（岁差量，BC2006 约 53.5°）"
          % (precession_ra, precession_ra * 60.0))
    print("  lon_tropical_ofdate − lon_j2000 = %+.4f°" % ((lon_tropical - lon_j2000 + 180.0) % 360.0 - 180.0))
    print()
    print("  与论文两处数值对照：")
    print("    184.2°  vs ra_ofdate=%.4f（差 %+.4f°） | lon_tropical=%.4f（差 %+.4f°）"
          % (ra_ofdate, (184.2 - ra_ofdate + 180.0) % 360.0 - 180.0,
             lon_tropical, (184.2 - lon_tropical + 180.0) % 360.0 - 180.0))
    print("    237.703° vs ra_j2000=%.4f（差 %+.4f°） | lon_j2000=%.4f（差 %+.4f°）"
          % (ra_j2000, (237.703 - ra_j2000 + 180.0) % 360.0 - 180.0,
             lon_j2000, (237.703 - lon_j2000 + 180.0) % 360.0 - 180.0))
    print("=" * 78)


if __name__ == "__main__":
    main()
