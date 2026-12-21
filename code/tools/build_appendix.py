# -*- coding: utf-8 -*-
"""生成《天道裁决》附录 A（第 5 轮核验版）的 Markdown 与 DOCX。

数据全部来自仓库 data/ 与 docs/ 的已核验结果；本脚本不重新计算天文量。
运行：
    python tools/build_appendix.py
输出：
    docs/附录A_数据来源与可复现性_第5轮.md
    ../附录A_数据来源与可复现性_第5轮.docx
"""
import csv
import math
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WORKSPACE = REPO.parent
MD_PATH = REPO / "docs" / "附录A_数据来源与可复现性_第5轮.md"
DOCX_PATH = WORKSPACE / "附录A_数据来源与可复现性_第5轮.docx"

BLOCKS = []


def h(level, text):
    BLOCKS.append(("h", level, text))


def p(text):
    BLOCKS.append(("p", text))


def bullets(items):
    BLOCKS.append(("ul", list(items)))


def caption(text):
    BLOCKS.append(("cap", text))


def table(headers, rows, widths=None, font_size=7.0):
    BLOCKS.append(("table", headers, rows, widths, font_size))


def note(text):
    BLOCKS.append(("note", text))


def pagebreak():
    BLOCKS.append(("pb",))


# ---------------------------------------------------------------- 数据读取
def read_grid(name):
    with open(REPO / "data" / name, encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


WIN = read_grid("zhongkang_grid.csv")
FULL = read_grid("zhongkang_grid_full.csv")
with open(REPO / "data" / "a2_fourstars_SE.csv", encoding="utf-8-sig") as fh:
    A2 = list(csv.DictReader(fh))


def csv_line_map(name):
    lines = (REPO / "data" / name).read_text(encoding="utf-8-sig").splitlines()
    return {ln.split(",")[0]: i for i, ln in enumerate(lines[1:], start=2)}


WIN_LINE = csv_line_map("zhongkang_grid.csv")
FULL_LINE = csv_line_map("zhongkang_grid_full.csv")

from collections import Counter

FULL_COUNT = Counter(r["exclusion_reason"] for r in FULL)
N_FINAL = sum(1 for r in FULL if r["final_candidate"] == "True")


def a2_narrow_rows():
    out = []
    for r in A2:
        ha = float(r["ha_deg"])
        dur = float(r["duration_min"])
        out.append([r["season"], r["star"], "%+.2f" % ha,
                    "成立" if abs(ha) < 10.0 else "不成立",
                    "%.0f" % dur, "成立" if dur > 0 else "不成立"])
    return out


def grid_rows(rows, linemap):
    out = []
    for r in sorted(rows, key=lambda x: int(x["year"])):
        out.append([
            "%+d" % int(r["year"]),
            "%+.3f" % float(r["delta_alpha"]),
            "%.4f" % float(r["gamma"]),
            "%.3f" % float(r["gon_mag"]),
            "%+.1f" % float(r["gon_alt"]),
            "%+.1f" % float(r["luo_alt"]),
            r["exclusion_reason"],
            r["exclusion_detail"],
            str(linemap[str(int(r["year"]))]),
        ])
    return out


GRID_HEAD = ["天文年", "Δα(°)", "γ", "食分", "高度(°)", "洛阳高度(°)", "排除理由", "逐条说明", "数据行"]
GRID_WIDTH = [1.1, 1.2, 1.1, 1.2, 1.3, 1.5, 4.0, 4.0, 1.0]


# ---------------------------------------------------------------- 正文
h(1, "附录 A　数据来源、方法与核验")
p("（第 5 轮核验版；对应仓库 main@69e0c06，2026-12-06）")
p("本附录取代 2026-11-22 版《数据来源与可复现性声明》。文中全部天文数值均由 JPL DE441 数值星历"
  "（经 pyswisseph 2.10.3.2 读取）计算；每次运行先执行星历探针，retflag=3697（含 FLG_JPLEPH）、"
  "SELF-CHECK: PASS 后方可出数。本附录只登记物理量、方法、参数与核验结果，不作史学判断。")
p("文中“论文主管线”指 VSOP87D 太阳理论 + DE441 月球 + 一阶光行差的链路；“本仓库管线”指"
  "pyswisseph 读取 DE441 视位置（含光行时与周年光行差）的链路。两条链路的差异在第 A.6 节量化。")

# ---------------- A.1
h(2, "A.1　公共约定")
bullets([
    "**时间系统**：内部一律使用 TT（与 TDB 差 < 2 ms，忽略）；输出 UT 标签时 UT = TT − ΔT。",
    "**历日**：天文纪年（无公元 0 年）＋前推儒略历；BC 2006 = 天文年 −2005。",
    "**ΔT 主模型**：Stephenson–Morrison–Hohenkerk (2016) 长周期尾部 ΔT = −320 + 32.5u²，"
    "u = (y − 1825)/100；对照模型 Espenak–Meeus (2006)。",
    "**参考系**：星表与日月位置以 J2000/ICRS 为基准；岁差 IAU 2006；章动仅用于 UT↔ITRS 定向。",
    "**恒星时**：GAST 用 ERFA gst06a（IAU 2006）计算；**不用** Swiss Ephemeris 的 swe_sidtime0——"
    "后者在 1850–2050 之外启用长时段模型，BC2006 处偏 +88.88 s（第 A.6.3 节）。",
    "**站点**：WGS84 椭球，高度取 0，几何高度（不含折射）；方位角自北起算、向东为正。",
    "**星历自检（硬中止）**：pyswisseph + DE441（FLG_JPLEPH）；若 `retflag & FLG_JPLEPH == 0`，"
    "`src/probe_ephemeris.py` 第 57–58 行执行 `raise SystemExit` 中止；"
    "`src/a3_zhongkang_eclipse.py` 第 126–129 行同样检查并 `raise RuntimeError`，不进入任何计算。"
    "该守卫防止 Swiss Ephemeris 静默退回 Moshier 解析星历。",
])
caption("表 A.1-1　计算口径一览")
table(["项目", "本附录取值"], [
    ["星历", "JPL DE441（de441.eph，2,788,676,624 字节；MD5 4e3b9244…；SHA256 47609648…）"],
    ["读取库", "pyswisseph 2.10.3.2（内核 Swiss Ephemeris 2.10.03）"],
    ["时间", "TT / TDB；UT = TT − ΔT(SMH2016)"],
    ["岁差/章动", "IAU 2006 / IAU 2000A（仅定向用）"],
    ["恒星时", "ERFA gst06a（IAU 2006）"],
    ["站点", "WGS84，海拔 0，几何高度、不含折射"],
    ["数值环境", "Python 3.11.9；numpy 1.26.4；pyerfa 2.0.1.5；Skyfield 1.55（仅 A.5）"],
], widths=[3.0, 13.5], font_size=8.5)

# ---------------- A.2
h(2, "A.2　四仲中星黄昏可见性（BC 2000，洛阳）")
p("星表取 Hipparcos 主星表（ESA 1997）J2000 坐标，自行按线性外推至天文年 −1999；"
  "再按 IAU 2006 岁差归算到该季节时刻。观测地为二里头/洛阳 34.69°N、112.69°E，海拔 0。"
  "季节时刻取太阳视黄经 0°/90°/180°/270° 的首次穿越；黄昏带取太阳几何高度由 −12° 升至 −6° 的时段。"
  "可见性按 Schaefer (1990) 暮光天空亮度与极限星等模型、1 min 采样计算。")
p("**两套判据并排**：窄判据 |HA|<10°（黄昏中点时角）；宽判据为黄昏中点星在地平线上且肉眼可见"
  "（Schaefer 1990 极限星等）。本报告采用宽判据；两套判据结果均不隐藏。")
caption("表 A.2-1　四仲中星两套判据对照（BC 2000，洛阳）")
table(["星名（节气）", "窄判据（|HA|<10°）判定", "宽判据（黄昏中点可见）判定", "采用"], [
    ["春分·日中　星鸟 α Hya", "成立（|HA|=9.07°）", "成立（可见 29.0 min）", "采用宽判据（窄亦成立）"],
    ["夏至·日永　星火 α Sco", "**不成立**（|HA|=19.30°）", "成立（可见 36.0 min）", "采用宽判据（窄不成立，见下）"],
    ["秋分·宵中　星虚 β Aqr", "**不成立**（|HA|=12.95°）", "成立（可见 20.0 min）", "采用宽判据（窄不成立，见下）"],
    ["冬至·日短　星昴 η Tau", "成立（|HA|=8.67°）", "成立（可见 22.0 min）", "采用宽判据（窄亦成立）"],
], widths=[4.6, 4.4, 4.4, 3.0], font_size=8.0)
p("**方法说明**：本报告采用宽判据（黄昏中点可见性）。理由：BC 2000 前后观测条件与今不同，"
  "窄判据 |HA|<10° 并非可见性的必要条件——星火在 |HA|=19.30° 时高度仍 42.2°、可见 36 min；"
  "星虚在 |HA|=12.95° 时高度仍 38.9°、可见 20 min。若强制 |HA|<10°，须把观测时刻从中天附近移开，"
  "反而不符合“黄昏中点”的定义。窄判据的十六组全结果见表 A.2-2。")
p("**判据敏感性（中性陈述）**：窄判据下仅春分星鸟、冬至星昴成立；夏至星火、秋分星虚不成立。"
  "若以窄判据为准，“四仲中星四季各见一星”只能成立 2/4；本报告采用宽判据并在此公开该差异，"
  "不以判据选择修饰结果。")
caption("表 A.2-2　十六组（节气 × 四星）窄/宽判据全结果")
table(["节气", "星", "黄昏中点时角(°)", "窄判据（|HA|<10°）", "可见时长(min)", "宽判据"],
      a2_narrow_rows(), widths=[2.0, 3.6, 3.4, 4.0, 3.2, 2.4], font_size=7.5)
note("数据源：data/a2_fourstars_SE.csv。窄判据仅按 |H|<10° 判定，不叠加可见性；"
     "宽判据 = 黄昏中点星在地平线上且肉眼可见（时长 > 0）。")
p("非当季可见：夏至星虚 19.0 min、秋分星昴 12.0 min；与论文一致。")

# ---------------- A.3
h(2, "A.3　仲康日食：候选矩阵、网格与全时段对照")
h(3, "A.3.1　定义与判据")
bullets([
    "**全球食甚**：月影轴到地心距离 d(t)=|M×S|/|S−M| 的极小，时刻取 TT；γ=d/R_E，R_E=6378.1366 km。",
    "**本地极大**：台站顶心食分在 ±3 h（TT）内的最大值；2 min 网格 + 黄金分割细化。",
    "**食分**：带外 0；全/环食 r☾/r☉；偏食 (r☉+r☾−d)/(2r☉)；视半径 r=asin(R/距离)，"
    "R☉=696000 km、R☾=1737.4 km。",
    "**站点**：哥诺尔德佩 38.2132°N、62.0370°E；洛阳 34.69°N、112.69°E；海拔 0。",
])
caption("表 A.3-1　筛选参数（两套网格共用）")
table(["参数", "取值", "含义"], [
    ["季秋黄经窗口", "178°–212°", "朔时太阳视黄经（当日平春分点）"],
    ["朔时月黄纬上限", "1.6°", "日食必要条件"],
    ["γ 上限", "1.05", "中心食判据"],
    ["Gonur 食分下限", "0.30", "本地极大食分"],
    ["Gonur 高度下限", "0.0°", "须在地平线上"],
    ["洛阳高度上限", "0.0°", "须在地平线下"],
    ["房宿赤经容差", "15°", "|Δα| 容差（near_fang 标记）"],
    ["年步长", "1 天文年", "逐年扫描"],
    ["朔搜索步长", "0.5 d", "变号后二分细化"],
    ["全球食甚步长", "0.01 d", "网格 + 黄金分割"],
    ["站点本地极大步长", "2 min", "网格 + 黄金分割"],
], widths=[3.2, 3.6, 9.2], font_size=8.5)
p("**窗口先验说明**：BC 2100 – BC 1900 是**先验年代约束**（依据夏代早期年代框架设定），"
  "**不是由日食反推得到**。为免循环论证，另设全时段无约束对照（天文年 −2500…−1500），"
  "使用完全相同的判据与参数同步公布；全时段结果及其与先验窗口的关系见 A.3.4 与表 A.3-4。")
pagebreak()
h(3, "A.3.2　五个候选年的复算")
p("表 A.3-2 数据源为 `src/a3_zhongkang_eclipse.py` 的 `run_matrix()`（本仓库 DE441 管线），"
  "不是 grid CSV；五行按矩阵原值重排，时间列逐列对齐；BC1961 与 BC2006 两行已逐列核对，无错位。")
caption("表 A.3-2　五个候选年复算（本仓库管线，DE441）")
table(["候选", "全球食甚 UT", "γ", "类型", "Δα(°)", "Gonur 本地食分", "Gonur 高度(°)", "洛阳高度(°)"],
      [["BC2043", "−2042-10-03 02:01:59.6", "0.18268", "全食", "−13.345", "0.66459", "−13.791", "+27.487"],
       ["BC2019", "−2018-12-06 02:46:59.4", "0.45095", "环食", "+56.346", "0.61112", "−21.007", "+18.093"],
       ["BC1970", "−1969-11-05 05:22:14.7", "0.84679", "全食", "+21.465", "0.32238", "+18.973", "+42.144"],
       ["BC1961", "−1960-10-26 03:59:57.8", "0.52882", "全食", "+11.096", "0.35144", "+2.167", "+44.312"],
       ["BC2006", "−2005-10-14 11:31:07.2", "0.84457", "全食", "−2.001", "0.97176", "+15.206", "−25.074"]],
      widths=[1.6, 3.4, 1.5, 1.5, 1.7, 2.4, 2.4, 2.2], font_size=8.0)
note("与论文主管线相比：本地极大时刻差约 −0.4～−0.8 min、食分差约 ±0.003、高度差约 ±0.2°；"
     "ΔT 无关量（γ、Δα、太阳 J2000 视赤经）一致。差异来自太阳链路（VSOP87D 几何+一阶光行差 vs "
     "DE441+SE 视位置），不是 ΔT；第 A.6.2 节给出 0.0015 食分差的定量归因。")
h(3, "A.3.3　窗口内网格（BC 2100–1900，27 条）")
caption("表 A.3-3　窗口内候选与逐条排除理由（27 条）")
table(GRID_HEAD, grid_rows(WIN, WIN_LINE), widths=GRID_WIDTH, font_size=6.5)
note("`数据行` N（见 grid.csv）为 data/zhongkang_grid.csv 的物理行号（表头为第 1 行）。数值由 CSV 直接生成，"
     "已核对：遗址名统一为 Gonur；年份与高度负号保留（如 −2090 行 Gonur 高度 −51.7°）；无符号错位。")
h(3, "A.3.4　全时段无约束对照（天文年 −2500…−1500，147 条）")
p("本节是 A.3.1 所述先验窗口的**无约束对照**：判据与参数完全相同，仅撤除年代先验。"
  "表 A.3-4 中天文年 -2463 亦为 accepted；撤除年代先验后，它同样通过全部判据（见下注）。")
p("全时段取 −2500…−1500，覆盖夏商周断代主要争议区间；更早时段星历与 ΔT 精度下降，故不再外推。")
caption("表 A.3-4　全时段候选与逐条排除理由（147 条）")
table(GRID_HEAD, grid_rows(FULL, FULL_LINE), widths=GRID_WIDTH, font_size=6.0)
note("撤除年代先验后，-2463 亦通过全部判据。本文的“唯一”限定于夏代早期年代框架，"
     "该框架为独立考古学先验，不由此日食反推。")
p("**口径澄清**：按本表 `accepted` 定义，-2463 通过的是物理与站点条件；若叠加房宿容差 "
  "|Δα|≤15°，-2463 不满足（Δα=+27.1°）。此时窗口外通过全部判据者为 -2108、-2239、-1857、"
  "-1763、-1588（均 accepted 且 near_fang=True）；它们均落在 BC2100–1900 之外，故不进入本文候选。")
p("**限定后的结论**：在夏代早期年代框架（BC2100–1900）约束下，147 条候选中仅 -2005 一条通过全部判据。")
note("排除理由取值限定：no_eclipse（无食）/ below_horizon（地平线下，含洛阳未在地平线下）/ "
     "mag_below_threshold（食分低于 0.30）/ season_mismatch（非季秋；本表已先按季秋预筛，故为 0 条）/ "
     "accepted（物理与站点条件通过）。accepted 仅表示物理条件；最终候选还须 near_fang 且落在先验窗口内。"
     "表中 `数据行` N（见 grid_full.csv）为 data/zhongkang_grid_full.csv 的物理行号（表头为第 1 行）；"
     "遗址名统一为 Gonur；年份负号（如 −1941）与高度负号（如 −2090 行 −51.7°）均保留。")

# ---------------- A.4
h(2, "A.4　黄经/赤经口径（184.2° 与 237.703°）")
p("BC2006-10-14 全球食甚（TT JD 989018.528193）同一时刻的五项量如下。")
caption("表 A.4-1　坐标口径诊断（同一 TT 时刻）")
table(["量", "值"], [
    ["lon_tropical_ofdate（太阳视黄经，当日平春分点）", "184.5338°"],
    ["lon_j2000（太阳视黄经，J2000 黄道）", "239.9933°"],
    ["ra_ofdate（太阳视赤经，当日真赤道，含章动）", "184.1458°"],
    ["ra_j2000（太阳视赤经，J2000 平赤道）", "237.7120°"],
    ["ΔT（SMH2016 / EM2006）", "47334.300 / 46778.702 s"],
], widths=[11.0, 5.5], font_size=8.5)
p("**结论**：表 1 的 184.2° 对应 ra_ofdate（本程序 184.146°，差 +0.054°）；表 A1 的 237.703° 对应 "
  "ra_j2000（本程序 237.712°，差 −0.009°）。两者相差 −53.57°，是 BC2006 处约 4000 年的**岁差量**，"
  "不是算错。太阳视黄经 184.534° 与 184.2° 只差 0.39°，但不是同一个量，不得混用。")
p("建议表头：表 1 用“太阳视赤经（BC2006，of-date，当日真赤道，含岁差）”；表 A1 用"
  "“太阳视赤经（J2000 平赤道）”。换算：α_ofdate ≈ α_J2000 − 53.57°（仅本历元近似）。")

# ---------------- A.5
h(2, "A.5　几何变换一致性核验")
p("**本节位置数据源自单一星历（DE441 via pyswisseph），星历层独立对照待补。**"
  "Skyfield 只负责光行时、站心、地平坐标与食分几何；它不提供另一套星历。")
p("NASA Five Millennium Canon（Espenak & Meeus 2006）覆盖天文年 −1999 至 +3000；本文五个候选"
  "（−2042…−2005）全部早于该下限，**无任何目录条目可抄**。")
p("第三列用 Kumar (2026) 的 DE441 长基线目录：Anish Kumar, A Validated 30,000-Year Solar Eclipse "
  "Catalog: Foundations for Statistical Eclipse Identification In Archaeoastronomy, Zenodo Dataset v1, "
  "2026-03-17, DOI 10.5281/zenodo.19066334（companion preprint DOI 10.5281/zenodo.19318999；访问 2026-12-06）。"
  "目录条目 Cat# 25783：−2005 OCT 15、TD 00:40:01、ΔT=46778 s、γ=+0.8446、Mag=1.0297。"
  "该目录为预印本/数据集，未经同行评议；与本文同出 DE441，其一致只校核数值管线，不校核星历本身。")
caption("表 A.5-1　BC 2006-10-14 日食几何一致性对照")
table(["来源", "全球食甚 TD（TT）", "UT 标签", "γ", "Gonur 本地食分", "Gonur 高度(°)", "洛阳高度(°)"],
      [["本仓库（swisseph + DE441）", "−2005-10-15 00:40:01.2", "−2005-10-14 11:31:07.2", "0.84457", "0.97176", "+15.206", "−25.074"],
       ["Skyfield（DE441）", "−2005-10-15 00:40:01.5", "−2005-10-14 11:31:07.2", "0.844567", "0.971660", "+15.236", "−25.052"],
       ["NASA Five Millennium Canon", "无条目（下限 −1999）", "—", "—", "—", "—", "—"],
       ["Kumar 2026（Cat# 25783）", "−2005-10-15 00:40:01", "—", "0.8446", "1.0297*", "—", "—"]],
      widths=[4.0, 3.0, 3.0, 1.5, 2.2, 1.8, 1.7], font_size=7.5)
caption("表 A.5-2　差值（以本仓库为基准）")
table(["对比", "食甚时刻差", "γ 差", "Gonur 食分差", "Gonur 高度差"], [
    ["Skyfield − 本仓库", "+0.30 s", "+0.000001", "−0.000098", "+0.030°"],
    ["Kumar − 本仓库", "−0.20 s（TD）", "+0.0000", "口径不同，不可直接相减", "—"],
], widths=[4.0, 3.2, 3.0, 4.0, 2.3], font_size=8.0)
note("* Kumar 的 Mag 为食甚最大食分口径，与本表 Gonur 本地食分不可直接比较。"
     "SE-bridge 模式：DE441 位置经 pyswisseph 采样、Skyfield 完成几何；提供 DE441 BSP 时脚本可走"
     "完全 BSP 路径。de421/de440s 的覆盖范围分别约 1899–2053、1849–2150，均不含 BC2005；"
     "de406/de441 全 BSP 本机不可得，故本节不能做星历层独立验证。")

# ---------------- A.6
h(2, "A.6　第 5 轮三项核验")
h(3, "A.6.1　final_candidate 计数（C-1）")
caption("表 A.6-1　全时段 147 条的排除理由分布")
table(["指标", "条数"], [
    ["全时段候选总数", str(len(FULL))],
    ["final_candidate=True", str(N_FINAL)],
    ["exclusion_reason=accepted", str(FULL_COUNT.get("accepted", 0))],
    ["exclusion_reason=no_eclipse", str(FULL_COUNT.get("no_eclipse", 0))],
    ["exclusion_reason=below_horizon", str(FULL_COUNT.get("below_horizon", 0))],
    ["exclusion_reason=mag_below_threshold", str(FULL_COUNT.get("mag_below_threshold", 0))],
    ["exclusion_reason=season_mismatch", str(FULL_COUNT.get("season_mismatch", 0))],
], widths=[9.5, 3.0], font_size=9.0)
p("在夏代早期年代框架（BC2100–1900）约束下，147 条候选中仅 -2005 一条通过全部判据。"
  "其 Δα=−2.001°、Gonur 本地食分 0.97176、Gonur 高度 +15.206°、洛阳高度 −25.074°。"
  "撤除该框架后，-2463 亦通过全部判据（见 A.3.4）。")
h(3, "A.6.2　ΔT 敏感性（C-2）")
caption("表 A.6-2　仅改 ΔT 的三组结果（Gonur 本地极大）")
table(["组", "ΔT(s)", "Gonur 食甚 UT", "Gonur 食分", "Gonur 高度(°)", "洛阳高度(°)", "时刻差(s)", "食分差"],
      [["A", "47334.300", "−2005-10-14 12:23:21.5", "0.97176", "+15.206", "−25.074", "0", "0"],
       ["B", "46778.702", "−2005-10-14 12:24:34.5", "0.97671", "+13.204", "−26.616", "+73.1", "+0.00495"],
       ["C", "47334.2996", "−2005-10-14 12:23:21.5", "0.97176", "+15.206", "−25.074", "0", "0"]],
      widths=[1.2, 2.2, 3.6, 1.8, 2.0, 2.0, 1.8, 1.7], font_size=7.5)
p("C 组为论文主管线实际所用 ΔT（a3_release/output/a3_results.csv 的 dt_s = 47334.299625 s），"
  "与 A 组仅差 0.0004 s，故结果相同。三组都不能复现论文的 0.9703。")
caption("表 A.6-3　0.9703 的归因（同站心、同月球视矢量，仅换太阳口径）")
table(["时刻", "太阳口径", "Gonur 食分", "与论文 0.970288 之差"], [
    ["A 组本地极大 TT 989018.564071", "SE 视太阳", "0.971735", "+0.00145"],
    ["A 组本地极大 TT 989018.564071", "VSOP87D 太阳", "0.969036", "−0.00125"],
    ["论文本地极大 TT 989018.564528", "SE 视太阳", "0.970439", "+0.00015"],
    ["论文本地极大 TT 989018.564528", "VSOP87D 太阳", "0.970284", "−0.000004"],
], widths=[6.2, 3.0, 2.4, 3.4], font_size=8.0)
p("结论：0.9703 对应论文主管线（VSOP87D 太阳 + 一阶光行差）在其自身本地极大时刻的结果；"
  "与 SE 视位置链路的 0.97176 相差 0.0015，来源是太阳方向差 20.33″ 及由此引起的本地极大时刻差约 39 s，"
  "不是 ΔT。该差值源于太阳理论（VSOP87D vs DE441）视位置差，与 ΔT 无关；"
  "ΔT 两值（EM2006/SMH2016，差 556 s）对食分影响 < 0.005（B 组 0.97671 vs A 组 0.97176，Δ=+0.00495）。")
h(3, "A.6.3　GMST 三方对比（C-3）")
caption("表 A.6-4　BC2006-10-14 的 GMST/GAST（两种 UT 时刻）")
table(["UT", "swe.sidtime0（GAST）", "ERFA gst06a（GAST）", "ERFA gmst06 / astropy（GMST）"],
      [["00:00", "00:20:22.701", "00:18:53.824", "00:18:44.317"],
       ["12:00", "12:22:20.976", "12:20:52.097", "12:20:42.595"]],
      widths=[2.2, 4.3, 4.3, 5.2], font_size=8.5)
p("差值：swe − ERFA GAST = +88.88 s（+0.3703°）；swe − astropy GMST = +98.38 s，其中 9.50 s 是"
  "GAST−GMST 分点差；astropy GMST 与 ERFA gmst06 一致到 0.001 s 以内。")
p("根因：Swiss Ephemeris 在 1850–2050 之外自动启用 sidtime_long_term()（Simon et al. 1994 平均地球"
  "+ SE 岁差），只保证 2003 年附近与 IERS 2010 一致；BC2006 偏 +88.88 s，BC3001 偏 +113.57 s。"
  "这是 SE 长时段模型误差，不是 UT/TT 参数错误；pyswisseph 2.10.3.2 未暴露 SIDT 模型切换接口。"
  "本仓库 a2/a3 已改用 ERFA gst06a。")
caption("表 A.6-5　同口径错误是否进入其他调用")
table(["调用", "本仓库是否使用", "结论"], [
    ["swe.calc", "是（取日月位置）", "传 TT，正确；不经过 sidtime0"],
    ["swe.calc_ut", "否", "若使用须传 UT；未调用"],
    ["swe.sidtime0", "原 a2/a3 使用，已移除", "现全部改用 erfa.gst06a；全库无残留"],
    ["swe_houses", "否", "若使用须传 UT；未调用"],
    ["swe_rise_trans", "否", "若使用须传 UT；未调用"],
    ["swe_solcross", "否", "swe_solcross 传 TT、swe_solcross_ut 传 UT；未调用"],
], widths=[3.5, 4.5, 8.5], font_size=8.0)
p("三项汇总：final_candidate = 1；能复现 0.9703 的 ΔT 口径 = 无（0.9703 为 VSOP87D 太阳链路）；"
  "GMST 三方差的量级 = +88.88 s（+0.370°），ERFA 与 astropy 一致到 <0.001 s。")

# ---------------- A.7
h(2, "A.7　复现方式与依赖")
p("仓库：workbuddy_handoff（main@69e0c06）。依赖锁定见 requirements.txt。")
bullets([
    "星历：下载 de441.eph 并置于 EPHE_PATH（默认 D:/ephe），先运行 python src/probe_ephemeris.py。",
    "A.2：python src/a2_fourstars_visibility.py。",
    "A.3：python src/a3_zhongkang_eclipse.py（矩阵 + 窗口 + 全时段两轮网格，约 8–15 分钟）。",
    "A.4：python src/a4_diag_coords.py。",
    "A.5：python src/a5_skyfield_crosscheck.py（需 Skyfield；BSP 可选）。",
    "C-2：python src/c2_deltat_sensitivity.py。",
])
caption("表 A.7-1　依赖与用途")
table(["依赖", "版本", "用途", "首次使用"], [
    ["pyswisseph", "2.10.3.2", "读取 DE441、日月位置", "a2/a3/a4/c2"],
    ["numpy", "1.26.4", "数值运算", "全部脚本"],
    ["pyerfa", "2.0.1.5", "IAU 2006 恒星时/岁差/章动", "a2 lst_deg、a3 site_vector、c2"],
    ["skyfield", "1.55", "光行时/站心/食分几何核验", "a5"],
    ["jplephem", "2.24", "Skyfield 读取 BSP（可选）", "a5 BSP 模式"],
    ["astropy", "8.0.3", "仅 C-3 三方 GMST 复核（非运行依赖）", "docs/核验_GMST三方对比.md"],
], widths=[3.0, 2.8, 6.5, 4.2], font_size=8.5)
p("全部脚本输出与运行日志见 run_log.txt；CSV 数据见 data/ 目录（a2_fourstars_SE.csv、"
  "zhongkang_grid.csv、zhongkang_grid_full.csv）。")

# ---------------- A.8
h(2, "A.8　参考文献（GB/T 7714—2015）")
refs = [
    "[1] BRETAGNON P, FRANCOU G. Planetary theories in rectangular and spherical variables: VSOP87 solutions[J]. Astronomy and Astrophysics, 1988, 202: 309-315.",
    "[2] ESA. The Hipparcos and Tycho catalogues[R]. ESA SP-1200. Noordwijk: European Space Agency, 1997.",
    "[3] ESPENAK F, MEEUS J. Five millennium canon of solar eclipses: −1999 to +3000[R]. NASA/TP-2006-214141. Greenbelt: NASA Goddard Space Flight Center, 2006.",
    "[4] KUMAR A. A validated 30,000-year solar eclipse catalog: foundations for statistical eclipse identification in archaeoastronomy[DS/OL]. Zenodo, 2026. DOI: 10.5281/zenodo.19066334. 访问日期: 2026-12-06.",
    "[5] PARK R S, FOLKNER W M, WILLIAMS J G, et al. The JPL planetary and lunar ephemerides DE440 and DE441[J]. The Astronomical Journal, 2021, 161(3): 105.",
    "[6] STEPHENSON F R, MORRISON L V, HOHENKERK C Y. Measurement of the Earth's rotation: 720 BC to AD 2015[J]. Proceedings of the Royal Society A, 2016, 472(2196): 20160404.",
    "[7] MORRISON L V, STEPHENSON F R. Historical values of the Earth's clock error ΔT and the calculation of eclipses[J]. Journal for the History of Astronomy, 2004, 35: 327-336.",
    "[8] SCHAEFER B E. Telescopic limiting magnitudes[J]. Publications of the Astronomical Society of the Pacific, 1990, 102: 212-225.",
    "[9] ASTRODIENST AG. Swiss Ephemeris 2.10.03[CP/OL]. https://www.astro.com/swisseph/, 2023.",
    "[10] RHODES B. Skyfield: Python library for astronomical computations, version 1.55[CP/OL]. https://rhodesmill.org/skyfield/, 2026.",
]
for r in refs:
    p(r)

# ---------------------------------------------------------------- 渲染 Markdown
def md_escape(s):
    return str(s).replace("|", "\\|")


def render_md():
    out = []
    for b in BLOCKS:
        kind = b[0]
        if kind == "h":
            out.append("#" * b[1] + " " + b[2])
            out.append("")
        elif kind == "p":
            out.append(b[1])
            out.append("")
        elif kind == "ul":
            out.extend("- " + x for x in b[1])
            out.append("")
        elif kind == "cap":
            out.append("**" + b[1] + "**")
            out.append("")
        elif kind == "note":
            out.append("> " + b[1].replace("\n", " "))
            out.append("")
        elif kind == "table":
            headers, rows = b[1], b[2]
            out.append("| " + " | ".join(md_escape(x) for x in headers) + " |")
            out.append("|" + "|".join(["---"] * len(headers)) + "|")
            for row in rows:
                out.append("| " + " | ".join(md_escape(x) for x in row) + " |")
            out.append("")
        elif kind == "pb":
            out.append("---")
            out.append("")
    MD_PATH.write_text("\n".join(out), encoding="utf-8")


# ---------------------------------------------------------------- 渲染 DOCX
def render_docx():
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(2)

    for name, size, color in (("Heading 1", 16, "000000"), ("Heading 2", 13, "000000"),
                              ("Heading 3", 11, "000000")):
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(color)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        st.paragraph_format.space_before = Pt(10)
        st.paragraph_format.space_after = Pt(4)

    def add_run(par, text, size=10.5, bold=False, east="宋体"):
        r = par.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), east)
        return r

    def add_rich(par, text, size=10.5, east="宋体"):
        """解析 **加粗** 与 `代码` 标记后写入段落。"""
        bold = code = False
        for seg in re.split(r"(\*\*|`)", str(text)):
            if seg == "**":
                bold = not bold
                continue
            if seg == "`":
                code = not code
                continue
            if not seg:
                continue
            r = add_run(par, seg, size=size, bold=bold, east=east)
            if code:
                r.font.name = "Courier New"

    def shade(cell, color="D9E2F3"):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), color)
        tcPr.append(shd)

    def repeat_header(row):
        trPr = row._tr.get_or_add_trPr()
        tblHeader = OxmlElement("w:tblHeader")
        tblHeader.set(qn("w:val"), "true")
        trPr.append(tblHeader)

    def add_table(headers, rows, widths, font_size):
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        hdr = t.rows[0]
        repeat_header(hdr)

        def numlike(s):
            s = str(s)
            return bool(re.match(r"^[−+\-]?\d", s)) or s in ("—", "")

        numcols = [all(numlike(r[i]) for r in rows) for i in range(len(headers))] if rows else [False] * len(headers)
        for i, text in enumerate(headers):
            cell = hdr.cells[i]
            cell.text = ""
            par = cell.paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_run(par, text, size=font_size, bold=True)
            shade(cell)
        for row in rows:
            cells = t.add_row().cells
            for i, text in enumerate(row):
                cells[i].text = ""
                par = cells[i].paragraphs[0]
                par.paragraph_format.line_spacing = 1.0
                par.paragraph_format.space_after = Pt(0)
                par.alignment = (WD_ALIGN_PARAGRAPH.RIGHT if numcols[i]
                                 else WD_ALIGN_PARAGRAPH.LEFT)
                add_rich(par, str(text), size=font_size)
        # 禁止单行跨页；小表整表保持在同一页
        for row in t.rows:
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
        if len(rows) <= 8:
            for row in t.rows[:-1]:
                for cell in row.cells:
                    for par in cell.paragraphs:
                        par.paragraph_format.keep_with_next = True
        if widths:
            for i, w in enumerate(widths):
                t.columns[i].width = Cm(w)
                for cell in t.columns[i].cells:
                    cell.width = Cm(w)
            tblPr = t._tbl.tblPr
            layout = OxmlElement("w:tblLayout")
            layout.set(qn("w:type"), "fixed")
            tblPr.append(layout)
        doc.add_paragraph()

    for b in BLOCKS:
        kind = b[0]
        if kind == "h":
            doc.add_heading(b[2], level=b[1])
        elif kind == "p":
            par = doc.add_paragraph()
            par.paragraph_format.first_line_indent = Pt(21)
            add_rich(par, b[1])
        elif kind == "ul":
            for item in b[1]:
                par = doc.add_paragraph(style="List Bullet")
                par.paragraph_format.line_spacing = 1.3
                add_rich(par, item)
        elif kind == "cap":
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_before = Pt(6)
            par.paragraph_format.keep_with_next = True
            add_run(par, b[1], size=9, bold=True, east="黑体")
        elif kind == "note":
            par = doc.add_paragraph()
            add_run(par, "注：" + b[1], size=8.5)
        elif kind == "table":
            add_table(b[1], b[2], b[3], b[4])
        elif kind == "pb":
            doc.add_page_break()

    # 页脚页码
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    fldChar1 = OxmlElement("w:fldChar"); fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText"); instrText.set(qn("xml:space"), "preserve"); instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar"); fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2)

    doc.save(str(DOCX_PATH))


if __name__ == "__main__":
    render_md()
    render_docx()
    print("written:", MD_PATH)
    print("written:", DOCX_PATH)

