# -*- coding: utf-8 -*-
"""
《天道裁决》附录 A.3 —— 仲康日食网格穷举与候选矩阵（独立复算，pyswisseph 版）

两种模式：
  1) 候选矩阵（默认先跑）：用论文 seeds 的五个 TT 时刻，逐行复算并比对；
  2) 网格穷举：在指定年份区间内，逐月扫“季秋月朔 + 日食 + 太阳近房宿”。

定义（与论文一致）：
  * 全球食甚：月影轴到地心距离 d(t)=|M x S|/|S-M| 的极小（TT 时刻）；
  * 食分：带外 0；全/环食 r_moon/r_sun；偏食 (r_sun+r_moon-d)/(2 r_sun)；
  * 方位角：自北起算、向东为正；太阳高度：WGS84 几何高度，不含折射；
  * Delta-T：SMH2016。

运行（仓库根目录）：python src/a3_zhongkang_eclipse.py
星历目录用环境变量 EPHE_PATH 指定（默认 D:/ephe）。
"""

import csv
import math
import os
import re

import numpy as np
import erfa
import swisseph as swe

# ============================== 可调参数 ==============================
EPHE_PATH = os.environ.get("EPHE_PATH", "D:/ephe")   # 星历目录；可用环境变量覆盖
JPL_FILE  = os.environ.get("A3_JPL_FILE", "de441.eph")

AU_KM = 149597870.700
R_SUN_KM = 696000.0              # 论文口径
R_MOON_KM = 1737.4
R_EARTH_KM = 6378.1366
FLAT_EARTH = 1.0 / 298.257223563

PI_SCO_RA = 239.71297035         # 房宿一 pi Sco (HIP 78265), J2000 ICRS
PI_SCO_DEC = -26.11410529

SITES = {"哥诺尔德佩": (38.2132, 62.0370),
         "洛阳": (34.69, 112.69)}

# 论文 seeds（全球食甚 TT），矩阵模式直接复算
CANDIDATE_SEEDS = [
    ("BC2043", -2042, 975493.143677),
    ("BC2019", -2018, 984323.168054),
    ("BC1970", -1969, 1002189.261699),
    ("BC1961", -1960, 1005467.202012),
    ("BC2006", -2005, 989018.528193),
]

# 论文主管线（DE441）公布值，用于自动比对
EXPECTED_M = {
    "BC2043": dict(g_ut="-2042-10-03 02:02:33.2", ra=226.36757661129542, da=-13.345393738704587,
                   gon_ut="-2042-10-03 00:30:33.4", gon_mag=0.6668684812001099,
                   gon_alt=-13.696916578380932, gon_az=75.0775937050749,
                   luo_alt=27.6222888361159, gg_mag=0.0, gg_alt=4.156035116552528,
                   lg_alt=43.64169913258833),
    "BC2019": dict(g_ut="-2018-12-06 02:47:45.0", ra=296.05925286340783, da=56.34628251340783,
                   gon_ut="-2018-12-06 01:02:40.3", gon_mag=0.612615907019399,
                   gon_alt=-20.87339715543724, gon_az=99.79606568544126,
                   luo_alt=18.11643284626555, gg_mag=0.0, gg_alt=-1.2396239748847788,
                   lg_alt=30.454779697411134),
    "BC1970": dict(g_ut="-1969-11-05 05:22:49.7", ra=261.17826467156, da=21.46529432155998,
                   gon_ut="-1969-11-05 04:03:11.8", gon_mag=0.3220630269471825,
                   gon_alt=19.094266206020244, gon_az=121.31298275111007,
                   luo_alt=42.07578488314421, gg_mag=0.0, gg_alt=31.100323934367125,
                   lg_alt=42.4335401217987),
    "BC1961": dict(g_ut="-1960-10-26 04:00:33.8", ra=250.80962593581432, da=11.096655585814318,
                   gon_ut="-1960-10-26 02:19:03.3", gon_mag=0.35230690831510053,
                   gon_alt=2.289299199428506, gon_az=100.7383839879363,
                   luo_alt=44.38881925804488, gg_mag=0.0, gg_alt=21.04595113520509,
                   lg_alt=47.97940848454999),
    "BC2006": dict(g_ut="-2005-10-14 11:31:41.6", ra=237.71173023296214, da=-2.0012401170378666,
                   gon_ut="-2005-10-14 12:24:00.9", gon_mag=0.9702883238828596,
                   gon_alt=15.081548144562609, gon_az=255.23845458552725,
                   luo_alt=-25.169242470894346, gg_mag=0.21530591258944745,
                   gg_alt=24.780539550292122, lg_alt=-14.711697763650562),
}

# ============================== 网格穷举参数 ==============================
# 主表（窗口内）：限定在夏代早期信史年代窗口（BC 2100 – BC 1900）。
# 仲康为夏朝早期君主，该窗口是先验年代约束（非由日食反推），可排除无关远古噪声。
# 天文年纪年（无公元 0 年）：-2100 约 BC 2101，-1900 约 BC 1901。
GRID_YEAR_FROM = -2100
GRID_YEAR_TO = -1900

# 对照表（全时段）：无约束对照，用于说明窗口先验之外是否存在同类解。
GRID_FULL_FROM = -2500
GRID_FULL_TO = -1500

SUN_LON_MIN, SUN_LON_MAX = 178.0, 212.0   # “季秋月朔”太阳视黄经窗口（度）
MOON_LAT_ECLIPSE_MAX = 1.6                # 朔时月黄纬筛选（日食必要条件，度）
GAMMA_CENTRAL_MAX = 1.05                  # 中心食判据（γ）
MAG_MIN = 0.30                            # Gonur 本地极大食分下限
ALT_MIN_DEG = 0.0                         # Gonur 太阳真高度下限（须在地平线上）
LUO_ALT_MAX = 0.0                         # 洛阳太阳高度上限（须在地平线下）
FANG_TOL_DEG = 15.0                       # 房宿赤经容差 |Δα|（本表用于 near_fang 标记与排序）
DELTA_ALPHA_SITE_MAX = 180.0              # 站点分析范围（180° = 全部候选都做站点量）
# 时刻步长：朔搜索 0.5 d；全球食甚 0.01 d 网格 + 黄金分割；站点本地极大 2 min 网格 + 黄金分割
GRID_NN_STEP_DAYS = 0.5
GLOBAL_GRID_STEP_DAYS = 0.01
LOCAL_GRID_STEP_MIN = 2.0

OUT_CSV = os.path.join("data", "zhongkang_grid.csv") if os.path.isdir("data") else "zhongkang_grid.csv"
OUT_CSV_FULL = os.path.join("data", "zhongkang_grid_full.csv") if os.path.isdir("data") else "zhongkang_grid_full.csv"
DOCS_PATH = os.path.join("docs", "附录A_方法与口径.md")

EXCLUSION_VALUES = ("no_eclipse", "below_horizon", "mag_below_threshold",
                    "season_mismatch", "accepted")


# ============================== 星历与自检 ==============================
def setup_ephemeris():
    swe.set_ephe_path(EPHE_PATH)
    swe.set_jpl_file(JPL_FILE)
    fpath = os.path.join(EPHE_PATH, JPL_FILE)
    if not os.path.exists(fpath):
        raise FileNotFoundError("找不到 %s" % fpath)
    print("星历文件: %s  (%d 字节)" % (fpath, os.path.getsize(fpath)))

    xx, ret = swe.calc(989018.528193, swe.MOON,
                       swe.FLG_JPLEPH | swe.FLG_TRUEPOS | swe.FLG_EQUATORIAL
                       | swe.FLG_J2000 | swe.FLG_NONUT)
    if not (int(ret) & int(swe.FLG_JPLEPH)):
        raise RuntimeError(
            "Swiss Ephemeris 未使用 JPL 星历（retflag=%d），已静默退回内置解析星历。\n"
            "最常见原因：星历路径含中文/空格。\n"
            "修复：把 de441.eph 放到纯 ASCII 目录（D:/ephe）。" % int(ret))
    if abs(xx[0] - 237.8285996) > 1e-3 or abs(xx[1] + 19.7322801) > 1e-3:
        raise RuntimeError("月球探针与 DE441 参考不符：RA=%.7f Dec=%.7f" % (xx[0], xx[1]))
    print("星历自检通过：DE441 已加载")


# ============================== 历日 / ΔT ==============================
def jd_julian(year, month=1, day=1.0):
    if month <= 2:
        year -= 1
        month += 12
    return (math.floor(365.25 * (year + 4716))
            + math.floor(30.6001 * (month + 1)) + day - 1524.5)


def jd_to_julian(jd):
    jd += 0.5
    z = int(math.floor(jd))
    f = jd - z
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


def fmt_jd(jd):
    y, m, d = jd_to_julian(jd)
    day = int(math.floor(d))
    frac = d - day
    h = frac * 24.0
    hh = int(h)
    mi = int((h - hh) * 60.0)
    ss = ((h - hh) * 60.0 - mi) * 60.0
    return "%+05d-%02d-%02d %02d:%02d:%04.1f" % (y, m, day, hh, mi, ss)


def label_to_jd(label):
    s = label.strip().replace("\u2212", "-")
    date, clock = s.rsplit(" ", 1)
    m = re.match(r"^(-?\d+)-(\d{1,2})-(\d{1,2})$", date)
    if not m:
        raise ValueError("无法解析: %r" % label)
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    hh, mi, ss = clock.split(":")
    day = d + (int(hh) + int(mi) / 60.0 + float(ss) / 3600.0) / 24.0
    return jd_julian(y, mo, day)


def delta_t_seconds(jd_tt):
    y = year_of_jd(jd_tt)
    if y > -720.0:
        return -20.0 + 32.0 * ((y - 1820.0) / 100.0) ** 2
    u = (y - 1825.0) / 100.0
    return -320.0 + 32.5 * u * u


def tt_to_ut(jd_tt):
    return jd_tt - delta_t_seconds(jd_tt) / 86400.0


def norm180(x):
    return (x + 180.0) % 360.0 - 180.0


# ============================== 星历点 ==============================
FLAG_APP = swe.FLG_JPLEPH | swe.FLG_EQUATORIAL | swe.FLG_NONUT


def apparent_equatorial(jd_tt, body):
    xx, _ = swe.calc(jd_tt, body, FLAG_APP)
    return xx[0] % 360.0, xx[1], xx[2]      # RA, Dec (deg), dist (AU)


def apparent_ecliptic(jd_tt, body):
    xx, _ = swe.calc(jd_tt, body, swe.FLG_JPLEPH)
    return xx[0] % 360.0, xx[1], xx[2]      # lon, lat, dist


def sun_ra_j2000(jd_tt):
    xx, _ = swe.calc(jd_tt, swe.SUN,
                     swe.FLG_JPLEPH | swe.FLG_EQUATORIAL | swe.FLG_J2000 | swe.FLG_NONUT)
    return xx[0] % 360.0


def unit(ra_deg, dec_deg):
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    return np.array([math.cos(dec) * math.cos(ra),
                     math.cos(dec) * math.sin(ra),
                     math.sin(dec)])


def geocentric_vectors(jd_tt):
    """月球/太阳地心视矢量（km，当日平赤道）。"""
    s_ra, s_de, s_d = apparent_equatorial(jd_tt, swe.SUN)
    m_ra, m_de, m_d = apparent_equatorial(jd_tt, swe.MOON)
    S = unit(s_ra, s_de) * s_d * AU_KM
    M = unit(m_ra, m_de) * m_d * AU_KM
    return S, M


def shadow_axis_distance(jd_tt):
    S, M = geocentric_vectors(jd_tt)
    return float(np.linalg.norm(np.cross(S, M)) / np.linalg.norm(M - S))


def gamma_re(jd_tt):
    return shadow_axis_distance(jd_tt) / R_EARTH_KM


# ============================== 数值工具 ==============================
def golden_min(f, a, b, tol=1e-9):
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = b - gr * (b - a)
    d = a + gr * (b - a)
    fc, fd = f(c), f(d)
    while abs(b - a) > tol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = f(d)
    return 0.5 * (a + b)


def golden_max(f, a, b, tol=1e-9):
    return golden_min(lambda x: -f(x), a, b, tol)


def global_max(jd_nn, half=0.6, step=0.01):
    """全球食甚：影轴距极小。返回 (TT, 距离 km)。"""
    grid = np.arange(jd_nn - half, jd_nn + half + 1e-9, step)
    vals = [shadow_axis_distance(t) for t in grid]
    i = int(np.argmin(vals))
    a = grid[max(0, i - 1)]
    b = grid[min(len(grid) - 1, i + 1)]
    t = golden_min(shadow_axis_distance, a, b)
    return t, shadow_axis_distance(t)


# ============================== 站点几何 ==============================
def site_vector(jd_tt, lat_deg, lon_deg):
    """WGS84 站点矢量（当日平赤道，km）与地方恒星时（deg，GAST）。

    恒星时用 ERFA/IAU 2006（erfa.gst06a，弧度）；不用 SE 内置 sidtime0——
    后者在公元前数千年会偏离 IAU 标准约 0.3–0.4°（会传导到高度/方位与本地极大）。
    """
    jd_ut = tt_to_ut(jd_tt)
    gast = erfa.gst06a(2400000.5, jd_ut - 2400000.5,
                       2400000.5, jd_tt - 2400000.5)   # radians
    lst = (math.degrees(gast) + lon_deg) % 360.0
    lat = math.radians(lat_deg)
    e2 = FLAT_EARTH * (2.0 - FLAT_EARTH)
    n = R_EARTH_KM / math.sqrt(1.0 - e2 * math.sin(lat) ** 2)
    x = n * math.cos(lat)
    z = n * (1.0 - e2) * math.sin(lat)
    r = math.hypot(x, z)
    gclat = math.atan2(z, x)
    ra = math.radians(lst)
    v = np.array([r * math.cos(gclat) * math.cos(ra),
                  r * math.cos(gclat) * math.sin(ra),
                  r * math.sin(gclat)])
    return v, lst


def magnitude_from_vectors(rs, rm):
    """(NASA 等效食分, 中心距°, 太阳视半径°, 月球视半径°)。"""
    u = rs / np.linalg.norm(rs)
    w = rm / np.linalg.norm(rm)
    sep = math.degrees(math.acos(max(-1.0, min(1.0, float(u @ w)))))
    rhos = math.degrees(math.asin(R_SUN_KM / np.linalg.norm(rs)))
    rhom = math.degrees(math.asin(R_MOON_KM / np.linalg.norm(rm)))
    if sep >= rhos + rhom:
        mag = 0.0
    elif sep <= abs(rhom - rhos):
        mag = rhom / rhos
    else:
        mag = (rhos + rhom - sep) / (2.0 * rhos)
    return mag, sep, rhos, rhom


def local_state(jd_tt, lat_deg, lon_deg):
    S, M = geocentric_vectors(jd_tt)
    rvec, lst = site_vector(jd_tt, lat_deg, lon_deg)
    rs, rm = S - rvec, M - rvec
    mag, sep, rhos, rhom = magnitude_from_vectors(rs, rm)

    v = rs / np.linalg.norm(rs)
    ra_t = math.degrees(math.atan2(v[1], v[0])) % 360.0
    dec_t = math.degrees(math.asin(max(-1.0, min(1.0, v[2]))))
    H = norm180(lst - ra_t)
    latr, decr, Hr = map(math.radians, (lat_deg, dec_t, H))
    alt = math.degrees(math.asin(
        math.sin(latr) * math.sin(decr) + math.cos(latr) * math.cos(decr) * math.cos(Hr)))
    az = math.degrees(math.atan2(
        -math.cos(decr) * math.sin(Hr),
        math.cos(latr) * math.sin(decr)
        - math.sin(latr) * math.cos(decr) * math.cos(Hr))) % 360.0
    return dict(mag=mag, sep=sep, alt=alt, az=az, rhos=rhos, rhom=rhom, jd_tt=jd_tt)


def local_max(jd_tt_global, lat_deg, lon_deg, half_h=3.0):
    """站点顶心食分在 ±3 h 内的极大（2 min 格 + 黄金分割）。"""
    grid = np.arange(jd_tt_global - half_h / 24.0,
                     jd_tt_global + half_h / 24.0 + 1e-9,
                     2.0 / 1440.0)
    vals = [local_state(t, lat_deg, lon_deg)["mag"] for t in grid]
    i = int(np.argmax(vals))
    a = grid[max(0, i - 1)]
    b = grid[min(len(grid) - 1, i + 1)]
    t = golden_max(lambda x: local_state(x, lat_deg, lon_deg)["mag"], a, b, tol=1e-7)
    return local_state(t, lat_deg, lon_deg)


# ============================== 朔 / 黄经 ==============================
def elongation(jd_tt):
    lam_s = apparent_ecliptic(jd_tt, swe.SUN)[0]
    lam_m = apparent_ecliptic(jd_tt, swe.MOON)[0]
    return norm180(lam_m - lam_s)


def autumn_new_moons(year):
    """该天文年 8/1–11/25（TT）内的朔（从负到正穿越）。"""
    jd0 = jd_julian(year, 8, 1)
    jd1 = jd_julian(year, 11, 25)
    out = []
    t = jd0
    prev = elongation(t)
    while t < jd1:
        t2 = t + 0.5
        cur = elongation(t2)
        if prev < 0.0 <= cur:
            a, b = t, t2
            for _ in range(45):
                m = 0.5 * (a + b)
                if elongation(m) < 0.0:
                    a = m
                else:
                    b = m
            out.append(0.5 * (a + b))
        prev, t = cur, t2
    return out


def sun_tropical_lon(jd_tt):
    return apparent_ecliptic(jd_tt, swe.SUN)[0]


def moon_ecl_lat(jd_tt):
    return apparent_ecliptic(jd_tt, swe.MOON)[1]


# ============================== 单个候选的完整分析 ==============================
def analyse_epoch(jd_tt_seed):
    tg, gdist = global_max(jd_tt_seed)
    gam = gdist / R_EARTH_KM
    jd_ut = tt_to_ut(tg)
    lam_global = sun_tropical_lon(tg)
    ra_j2000 = sun_ra_j2000(tg)
    dalpha = norm180(ra_j2000 - PI_SCO_RA)

    S, M = geocentric_vectors(tg)
    _, _, rhos, rhom = magnitude_from_vectors(S, M)
    if gam >= 1.0:
        etype = "偏食"
    elif rhom > rhos:
        etype = "全食"
    else:
        etype = "环食"

    rec = dict(global_tt=tg, global_ut=fmt_jd(jd_ut), gamma=gam, etype=etype,
               sun_ra_j2000=ra_j2000, delta_alpha=dalpha, sun_lon=lam_global)
    for name, (lat, lon) in SITES.items():
        g = local_state(tg, lat, lon)          # 全球食甚瞬
        lm = local_max(tg, lat, lon)
        rec[name] = dict(global_mag=g["mag"], global_alt=g["alt"],
                         local_tt=lm["jd_tt"], local_ut=fmt_jd(tt_to_ut(lm["jd_tt"])),
                         local_mag=lm["mag"], local_alt=lm["alt"], local_az=lm["az"])
    return rec


# ============================== 模式 1：五候选矩阵 ==============================
def run_matrix():
    print("\n" + "=" * 100)
    print("模式 1：五个候选年（论文 seeds）复算与比对")
    print("=" * 100)
    rows = []
    for label, astro_year, seed in CANDIDATE_SEEDS:
        rec = analyse_epoch(seed)
        rows.append((label, astro_year, rec))
        exp = EXPECTED_M[label]
        gon = rec["哥诺尔德佩"]
        luo = rec["洛阳"]

        print("\n[%s] 全球食甚 %s UT | gamma=%.5f | %s"
              % (label, rec["global_ut"], rec["gamma"], rec["etype"]))
        print("  太阳 J2000 视赤经 %.4f°（论文 %.4f） Δα=%+.3f°（论文 %+.3f）"
              % (rec["sun_ra_j2000"], exp["ra"], rec["delta_alpha"], exp["da"]))
        print("  哥诺尔德佩 全球食甚瞬：食分 %.4f（论文 %.4f） 高度 %+.3f°（论文 %+.3f）"
              % (gon["global_mag"], exp["gg_mag"], gon["global_alt"], exp["gg_alt"]))
        print("  洛阳 全球食甚瞬：高度 %+.3f°（论文 %+.3f）"
              % (luo["global_alt"], exp["lg_alt"]))
        print("  哥诺尔德佩 本地极大 %s UT（论文 %s）"
              % (gon["local_ut"], exp["gon_ut"]))
        print("    食分 %.5f（论文 %.5f） 真高度 %+.3f°（论文 %+.3f） 方位 %.3f°（论文 %.3f）"
              % (gon["local_mag"], exp["gon_mag"], gon["local_alt"],
                 exp["gon_alt"], gon["local_az"], exp["gon_az"]))
        print("  洛阳 本地极大 %s UT，食分 %.4f，高度 %+.3f°（论文 %+.3f）"
              % (luo["local_ut"], luo["local_mag"], luo["local_alt"], exp["luo_alt"]))
        dt_min = (label_to_jd(gon["local_ut"]) - label_to_jd(exp["gon_ut"])) * 1440.0
        print("  → 本地极大时刻差 %+.2f min；食分差 %+.5f；高度差 %+.3f°"
              % (dt_min, gon["local_mag"] - exp["gon_mag"],
                 gon["local_alt"] - exp["gon_alt"]))
    return rows


# ============================== 模式 2：网格穷举 ==============================
def classify_record(rec):
    """返回 (exclusion_reason, exclusion_detail)，取值严格限定于 EXCLUSION_VALUES。"""
    if not (SUN_LON_MIN <= rec["sun_lon_nn"] <= SUN_LON_MAX):
        return ("season_mismatch",
                "太阳视黄经 %.2f° 不在 %.0f–%.0f°" % (rec["sun_lon_nn"], SUN_LON_MIN, SUN_LON_MAX))
    if rec["gamma"] >= GAMMA_CENTRAL_MAX:
        return ("no_eclipse", "γ=%.3f ≥ %.2f（无中心食）" % (rec["gamma"], GAMMA_CENTRAL_MAX))
    gm, ga, lm = rec["gon_mag"], rec["gon_alt"], rec["luo_alt"]
    if ga <= ALT_MIN_DEG:
        extra = "，且本地食分 0（无食）" if gm <= 0.0 else ""
        return ("below_horizon", "Gonur 真高度 %+.1f°（地平线下）%s" % (ga, extra))
    if gm <= 0.0:
        return ("no_eclipse", "Gonur 本地食分 0（无食）")
    if gm < MAG_MIN:
        return ("mag_below_threshold", "Gonur 食分 %.3f < %.2f" % (gm, MAG_MIN))
    if lm >= LUO_ALT_MAX:
        return ("below_horizon", "洛阳高度 %+.1f°（未在地平线下）" % lm)
    return ("accepted", "季秋✓ 日食✓ Gonur可见✓ 洛阳地平线下✓")


def _scan(y0, y1, csv_path, label, progress=25):
    print("\n" + "=" * 100)
    print("网格穷举：%s（天文年 %d … %d）" % (label, y0, y1))
    print("=" * 100)
    rows = []
    n_year = 0
    for year in range(y0, y1 + 1):
        n_year += 1
        for nn in autumn_new_moons(year):
            lam_nn = sun_tropical_lon(nn)
            if not (SUN_LON_MIN <= lam_nn <= SUN_LON_MAX):
                continue
            if abs(moon_ecl_lat(nn)) > MOON_LAT_ECLIPSE_MAX:
                continue
            tg, gdist = global_max(nn)
            gam = gdist / R_EARTH_KM
            if gam >= GAMMA_CENTRAL_MAX:
                continue

            ra_j2000 = sun_ra_j2000(tg)
            dalpha = norm180(ra_j2000 - PI_SCO_RA)
            gon = local_max(tg, *SITES["哥诺尔德佩"])
            luo = local_max(tg, *SITES["洛阳"])
            rec = dict(
                year=year, nn_ut=fmt_jd(tt_to_ut(nn)), sun_lon_nn=lam_nn,
                gamma=gam, global_ut=fmt_jd(tt_to_ut(tg)),
                sun_ra_j2000=ra_j2000, delta_alpha=dalpha,
                sun_lon_global=sun_tropical_lon(tg),
                gon_mag=gon["mag"], gon_alt=gon["alt"], gon_az=gon["az"],
                luo_mag=luo["mag"], luo_alt=luo["alt"],
                near_fang=(abs(dalpha) <= FANG_TOL_DEG),
            )
            reason, detail = classify_record(rec)
            rec["in_prior_window"] = (GRID_YEAR_FROM <= year <= GRID_YEAR_TO)
            rec["final_candidate"] = (reason == "accepted" and rec["near_fang"]
                                      and rec["in_prior_window"])
            rec["exclusion_reason"] = reason
            rec["exclusion_detail"] = detail
            rows.append(rec)
        if progress and n_year % progress == 0:
            print("  ... 已扫描 %d 年，命中 %d 条" % (n_year, len(rows)), flush=True)

    fields = ["year", "nn_ut", "sun_lon_nn", "gamma", "global_ut", "sun_ra_j2000",
              "delta_alpha", "sun_lon_global", "gon_mag", "gon_alt", "gon_az",
              "luo_mag", "luo_alt", "near_fang", "in_prior_window", "final_candidate",
              "exclusion_reason", "exclusion_detail"]
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    n_acc = sum(1 for r in rows if r["exclusion_reason"] == "accepted")
    print("\n%s 扫描完成：共 %d 条候选（accepted %d 条）；已写 %s"
          % (label, len(rows), n_acc, csv_path))
    return rows


def _markdown_table(rows):
    out = ["| 天文年 | 朔（UT） | Δα(°) | γ | Gonur 食分 | Gonur 高度(°) | 洛阳高度(°) | 房宿✓ | 窗口内 | final | exclusion_reason | 逐条说明 |",
           "|---:|---|---:|---:|---:|---:|---:|:---:|:---:|:---:|---|---|"]
    for r in sorted(rows, key=lambda x: x["year"]):
        out.append("| %+d | %s | %+.3f | %.4f | %.3f | %+.1f | %+.1f | %s | %s | %s | `%s` | %s |"
                   % (r["year"], r["nn_ut"], r["delta_alpha"], r["gamma"],
                      r["gon_mag"], r["gon_alt"], r["luo_alt"],
                      "✓" if r["near_fang"] else "—",
                      "✓" if r["in_prior_window"] else "—",
                      "✓" if r["final_candidate"] else "—",
                      r["exclusion_reason"], r["exclusion_detail"]))
    return "\n".join(out)


def update_docs_tables(win_rows, full_rows):
    """把两张表写入 docs/附录A_方法与口径.md 的 GRID_TABLES 标记块。"""
    if not os.path.exists(DOCS_PATH):
        print("[warn] 未找到 %s，跳过表格写入" % DOCS_PATH)
        return
    begin, end = "<!-- GRID_TABLES_BEGIN -->", "<!-- GRID_TABLES_END -->"
    text = open(DOCS_PATH, encoding="utf-8").read()
    if begin not in text or end not in text:
        print("[warn] docs 中未找到 GRID_TABLES 标记，跳过表格写入")
        return
    block = []
    block.append("**表 A3-1　窗口内网格（BC 2100 – BC 1900，共 %d 条）**\n" % len(win_rows))
    block.append("| 天文年 | 朔（UT） | Δα(°) | γ | Gonur 食分 | Gonur 高度(°) | 洛阳高度(°) | 房宿✓ | 窗口内 | final | exclusion_reason | 逐条说明 |")
    block.append(_markdown_table(win_rows).split("\n", 1)[1])
    block.append("\n**表 A3-2　全时段无约束对照（天文年 −2500 … −1500，共 %d 条）**\n" % len(full_rows))
    block.append("| 天文年 | 朔（UT） | Δα(°) | γ | Gonur 食分 | Gonur 高度(°) | 洛阳高度(°) | 房宿✓ | 窗口内 | final | exclusion_reason | 逐条说明 |")
    block.append(_markdown_table(full_rows).split("\n", 1)[1])
    block.append("\n> `exclusion_reason` 取值限定：`no_eclipse` / `below_horizon` / `mag_below_threshold` / "
                 "`season_mismatch` / `accepted`。其中 `accepted` 仅表示**物理与站点条件**（季秋、γ<1.05、"
                 "Gonur 食分≥%.2f 且高度>0、洛阳高度<0）通过；是否进入论文候选还须同时满足 "
                 "`房宿✓`（|Δα|≤%.0f°）与 `窗口内`（BC 2100–1900）。`final` 为三者同时成立的最终候选。\n"
                 "> 两张表由 `src/a3_zhongkang_eclipse.py` 的同一套参数生成；`season_mismatch` 仅在扩展到"
                 "全年扫描时出现，本两表已先按季秋窗口预筛。全时段表中若出现 `final=—` 的物理合格解，"
                 "其排除理由为落在先验年代窗口之外（见 `窗口内` 列），这正是必须公开窗口先验的原因。"
                 % (MAG_MIN, FANG_TOL_DEG))
    block = "\n".join(block)
    head, tail = text.split(begin, 1)
    _, tail = tail.split(end, 1)
    open(DOCS_PATH, "w", encoding="utf-8").write(head + begin + "\n" + block + "\n" + end + tail)
    print("已更新 %s 的表格块" % DOCS_PATH)



# ============================== 入口 ==============================
def main():
    setup_ephemeris()
    run_matrix()

    # 两张网格表：窗口内主表 + 全时段无约束对照表
    win_rows = _scan(GRID_YEAR_FROM, GRID_YEAR_TO, OUT_CSV, "窗口内（BC 2100–1900）")
    full_rows = _scan(GRID_FULL_FROM, GRID_FULL_TO, OUT_CSV_FULL, "全时段对照（−2500…−1500）")
    update_docs_tables(win_rows, full_rows)

    swe.close()


if __name__ == "__main__":
    main()
