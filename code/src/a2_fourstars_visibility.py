# -*- coding: utf-8 -*-
"""
《天道裁决》附录 A.2 —— 四仲中星黄昏可见性判别（独立复算，pyswisseph 版）

星表：Hipparcos I/239/hip_main（J2000 ICRS + 自行）
地点：二里头/洛阳 34.69N, 112.69E
历元：天文年 -1999（BC 2000）
判据：Schaefer (1990) 肉眼极限星等；黄昏带 -6° ~ -12°
运行（仓库根目录）：python src/a2_fourstars_visibility.py
星历目录用环境变量 EPHE_PATH 指定（默认 D:/ephe）。
"""

import csv
import math
import os

import numpy as np
import erfa
import swisseph as swe

# ============================== 可调参数 ==============================
EPHE_PATH = os.environ.get("EPHE_PATH", "D:/ephe")   # 星历目录；可用环境变量覆盖
JPL_FILE  = os.environ.get("A3_JPL_FILE", "de441.eph")

SITE_LAT = 34.69                 # 北纬
SITE_LON = 112.69                # 东经
EPOCH_ASTRO_YEAR = -1999         # BC 2000（天文纪年；无公元 0 年）
OUT_CSV = os.path.join("data", "a2_fourstars_SE.csv") if os.path.isdir("data") else "a2_fourstars_SE.csv"

K_EXT = 0.2                      # 消光系数 mag/airmass
OBSERVER_AGE = 25.0
SNELLEN = 1.0
DARK_SKY_NL = 250.0
AIRGLOW_NL = 145.0
IDEAL_LIMIT = 6.5

# ============================== 四星（距星） ==============================
# ra/dec: Hipparcos J2000 ICRS, deg; pmra = mu_alpha*cos(delta), mas/yr
STARS = {
    "星鸟": dict(desc="Alphard (alpha Hya, HIP 46390)",
                 ra=141.89684698, dec=-8.65860253, pmra=-14.49, pmde=33.25, v=1.99),
    "星火": dict(desc="Antares (alpha Sco, HIP 80763)",
                 ra=247.35192046, dec=-26.43200249, pmra=-10.16, pmde=-23.21, v=1.06),
    "星虚": dict(desc="Sadalsuud (beta Aqr, HIP 106278)",
                 ra=322.88972517, dec=-5.57117221, pmra=22.79, pmde=-6.70, v=2.90),
    "星昴": dict(desc="Alcyone (eta Tau, HIP 17702)",
                 ra=56.87115217, dec=24.10513715, pmra=19.35, pmde=-43.11, v=2.85),
}

# (节气, 太阳视黄经, 当季对应星)
SEASONS = [("春分", 0.0, "星鸟"),
           ("夏至", 90.0, "星火"),
           ("秋分", 180.0, "星虚"),
           ("冬至", 270.0, "星昴")]

# 论文正文口径（用于自动比对）
PAPER = {
    ("春分", "星鸟"): dict(dur=29.0, ha=9.07, alt_tr=56.49),
    ("夏至", "星火"): dict(dur=36.0, ha=19.30, alt_tr=45.80),
    ("秋分", "星虚"): dict(dur=20.0, ha=12.95, alt_tr=40.38),
    ("冬至", "星昴"): dict(dur=22.0, ha=-8.68, alt_tr=60.53),
}
PAPER_EXTRA = {("夏至", "星虚"): 19.0, ("秋分", "星昴"): 12.0}


# ============================== 星历与自检 ==============================
def setup_ephemeris():
    """设置星历并强制确认真的在用 DE441（防止静默退回内置解析星历）。"""
    swe.set_ephe_path(EPHE_PATH)
    swe.set_jpl_file(JPL_FILE)

    fpath = os.path.join(EPHE_PATH, JPL_FILE)
    if not os.path.exists(fpath):
        raise FileNotFoundError("找不到 %s" % fpath)
    print("星历文件: %s  (%d 字节)" % (fpath, os.path.getsize(fpath)))

    # 探针：JD_TT 989018.528193（BC2006 食甚）月球几何位置（J2000 平赤道）
    xx, ret = swe.calc(989018.528193, swe.MOON,
                       swe.FLG_JPLEPH | swe.FLG_TRUEPOS | swe.FLG_EQUATORIAL
                       | swe.FLG_J2000 | swe.FLG_NONUT)
    if not (int(ret) & int(swe.FLG_JPLEPH)):
        raise RuntimeError(
            "Swiss Ephemeris 未使用 JPL 星历（retflag=%d），已静默退回内置解析星历。\n"
            "最常见原因：星历路径含中文/空格，C 库按 ANSI 打开失败。\n"
            "修复：把 de441.eph 复制或硬链接到纯 ASCII 目录（如 D:/ephe）。"
            % int(ret))
    if abs(xx[0] - 237.8285996) > 1e-3 or abs(xx[1] + 19.7322801) > 1e-3:
        raise RuntimeError(
            "月球探针与 DE441 参考不符：RA=%.7f Dec=%.7f（应为 237.8285996 / -19.7322801）。"
            % (xx[0], xx[1]))
    print("星历自检通过：DE441 已加载，探针 RA=%.7f Dec=%.7f" % (xx[0], xx[1]))


# ============================== 历日 / ΔT ==============================
def jd_julian(year, month=1, day=1.0):
    """天文纪年 + 前推儒略历 -> JD（无公元 0 年；BC2006 = -2005）。"""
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


def delta_t_seconds(jd_tt):
    """SMH2016 长周期模型（BC 段）；非 BC 段用 EM2006 兜底。"""
    y = year_of_jd(jd_tt)
    if y > -720.0:
        return -20.0 + 32.0 * ((y - 1820.0) / 100.0) ** 2
    u = (y - 1825.0) / 100.0
    return -320.0 + 32.5 * u * u


def tt_to_ut(jd_tt):
    return jd_tt - delta_t_seconds(jd_tt) / 86400.0


def norm180(x):
    return (x + 180.0) % 360.0 - 180.0


# ============================== 太阳 / 恒星位置 ==============================
def sun_equatorial_of_date(jd_tt):
    """太阳视赤经/赤纬（当日平赤道，不含章动），deg。"""
    xx, _ = swe.calc(jd_tt, swe.SUN,
                     swe.FLG_JPLEPH | swe.FLG_EQUATORIAL | swe.FLG_NONUT)
    return xx[0] % 360.0, xx[1]


def sun_tropical_lon(jd_tt):
    """太阳视黄经（当日平春分点），deg。"""
    xx, _ = swe.calc(jd_tt, swe.SUN, swe.FLG_JPLEPH)
    return xx[0] % 360.0


def lst_deg(jd_ut):
    """洛阳地方恒星时（度，GAST）。UT1 = UT；用 ERFA/IAU 2006 而非 SE 内置 sidtime0。"""
    jd_tt = jd_ut + delta_t_seconds(jd_ut) / 86400.0
    g = erfa.gst06a(2400000.5, jd_ut - 2400000.5,
                    2400000.5, jd_tt - 2400000.5)   # radians
    return (math.degrees(g) + SITE_LON) % 360.0


def alt_from_ha(dec_deg, ha_deg, lat_deg=SITE_LAT):
    lat, dec, ha = map(math.radians, (lat_deg, dec_deg, ha_deg))
    s = math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(ha)
    return math.degrees(math.asin(max(-1.0, min(1.0, s))))


def sun_alt(jd_ut):
    jd_tt = jd_ut + delta_t_seconds(jd_ut) / 86400.0
    ra, dec = sun_equatorial_of_date(jd_tt)
    return alt_from_ha(dec, norm180(lst_deg(jd_ut) - ra))


def star_alt(jd_ut, ra_date, dec_date):
    return alt_from_ha(dec_date, norm180(lst_deg(jd_ut) - ra_date))


# ============================== 自行 + IAU2006 岁差 ==============================
def apply_pm(star, jd_tt):
    dt = (jd_tt - 2451545.0) / 365.25
    ra = star["ra"] + (star["pmra"] / 1000.0 / 3600.0) * dt / math.cos(math.radians(star["dec"]))
    dec = star["dec"] + (star["pmde"] / 1000.0 / 3600.0) * dt
    return ra % 360.0, dec


def precess_iau2006(ra_deg, dec_deg, jd_tt):
    """J2000 平赤道 -> jd_tt 当日平赤道（IAU 2006 ζ,z,θ；未计框偏置 <0.05"）。"""
    t = (jd_tt - 2451545.0) / 36525.0
    zeta = (2.650545 + 2306.083227 * t + 0.2988499 * t ** 2 + 0.01801828 * t ** 3
            - 0.000005971 * t ** 4 - 0.0000003173 * t ** 5) / 3600.0
    z = (-2.650545 + 2306.077181 * t + 1.0927348 * t ** 2 + 0.01826837 * t ** 3
         - 0.000028596 * t ** 4 - 0.0000002904 * t ** 5) / 3600.0
    theta = (2004.191903 * t - 0.4294934 * t ** 2 - 0.04182264 * t ** 3
             - 0.000007089 * t ** 4 - 0.0000001274 * t ** 5) / 3600.0

    a0 = math.radians(ra_deg)
    d0 = math.radians(dec_deg)
    zr, zetar, thr = map(math.radians, (z, zeta, theta))
    A = math.cos(d0) * math.sin(a0 + zetar)
    B = math.cos(thr) * math.cos(d0) * math.cos(a0 + zetar) - math.sin(thr) * math.sin(d0)
    C = math.sin(thr) * math.cos(d0) * math.cos(a0 + zetar) + math.cos(thr) * math.sin(d0)
    a = math.atan2(A, B) + zr
    d = math.asin(max(-1.0, min(1.0, C)))
    return math.degrees(a) % 360.0, math.degrees(d)


# ============================== Schaefer (1990) 可见性 ==============================
def twilight_sky_brightness(sun_alt_deg):
    h = -sun_alt_deg
    if h <= 0.0:
        return 1.0e10
    if h > 18.0:
        return AIRGLOW_NL
    if h <= 6.0:
        b = 1.0e8 * math.exp(-1.5 * h)
    elif h <= 12.0:
        b6 = 1.0e8 * math.exp(-9.0)
        frac = (h - 6.0) / 6.0
        b = b6 * (1000.0 / b6) ** frac
    else:
        b = 1000.0 * math.exp(-0.4 * (h - 12.0))
    return b + AIRGLOW_NL


def airmass(alt_deg):
    if alt_deg <= 0.0:
        return 40.0
    x = 1.0 / (math.sin(math.radians(alt_deg))
               + 0.50572 * (alt_deg + 6.07995) ** -1.6364)
    return min(max(x, 1.0), 40.0)


def limiting_magnitude(sun_alt_deg, obj_alt_deg):
    b = twilight_sky_brightness(sun_alt_deg)
    sky_factor = 2.5 * math.log10(b / DARK_SKY_NL) if b > DARK_SKY_NL else 0.0
    age_factor = 0.1 * (OBSERVER_AGE - 20.0) / 10.0 if OBSERVER_AGE > 20.0 else 0.0
    snellen_factor = 2.5 * math.log10(1.0 / SNELLEN) if (SNELLEN > 0 and SNELLEN != 1.0) else 0.0
    extinction = K_EXT * (airmass(obj_alt_deg) - 1.0)
    return IDEAL_LIMIT - sky_factor - age_factor - snellen_factor - extinction


def is_visible(vmag, sun_alt_deg, obj_alt_deg):
    if obj_alt_deg <= 0.0 or sun_alt_deg >= 0.0:
        return False
    return vmag <= limiting_magnitude(sun_alt_deg, obj_alt_deg)


# ============================== 节气 / 黄昏 / 中天 ==============================
def find_season(year, target_deg):
    """该天文年内太阳视黄经首次到达 target_deg 的 TT 时刻。"""
    jd0 = jd_julian(year, 1, 1) - 5.0
    jd1 = jd_julian(year + 1, 1, 1) + 5.0
    jd = jd0
    prev = norm180(sun_tropical_lon(jd) - target_deg)
    while jd < jd1:
        nxt = jd + 1.0
        cur = norm180(sun_tropical_lon(nxt) - target_deg)
        if prev < 0.0 <= cur:
            a, b = jd, nxt
            for _ in range(50):
                m = 0.5 * (a + b)
                if norm180(sun_tropical_lon(m) - target_deg) < 0.0:
                    a = m
                else:
                    b = m
            return 0.5 * (a + b)
        prev, jd = cur, nxt
    raise RuntimeError("未找到太阳黄经 %.1f° 事件（年 %d）" % (target_deg, year))


def twilight_pair(event_ut):
    """最接近 event_ut 的晚间 -6° / -12° 太阳高度穿越时刻（UT）。"""
    ts = np.arange(event_ut - 1.3, event_ut + 1.3, 5.0 / 1440.0)
    vals = [sun_alt(t) for t in ts]
    pairs = []
    for i in range(1, len(ts)):
        if vals[i - 1] > -6.0 >= vals[i]:
            a, b = ts[i - 1], ts[i]
            for _ in range(50):
                m = 0.5 * (a + b)
                if sun_alt(m) > -6.0:
                    a = m
                else:
                    b = m
            t6 = 0.5 * (a + b)
            j = i
            while j < len(ts) and vals[j] > -12.0:
                j += 1
            if j >= len(ts):
                continue
            a, b = ts[j - 1], ts[j]
            for _ in range(50):
                m = 0.5 * (a + b)
                if sun_alt(m) > -12.0:
                    a = m
                else:
                    b = m
            pairs.append((t6, 0.5 * (a + b)))
    if not pairs:
        raise RuntimeError("未找到黄昏 -6/-12° 时段")
    return min(pairs, key=lambda p: abs(0.5 * (p[0] + p[1]) - event_ut))


def transit_time(ra_date, t_center):
    """上中天 UT：LST = alpha，取最接近 t_center 的根。"""
    def f(t):
        return norm180(lst_deg(t) - ra_date)

    ts = np.arange(t_center - 0.6, t_center + 0.6, 0.05)
    vals = [f(t) for t in ts]
    for i in range(1, len(ts)):
        if vals[i - 1] < 0.0 <= vals[i]:
            a, b = ts[i - 1], ts[i]
            for _ in range(50):
                m = 0.5 * (a + b)
                if f(m) < 0.0:
                    a = m
                else:
                    b = m
            return 0.5 * (a + b)
    raise RuntimeError("未找到上中天")


# ============================== 主计算 ==============================
def compute():
    rows = []
    seasons = []
    for season, target, season_star in SEASONS:
        ev_tt = find_season(EPOCH_ASTRO_YEAR, target)
        ev_ut = tt_to_ut(ev_tt)
        t6, t12 = twilight_pair(ev_ut)
        center = 0.5 * (t6 + t12)
        seasons.append(dict(season=season, event_ut=fmt_jd(ev_ut),
                            t6=fmt_jd(t6), t12=fmt_jd(t12),
                            minutes=(t12 - t6) * 1440.0))
        print("\n%s：季节时刻 %s UT；黄昏 %s → %s（%.1f min）"
              % (season, fmt_jd(ev_ut), fmt_jd(t6), fmt_jd(t12), (t12 - t6) * 1440.0))

        for sname, star in STARS.items():
            ra_pm, dec_pm = apply_pm(star, ev_tt)
            ra_d, dec_d = precess_iau2006(ra_pm, dec_pm, ev_tt)

            tc = transit_time(ra_d, center)
            alt_tr = alt_from_ha(dec_d, 0.0)
            ha_c = norm180(lst_deg(center) - ra_d)
            alt_c = alt_from_ha(dec_d, ha_c)

            grid = np.arange(t6, t12, 1.0 / 1440.0)
            vis = []
            for t in grid:
                sa = sun_alt(t)
                aa = star_alt(t, ra_d, dec_d)
                if is_visible(star["v"], sa, aa):
                    vis.append(t)
            dur = 0.0 if not vis else (max(vis) - min(vis)) * 1440.0
            mlim = limiting_magnitude(sun_alt(center), alt_c)

            rows.append(dict(season=season, star=sname, desc=star["desc"],
                             ra_date=ra_d, dec_date=dec_d,
                             transit_ut=fmt_jd(tc), transit_alt_deg=alt_tr,
                             ha_deg=ha_c, alt_center_deg=alt_c,
                             duration_min=dur, mlim_center=mlim, vmag=star["v"]))
    return rows, seasons


def main():
    setup_ephemeris()
    rows, seasons = compute()

    # ---- 写 CSV ----
    with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as fh:
        fields = ["season", "star", "desc", "ra_date", "dec_date", "transit_ut",
                  "transit_alt_deg", "ha_deg", "alt_center_deg",
                  "duration_min", "mlim_center", "vmag"]
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("\n已写 %s" % OUT_CSV)

    # ---- 16 行总表 ----
    print("\n================ 四季 × 四星 黄昏可见性 ================")
    print("%-4s %-4s %10s %10s %8s %8s" % ("节气", "星", "时角H(°)", "中点高度(°)", "中天UT", "可见(min)"))
    for r in rows:
        print("%-4s %-4s %+10.2f %10.2f %12s %8.1f"
              % (r["season"], r["star"], r["ha_deg"], r["alt_center_deg"],
                 r["transit_ut"][-8:], r["duration_min"]))

    # ---- 与论文 A.2 比对 ----
    print("\n================ 与论文 A.2 比对（Schaefer 口径） ================")
    by = {(r["season"], r["star"]): r for r in rows}
    for (season, sname), exp in PAPER.items():
        r = by[(season, sname)]
        print("%s·%s：可见 %.1f min（论文 %.1f，差 %+0.1f）| 时角 %+0.2f°（论文 %+0.2f）| 中天高度 %.2f°（论文 %.2f）"
              % (season, sname, r["duration_min"], exp["dur"],
                 r["duration_min"] - exp["dur"], r["ha_deg"], exp["ha"],
                 r["transit_alt_deg"], exp["alt_tr"]))
    for (season, sname), exp in PAPER_EXTRA.items():
        r = by[(season, sname)]
        print("%s·%s（非当季）：可见 %.1f min（论文 %.1f，差 %+0.1f）"
              % (season, sname, r["duration_min"], exp, r["duration_min"] - exp))


if __name__ == "__main__":
    main()
