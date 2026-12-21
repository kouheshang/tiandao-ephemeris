# -*- coding: utf-8 -*-
"""a5_skyfield_crosscheck.py -- 几何变换一致性核验（三方对照，BC2006-10-14）

三方：
  1) 本仓库 swisseph + DE441（数值取自 data/zhongkang_grid.csv 的 −2005 行）
  2) Skyfield + DE441（几何实现：光行时、站心、地平坐标、食分几何由 Skyfield 完成；
     位置数据仍来自 DE441，故不构成星历层独立验证）
  3) NASA Five Millennium Canon（Espenak & Meeus）——其覆盖下限为天文年 −1999，
     BC 2006 = −2005 超出目录范围，故本表以同源 DE441 的 Kumar (2026) 目录条目代第三列，
     并明确标注 NASA Canon 无条目。

Skyfield 的 DE441 数据源：
  * 首选：环境变量 DE441_BSP 指向 de441_part-1.bsp（约 3.2 GB），脚本用 Skyfield 直接读取；
  * 回退：无 BSP 时，用 pyswisseph 从 de441.eph 取 DE441 几何位置（AU, AU/day），
    构造最小 VectorFunction 交给 Skyfield，由 Skyfield 完成光行时/站心/几何计算。
    该回退模式在输出与文档中会明确标注 "SE-bridge"。

运行：
  python src/a5_skyfield_crosscheck.py                 # 自动选择 BSP 或 SE-bridge
  set DE441_BSP=D:/ephe/de441_part-1.bsp  &&  python src/a5_skyfield_crosscheck.py
"""
import argparse
import math
import os
import sys

import numpy as np

SEED_TT = 989018.528193          # BC2006-10-14 全球食甚（TT，论文 seeds）
R_SUN_KM = 696000.0
R_MOON_KM = 1737.4
R_EARTH_KM = 6378.1366
AU_KM = 149597870.700
DAY_S = 86400.0
EMRAT = 81.3005682
EARTH_SHARE = 1.0 / (1.0 + EMRAT)
MOON_SHARE = EMRAT / (1.0 + EMRAT)

EPHE_PATH = os.environ.get("EPHE_PATH", "D:/ephe")
JPL_FILE = os.environ.get("A3_JPL_FILE", "de441.eph")
BSP_PATH = os.environ.get("DE441_BSP", "")
DOCS_PATH = os.path.join("docs", "附录A_方法与口径.md")
MARK_BEGIN, MARK_END = "<!-- SKYFIELD_TABLE_BEGIN -->", "<!-- SKYFIELD_TABLE_END -->"

# Kumar 2026 目录（Cat# 25783，Saros 21，同源 JPL DE441）——用于替代超出范围的 NASA Canon
KUMAR = dict(gamma=0.8446, mag=1.0297, td="−2005-10-15 00:40:01")


# ---------------- 历日 / ΔT（与 a3 同口径） ----------------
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


def delta_t_seconds(jd_tt):
    y = year_of_jd(jd_tt)
    if y > -720.0:
        return -20.0 + 32.0 * ((y - 1820.0) / 100.0) ** 2
    u = (y - 1825.0) / 100.0
    return -320.0 + 32.5 * u * u


def fmt_jd(jd):
    y, m, d = jd_to_julian(jd)
    day = int(math.floor(d)); frac = d - day
    h = frac * 24.0; hh = int(h)
    mi = int((h - hh) * 60.0); ss = ((h - hh) * 60.0 - mi) * 60.0
    return "%+05d-%02d-%02d %02d:%02d:%04.1f" % (y, m, day, hh, mi, ss)


def norm180(x):
    return (x + 180.0) % 360.0 - 180.0


# ---------------- 星历：BSP 或 SE-bridge ----------------
def build_ephemeris(skyfield_path=None, bsp_path=None):
    if skyfield_path:
        sys.path.insert(0, skyfield_path)
    from skyfield.api import load, load_file, wgs84
    from skyfield.vectorlib import VectorFunction

    mode = "skyfield-bsp"
    if bsp_path:
        eph = load_file(bsp_path)
        earth, moon, sun = eph["earth"], eph["moon"], eph["sun"]
    else:
        import swisseph as swe
        swe.set_ephe_path(EPHE_PATH)
        swe.set_jpl_file(JPL_FILE)
        flags = (swe.FLG_JPLEPH | swe.FLG_TRUEPOS | swe.FLG_XYZ
                 | swe.FLG_EQUATORIAL | swe.FLG_J2000 | swe.FLG_NONUT)

        def xyz(jd, body):
            xx, ret = swe.calc(jd, body, flags)
            if not (int(ret) & int(swe.FLG_JPLEPH)):
                raise RuntimeError("DE441 未加载（retflag=%d）" % int(ret))
            return np.array(xx[0:3], float), np.array(xx[3:6], float)

        def bary(jd, body):
            if body == "earth":
                m, mv = xyz(jd, swe.MOON)
                return -m * EARTH_SHARE, -mv * EARTH_SHARE
            if body == "moon":
                m, mv = xyz(jd, swe.MOON)
                return m * MOON_SHARE, mv * MOON_SHARE
            s, sv = xyz(jd, swe.SUN)
            m, mv = xyz(jd, swe.MOON)
            return s - m * EARTH_SHARE, sv - mv * EARTH_SHARE

        class Seg(VectorFunction):
            ephemeris = None

            def __init__(self, center, target, body):
                self.center, self.target, self.body = center, target, body

            def _at(self, t):
                p, v = bary(float(t.tdb), self.body)
                return p, v, None, None

        class Kernel(dict):
            def __getitem__(self, key):
                return dict.__getitem__(self, key)

        earth = Seg(0, 399, "earth")
        moon = Seg(0, 301, "moon")
        sun = Seg(0, 10, "sun")
        kernel = Kernel({399: earth, 301: moon, 10: sun})
        earth.ephemeris = moon.ephemeris = sun.ephemeris = kernel
        mode = "SE-bridge (DE441 via pyswisseph)"

    ts = load.timescale()
    return mode, ts, earth, moon, sun, wgs84


# ---------------- 几何 ----------------
def _apparent(observer, target, ts, t):
    from skyfield.constants import AU_KM as _AU
    app = observer.at(t).observe(target).apparent(deflectors=())
    p = app.position.au
    dist_km = float(np.linalg.norm(p)) * _AU
    alt, az, _ = app.altaz()
    return p, dist_km, alt.degrees, az.degrees


def magnitude(observer, ts, t, moon, sun):
    pm, dm, _, _ = _apparent(observer, moon, ts, t)
    ps, ds, _, _ = _apparent(observer, sun, ts, t)
    cos_sep = np.dot(pm, ps) / (np.linalg.norm(pm) * np.linalg.norm(ps))
    sep = math.degrees(math.acos(max(-1.0, min(1.0, float(cos_sep)))))
    rhos = math.degrees(math.asin(R_SUN_KM / ds))
    rhom = math.degrees(math.asin(R_MOON_KM / dm))
    if sep >= rhos + rhom:
        mag = 0.0
    elif sep <= abs(rhom - rhos):
        mag = rhom / rhos
    else:
        mag = (rhos + rhom - sep) / (2.0 * rhos)
    return mag, sep, ds, dm


def gamma_sky(earth, moon, sun, ts, jd_tt):
    from skyfield.constants import AU_KM as _AU
    t = ts.tt_jd(jd_tt)
    ps = earth.at(t).observe(sun).apparent(deflectors=()).position.au
    pm = earth.at(t).observe(moon).apparent(deflectors=()).position.au
    d = np.linalg.norm(np.cross(pm, ps)) / np.linalg.norm(pm - ps) * _AU
    return d / R_EARTH_KM


def golden_min(f, a, b, tol=1e-7):
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = b - gr * (b - a); d = a + gr * (b - a)
    fc, fd = f(c), f(d)
    while abs(b - a) > tol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a); fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a); fd = f(d)
    return 0.5 * (a + b)


def greatest_eclipse(earth, moon, sun, ts):
    grid = np.arange(SEED_TT - 0.6, SEED_TT + 0.6 + 1e-9, 0.01)
    vals = [gamma_sky(earth, moon, sun, ts, x) for x in grid]
    i = int(np.argmin(vals))
    a, b = grid[max(0, i - 1)], grid[min(len(grid) - 1, i + 1)]
    t = golden_min(lambda x: gamma_sky(earth, moon, sun, ts, x), a, b)
    return t, gamma_sky(earth, moon, sun, ts, t)


def local_max(earth, moon, sun, ts, wgs84, jd_tt_g, lat, lon):
    observer = earth + wgs84.latlon(lat, lon, elevation_m=0.0)
    grid = np.arange(jd_tt_g - 3.0 / 24.0, jd_tt_g + 3.0 / 24.0 + 1e-9, 2.0 / 1440.0)
    vals = [magnitude(observer, ts, ts.tt_jd(x), moon, sun)[0] for x in grid]
    i = int(np.argmax(vals))
    a, b = grid[max(0, i - 1)], grid[min(len(grid) - 1, i + 1)]
    t = golden_min(lambda x: -magnitude(observer, ts, ts.tt_jd(x), moon, sun)[0], a, b)
    tt = ts.tt_jd(t)
    mag, sep, ds, dm = magnitude(observer, ts, tt, moon, sun)
    _, _, alt, az = _apparent(observer, sun, ts, tt)
    return dict(jd_tt=t, mag=mag, alt=alt, az=az, ut=fmt_jd(t - delta_t_seconds(t) / DAY_S))


# ---------------- 主流程 ----------------
def repo_reference():
    import csv
    p = os.path.join("data", "zhongkang_grid.csv")
    for r in csv.DictReader(open(p, encoding="utf-8-sig")):
        if int(r["year"]) == -2005:
            td = r["global_ut"]
            # 本仓库 CSV 的 global_ut 是 UT；TD = UT + ΔT（近似取年值 47334 s）
            return dict(ut=td, gamma=float(r["gamma"]),
                        gon_mag=float(r["gon_mag"]), gon_alt=float(r["gon_alt"]),
                        luo_alt=float(r["luo_alt"]))
    raise RuntimeError("未在 data/zhongkang_grid.csv 找到 -2005 行")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skyfield-path", default=os.environ.get("SKYFIELD_PATH", ""),
                    help="可选：skyfield 安装目录（本地隔离安装时使用）")
    ap.add_argument("--bsp", default=BSP_PATH, help="可选：DE441 BSP 路径；缺省用 SE-bridge")
    ap.add_argument("--docs", default=DOCS_PATH)
    args = ap.parse_args()

    mode, ts, earth, moon, sun, wgs84 = build_ephemeris(args.skyfield_path, args.bsp)
    print("Skyfield 模式：", mode)
    if mode.startswith("SE-bridge"):
        print("[warn] 未提供 DE441 BSP，本列使用 SE-bridge：DE441 几何位置经 pyswisseph 采样，"
              "Skyfield 负责光行时/站心/几何；提供 BSP 可得星历层独立路径。")

    jd_g, gam = greatest_eclipse(earth, moon, sun, ts)
    jd_ut = jd_g - delta_t_seconds(jd_g) / DAY_S
    print("全球食甚 TT %.6f (%s)  UT %s  gamma=%.6f"
          % (jd_g, fmt_jd(jd_g), fmt_jd(jd_ut), gam))

    gon = local_max(earth, moon, sun, ts, wgs84, jd_g, 38.2132, 62.0370)
    luo = local_max(earth, moon, sun, ts, wgs84, jd_g, 34.69, 112.69)
    print("Gonur 本地极大 UT %s  食分 %.6f  高度 %+.3f°  方位 %.3f°"
          % (gon["ut"], gon["mag"], gon["alt"], gon["az"]))
    print("洛阳 本地极大 UT %s  食分 %.6f  高度 %+.3f°"
          % (luo["ut"], luo["mag"], luo["alt"]))

    repo = repo_reference()
    print("本仓库参考：UT %s gamma %.5f Gonur mag %.5f alt %+.3f luo %.3f"
          % (repo["ut"], repo["gamma"], repo["gon_mag"], repo["gon_alt"], repo["luo_alt"]))

    # 差值（Skyfield − repo）
    def tdiff(a, b):
        return (a - b) * DAY_S / 60.0
    print("差值：UT 时刻 %+.2f min，gamma %+.6f，Gonur 食分 %+.6f，高度 %+.3f°"
          % (tdiff(jd_ut, _ut_from_label(repo["ut"])), gam - repo["gamma"],
             gon["mag"] - repo["gon_mag"], gon["alt"] - repo["gon_alt"]))

    # 写 markdown 表
    table = build_table(repo, dict(td=fmt_jd(jd_g), ut=fmt_jd(jd_ut), gamma=gam,
                                   gon_mag=gon["mag"], gon_alt=gon["alt"],
                                   luo_alt=luo["alt"]))
    print("\n" + table)
    update_docs(args.docs, table, mode)


def _ut_from_label(label):
    # label 形如 "-2005-10-14 11:31:07.2"（前推儒略历）
    import re
    s = label.strip().replace("\u2212", "-")
    date, clock = s.rsplit(" ", 1)
    m = re.match(r"^(-?\d+)-(\d{1,2})-(\d{1,2})$", date)
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    hh, mi, ss = clock.split(":")
    day = d + (int(hh) + int(mi) / 60.0 + float(ss) / 3600.0) / 24.0
    return _jd_julian(y, mo, day)


def _jd_julian(year, month, day):
    if month <= 2:
        year -= 1; month += 12
    return (math.floor(365.25 * (year + 4716))
            + math.floor(30.6001 * (month + 1)) + day - 1524.5)


def build_table(repo, sky):
    td_repo = _repo_td(repo)
    td_sky = sky["td"]
    dt_sec = (_ut_from_label(td_sky) - _ut_from_label(td_repo)) * DAY_S
    lines = []
    lines.append("**表 A5-1　BC 2006-10-14 日食几何一致性对照**\n")
    lines.append("| 来源 | 全球食甚 TD（TT） | UT 标签 | γ | Gonur 本地食分 | Gonur 真高度(°) | 洛阳高度(°) |")
    lines.append("|---|---|---|---:|---:|---:|---:|")
    lines.append("| 本仓库（swisseph + DE441） | %s | %s | %.5f | %.5f | %+.3f | %+.3f |"
                 % (td_repo, repo["ut"], repo["gamma"], repo["gon_mag"],
                    repo["gon_alt"], repo["luo_alt"]))
    lines.append("| Skyfield（DE441） | %s | %s | %.6f | %.6f | %+.3f | %+.3f |"
                 % (td_sky, sky["ut"], sky["gamma"], sky["gon_mag"],
                    sky["gon_alt"], sky["luo_alt"]))
    lines.append("| NASA Five Millennium Canon | **无条目**（覆盖下限 −1999；BC2006 = −2005） | — | — | — | — | — |")
    lines.append("| Kumar 2026（同源 DE441 目录） | %s | — | %.4f | %.4f（食甚食分，口径不同） | — | — |"
                 % (KUMAR["td"], KUMAR["gamma"], KUMAR["mag"]))
    lines.append("\n**表 A5-2　差值（以本仓库为基准）**\n")
    lines.append("| 对比 | 食甚时刻差 | γ 差 | Gonur 食分差 | Gonur 高度差 |")
    lines.append("|---|---:|---:|---:|---:|")
    lines.append("| Skyfield − 本仓库 | %+.2f s | %+.6f | %+.6f | %+.3f° |"
                 % (dt_sec, sky["gamma"] - repo["gamma"],
                    sky["gon_mag"] - repo["gon_mag"],
                    sky["gon_alt"] - repo["gon_alt"]))
    lines.append("| Kumar − 本仓库 | %+.2f s（TD） | %+.4f | 口径不同，不可直接相减 | — |"
                 % ((_ut_from_label(KUMAR["td"]) - _ut_from_label(td_repo)) * DAY_S,
                    KUMAR["gamma"] - repo["gamma"]))
    lines.append("\n> 说明：Skyfield 与 swisseph 两条几何实现使用同一 DE441 数据；差异来源为"
                 "光行时迭代、周年光行差、站心几何的数值实现（均在毫秒/毫角秒量级）。"
                 "**本节位置数据源自单一星历（DE441 via pyswisseph），星历层独立对照待补。**"
                 "Kumar 2026 为同源 DE441 的 30,000 年目录，其“食分”为食甚食分口径，"
                 "与本表 Gonur 本地食分不可直接相减。")
    return "\n".join(lines)


def _repo_td(repo):
    # repo CSV global_ut 为 UT；TD = UT + ΔT（年值 47334 s，论文口径）
    return fmt_jd(_ut_from_label(repo["ut"]) + 47334.0 / DAY_S)


def update_docs(path, table, mode):
    if not os.path.exists(path):
        print("[warn] 未找到 %s" % path); return
    text = open(path, encoding="utf-8").read()
    if MARK_BEGIN not in text or MARK_END not in text:
        print("[warn] docs 缺少 SKYFIELD_TABLE 标记"); return
    head, rest = text.split(MARK_BEGIN, 1)
    _, tail = rest.split(MARK_END, 1)
    block = table + "\n\n> Skyfield 数据源模式：`%s`。NASA Canon 不覆盖 BC2006，第三列以 Kumar 2026 目录替代并标注。" % mode
    open(path, "w", encoding="utf-8").write(head + MARK_BEGIN + "\n" + block + "\n" + MARK_END + tail)
    print("已更新 %s 的 Skyfield 对照表" % path)


if __name__ == "__main__":
    main()
