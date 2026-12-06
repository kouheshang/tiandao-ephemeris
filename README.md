# 《天道裁决》星历回推 · 核心代码与复现包

> **TianDao Adjudication — Ephemeris Back-Calculation Verification Code**
>
> 本仓库是《天道裁决：夏朝都城及广域实证推演》预印本附录 A 的**核心回推代码、数据与复现说明**。
> 论文暂不发布，本仓库**只包含代码、数据、README 与附录方法说明**，不包含论文正文、图片或评审材料。
> 仓库内全部结论均为**可检验的工作假说**，引用时请保留作者的限定条件与不确定性说明。

---

## 0. 口径声明（重要，引用前必读）

> **论文主管线口径**与**本仓库程序输出**是两条不同的计算链路，数值有系统差，**不是算错**：
>
> - 论文主管线：VSOP87D 太阳几何位置 + DE441 月球几何位置 + 一阶周年光行差（附录 A）。
> - 本仓库程序：pyswisseph 读取 DE441 的**视位置**（含光行时、周年光行差）。
>
> 同一场 BC 2006 日食：
>
> | 量 | 论文主管线口径 | 本仓库程序输出 |
> |---|---:|---:|
> | γ | 0.8456 | 0.84457 |
> | 哥诺尔德佩本地食分 | 0.9703 | 0.9726 |
> | 太阳真高度 | +15.08° | +14.89° |
> | 方位（N→E） | 255.24° | 255.41° |
>
> 下文第 1 节"核心结论"引用的是**论文主管线口径**；第 5 节"复现结果摘要"同时列出两者。
> 单独截图引用时请保留本声明，避免把论文值误当成本程序的输出值。

---

## 1. 项目背景

论文的核心论证依赖两个可以纯数理复算的天文事实（附录 A.2、A.3）：

1. **四仲中星**（《尧典》"日中星鸟，以殷仲春……"）：把二十八宿距星
   星鸟（Alphard，HIP 46390）、星火（Antares，HIP 80763）、
   星虚（Sadalsuud，HIP 106278）、星昴（Alcyone，HIP 17702）
   的 Hipparcos 坐标反推到 BC 2000（天文年 −1999），在二分二至的黄昏带
   （太阳几何高度 −6° 至 −12°）检验其可见性。
2. **仲康日食**（《胤征》"季秋月朔，辰弗集于房"）：对断代工程四候选年份
   （BC 2043/2019/1970/1961）与本研究候选（BC 2006）逐一回推全球食甚、
   食分、太阳 J2000 视赤经及站点（哥诺尔德佩 / 洛阳）观测条件。

本仓库即这两项回推的**独立、可逐行复算的实现**，并与论文附录 A 公布值自动比对。

### 论文核心结论（工作假说；以下数值均为**论文主管线口径**）

- **四仲中星**：在 BC 2000 的 IAU 2006 岁差坐标下，四颗距星在各自节气的黄昏带中点
  时角为 **+9.1°、+19.3°、+12.9°、−8.7°**（其余三个非当季星 |HA| 均 > 57°），
  可见时长 **20–36 分钟**。即在本文坐标、岁差、黄昏与 Schaefer (1990) 判据下，
  四星构成稳定的"昏见南中"判据；该判据是对"中原中心论"的物理约束式质疑。
- **仲康日食**：**BC 2006-10-14** 为全食（γ = 0.8456）。哥诺尔德佩位于食带内，
  本地食分 **0.9703**、太阳真高度 **+15.08°**、方位 **255.24°（N→E）**，呈"带食而落"；
  同刻洛阳高度 **−25.2°**（地平线下，不可见）。太阳 J2000 视赤经 **237.712°**，
  与房宿一 π Sco 的偏差 **Δα = −2.00°**，即太阳尚差约 2° 未入房宿，
  与"辰弗集于房"（合朔未落进房宿）的字面相符。在本文判据下，五候选中仅此一场满足。
- **广域推演**：哥诺尔德佩（早夏）与二里头（晚夏）在**天文定向**与**权力空间语法**上
  呈现同构；《禹贡》五服可读作以哥诺尔德佩为圆心的**职事网络拓扑**，
  而非"五百里"的几何实测。夏文化应被理解为跨区域的广域王权网络。

> 以上仅为代码所服务的论文结论摘要；完整的论证、限定与不确定性见论文附录 A
> 与 `docs/附录A_方法与口径.md`。

---

## 2. 环境依赖

| 组件 | 版本（实测） | 说明 |
|---|---|---|
| Python | 3.11.9 | 3.10+ 可用；3.13 可能无 pyswisseph 预编译轮子 |
| pyswisseph | 2.10.3.2 | 内核 Swiss Ephemeris 2.10.03 |
| pyerfa | 2.0.1.5 | ERFA/SOFA（IAU 2006 恒星时/岁差/章动） |
| numpy | 1.26.4 | 与 2.4.6 **分别实测，输出 CSV 逐字节一致**；1.26.4 支持 Python ≤ 3.12，3.13 请用 numpy 2.x |
| skyfield | 1.55 | 仅 `src/a5_skyfield_crosscheck.py` 需要（可选） |
| 依赖锁定 | `requirements.txt` | 固定 `pyswisseph==2.10.3.2`、`pyerfa==2.0.1.5`、`numpy==1.26.4`、`skyfield==1.55` |
| 星历 | JPL **DE441**（`de441.eph`，2,788,676,624 字节） | 不随仓库分发，见第 3 节 |

安装：

```bash
python -m pip install -r requirements.txt
```

> **Windows 注意**：PATH 里的 `python` 可能是 Windows Store 占位符（`python --version` 会失败）。
> 请使用完整路径或自建 venv，例如本机实测可用解释器为
> `D:\回推工具\py311\python.exe`。

> **依赖版本一致性（已实测）**：numpy **1.26.4** 与 **2.4.6** 分别跑过三脚本，
> `data/` 下两份 CSV 输出**逐字节相同**；`run_log.txt` 由 numpy 1.26.4 生成。
> 因此云主机（1.26.4）与本机（2.4.6）不会产生数值分叉。

---

## 3. 星历文件（DE441，必须）

本项目的月球位置**全部来自 JPL DE441 数值星历**，不使用任何简化解析月球理论。

- 文件：`de441.eph`（JPL 原始二进制，文件头 `JPL Planetary Ephemeris DE441/LE441`），
  大小 **2,788,676,624 字节**，覆盖 JED −3100015.5（前 13200 年）至 8000016.5（公元 17191 年）。

**官方获取（JPL 直链）**：

```
https://ssd.jpl.nasa.gov/ftp/eph/planets/Linux/de441/linux_m13000p17000.441
```

下载后**重命名为 `de441.eph`**（JPL 原文件名 `linux_m13000p17000.441`）。该链接与说明见
Astrodienst Swiss Ephemeris 的 JPL 文件页（<https://www.astro.com/swisseph-download/jplfiles/>）。
备用镜像（第三方）：<https://ephe.scryr.io/jpl/>。

**校验值（务必先核对再运行）**：

| 算法 | 值 | 来源 |
|---|---|---|
| 字节数 | `2,788,676,624` | 本仓库实测 |
| **MD5** | `4e3b924463d17b68ec9c4a18240300cd` | 与 Astrodienst 官方清单一致（本仓库实测相同） |
| **SHA-256** | `476096486def4e41bfceb29aa27f50784da0bce318902bcf7b88caad058cd4da` | 本仓库实测（便于逐字节确认） |

校验命令：

```powershell
# Windows
Get-FileHash D:\ephe\de441.eph -Algorithm MD5
Get-FileHash D:\ephe\de441.eph -Algorithm SHA256
```

```bash
# Linux / macOS
md5sum de441.eph
sha256sum de441.eph
```

> 若你从 JPL 下载，请以 MD5 `4e3b92…` 为准；SHA-256 用于确认与本次 `run_log.txt`
> 使用的副本逐字节相同。JPL 同时提供 SPICE **BSP** 版本
> （`de441_part-1.bsp` / `de441_part-2.bsp`），格式不同，本仓库脚本**只读取 `.eph`**。

### 放置位置与环境变量

推荐纯 ASCII 路径，通过环境变量 `EPHE_PATH` 指定（未设置时回退 `D:/ephe`）：

```powershell
# Windows PowerShell
$env:EPHE_PATH = "D:/ephe"
```

```bash
# Linux / macOS
export EPHE_PATH=/data/ephe
```

脚本内对应：

```python
EPHE_PATH = os.environ.get("EPHE_PATH", "D:/ephe")   # 星历目录
JPL_FILE  = os.environ.get("A3_JPL_FILE", "de441.eph")
```

可用复制，也可用硬链接节省空间（同一磁盘分区）：

```powershell
New-Item -ItemType HardLink -Path D:\ephe\de441.eph -Target <de441.eph 原路径>
```

### ⚠ 关键：必须确认真的加载了 DE441

Swiss Ephemeris 的 `set_jpl_file()` **失败时不会报错**，而是静默退回内置的
Moshier 解析星历（retflag 由 `FLG_JPLEPH=1` 变成 `FLG_MOSEPH=4`）。
最常见的触发原因是**星历路径含中文**（C 库按 ANSI 打开失败）。本项目曾因此出现
BC 2006 日食时刻约 12 分钟的系统性偏差，而控制台没有任何警告。

因此：

1. **星历目录必须是纯 ASCII 路径**（本仓库用 `D:/ephe`）；
2. 运行任何脚本前先跑 `src/probe_ephemeris.py`，必须看到
   `retflag` 含 `FLG_JPLEPH` 且 `SELF-CHECK: PASS`；
3. 三个脚本内部也各自带同一探针（固定 JD_TT 989018.528193 的月球位置比对），
   不一致会抛异常而不是给出错误结果。

实测探针输出（2026-12-05，本机）：

```
retflag   : 3697   FLG_JPLEPH = 1   -> JPLEPH used: True
file used : ('D:/ephe\\de441.eph', 0.0, 0.0, 0)
Moon geometric J2000 @ JD_TT 989018.528193
  RA  = 237.8285996004 deg
  Dec = -19.7322801443 deg
  dist= 0.002408988189 AU
SELF-CHECK: PASS  (DE441 loaded, no Moshier fallback)
```

---

## 4. 目录结构

```text
.
├── README.md
├── LICENSE
├── THIRD_PARTY_NOTICES.md       # 第三方组件与许可（pyswisseph/AGPL、DE441、VSOP87、Hipparcos）
├── .gitignore
├── requirements.txt             # 依赖锁定（pyswisseph / numpy）
├── run_log.txt                  # 最终交叉核验日志（本机实测）
├── src/
│   ├── probe_ephemeris.py       # 星历加载探针（先跑）
│   ├── a2_fourstars_visibility.py   # 回推一：四仲中星黄昏可见性
│   ├── a3_zhongkang_eclipse.py      # 回推二：仲康日食矩阵 + 双网格穷举
│   ├── a4_diag_coords.py            # 黄经/赤经口径诊断（of-date vs J2000）
│   └── a5_skyfield_crosscheck.py    # 独立实现对照（Skyfield / NASA/Kumar）
├── data/
│   ├── a2_fourstars_SE.csv      # A.2 结果（16 行 = 4 节气 × 4 星）
│   ├── zhongkang_grid.csv       # A.3 窗口内网格（BC 2100–1900，27 条）
│   └── zhongkang_grid_full.csv  # A.3 全时段对照（−2500…−1500，147 条）
└── docs/
    ├── 附录A_方法与口径.md       # A.2/A.3 的方法规格、参数表与两张网格表
    └── 坐标口径说明.md           # 表 1（of-date）与表 A1（J2000）的换算说明
```

---

## 5. 快速开始（复现）

在仓库根目录执行：

```powershell
# 0) 指定星历目录（Linux/macOS 用 export EPHE_PATH=/path/to/ephe）
$env:EPHE_PATH = "D:/ephe"        # 目录内需有 de441.eph；不设置时回退 D:/ephe

# 1) 安装依赖
python -m pip install -r requirements.txt

# 2) 星历自检（必须先 PASS）
python src/probe_ephemeris.py

# 3) 回推一：四仲中星（约 2–5 秒）
python src/a2_fourstars_visibility.py

# 4) 回推二：仲康日食（矩阵约 1–2 分钟；窗口内 + 全时段两轮网格，约 8–15 分钟）
python src/a3_zhongkang_eclipse.py

# 5) 黄经/赤经口径诊断（约 2 秒）
python src/a4_diag_coords.py

# 6) 独立实现对照（需 Skyfield + DE441 BSP；见脚本说明）
python src/a5_skyfield_crosscheck.py
```

- 三个脚本都会读取环境变量 `EPHE_PATH`（星历目录）与可选的 `A3_JPL_FILE`（默认 `de441.eph`），未设置时回退 `D:/ephe`。
- 输出 CSV 写入 `data/`（脚本检测到 `data/` 目录时自动写入）。
- 无参运行即可；环境不同请修改 `src/*.py` 顶部的 `EPHE_PATH` / `JPL_FILE`。
- `run_log.txt` 为 2026-12-05 在 Windows 10 + Python 3.11.9 下的完整运行日志，
  三个脚本均正常结束、无异常。

### 复现结果摘要（与论文 A.2/A.3 对比）

**A.2 四仲中星**（BC 2000，洛阳）：

| 节气 | 当季星 | 可见时长 (min) | 论文 | 黄昏中点时角 (°) | 论文 |
|---|---|---|---:|---:|---:|
| 春分 | 星鸟 | **29.0** | 29.0 | **+9.07** | +9.07 |
| 夏至 | 星火 | **36.0** | 36.0 | **+19.30** | +19.30 |
| 秋分 | 星虚 | **20.0** | 20.0 | **+12.95** | +12.95 |
| 冬至 | 星昴 | **22.0** | 22.0 | **−8.67** | −8.68 |

另：夏至星虚 19.0 min、秋分星昴 12.0 min（非当季可见），与论文一致。

**A.3 仲康日食**（BC 2006，主管线 DE441 口径）：

| 量 | 本程序 | 论文 |
|---|---:|---:|
| 全球食甚 UT | 11:31:07.2 | 11:31:41.6 |
| 太阳 J2000 视赤经 | 237.7116° | 237.7117° |
| Δα = α☉ − α(π Sco) | −2.001° | −2.00° |
| 哥诺尔德佩本地极大 UT | 12:23:21.5 | 12:24:00.9 |
| 哥诺尔德佩本地食分 | 0.9718 | 0.9703 |
| 哥诺尔德佩真高度 | +15.21° | +15.08° |
| 哥诺尔德佩方位（N→E） | 255.13° | 255.24° |
| 同刻洛阳高度 | −25.07° | −25.17° |

> **偏差说明**：本仓库用 pyswisseph 读取 DE441 的**视位置**（含光行时/周年光行差），
> 论文主管线用 VSOP87D（太阳）+ DE441（月球）几何位置加一阶光行差，两链路在
> 太阳方向上有约 20″ 的系统差，因此本地极大时刻差约 0.7 分钟、食分差约 0.002、
> 高度差约 0.1°。**ΔT 无关量（太阳 J2000 视赤经、Δα、γ、食分符号、高度符号）全部一致**；
> 结论（哥诺尔德佩可见深偏食、洛阳地平线下、太阳未入房宿）不变。

> **表 1 / 表 A1 的坐标口径**：论文表 1 的 184.2° 是 **of-date 视赤经**，附录表 A1 的 237.703°
> 是 **J2000 视赤经**，两者相差约 53.57°（岁差），不是算错。诊断与换算见
> [`docs/坐标口径说明.md`](docs/坐标口径说明.md)。

> **窗口先验说明**：BC 2100 – BC 1900 是**先验年代约束**（依据夏代早期年代框架设定），
> **不是由日食反推得到**；全时段结果作为**无约束对照**同步公布。
> 主表（窗口内，27 条）见 `data/zhongkang_grid.csv`；对照表（天文年 −2500…−1500，147 条）
> 见 `data/zhongkang_grid_full.csv`。两表使用**完全相同的判据与参数**，每行均带 `exclusion_reason`：
> `no_eclipse` / `below_horizon` / `mag_below_threshold` / `season_mismatch` / `accepted`。
> `accepted` 只表示物理与站点条件通过；是否进入论文候选还须同时满足 `房宿✓`（|Δα|≤15°）
> 与 `窗口内`，三者齐备记为 `final`。

**可调参数表**（两表共用）：

| 参数 | 取值 | 含义 |
|---|---:|---|
| 季秋黄经窗口 | 178°–212° | 朔时太阳视黄经（当日平春分点） |
| 朔时月黄纬上限 | 1.6° | 日食必要条件 |
| γ 上限 | 1.05 | 中心食判据 |
| Gonur 食分下限 | 0.30 | 本地极大食分 |
| Gonur 高度下限 | 0.0° | 须在地平线上 |
| 洛阳高度上限 | 0.0° | 须在地平线下 |
| 房宿赤经容差 | 15° | \|Δα\| 容差（`near_fang` 标记） |
| 年步长 | 1 天文年 | 逐年扫描 |
| 朔搜索步长 | 0.5 d | 变号后二分细化 |
| 全球食甚步长 | 0.01 d | 网格 + 黄金分割 |
| 站点本地极大步长 | 2 min | 网格 + 黄金分割 |

---

## 6. 数据字典

### `data/a2_fourstars_SE.csv`（16 行 = 4 节气 × 4 星）

| 列 | 含义 |
|---|---|
| `season` | 春分/夏至/秋分/冬至 |
| `star` | 星鸟/星火/星虚/星昴 |
| `desc` | 现代星名与 HIP 号 |
| `ra_date`, `dec_date` | 岁差归算到该季节时刻的赤经/赤纬（度，当日平赤道） |
| `transit_ut` | 上中天 UT（前推儒略历） |
| `transit_alt_deg` | 上中天高度（几何，不含折射） |
| `ha_deg` | 黄昏带中点的时角（度，西正） |
| `alt_center_deg` | 黄昏带中点的高度（度） |
| `duration_min` | 计入 Schaefer (1990) 极限星等后的肉眼可见分钟数（1 min 采样） |
| `mlim_center` | 黄昏中点的极限星等 |
| `vmag` | 恒星 V 星等 |

### `data/zhongkang_grid.csv`（窗口内，27 行）/ `data/zhongkang_grid_full.csv`（全时段，147 行）

| 列 | 含义 |
|---|---|
| `year` | 天文年（BC 2006 = −2005） |
| `nn_ut` | 朔（新月）UT，前推儒略历 |
| `sun_lon_nn` | 朔时太阳视黄经（度，当日平春分点） |
| `gamma` | γ = 月影轴到地心距离 / 地球赤道半径 |
| `global_ut` | 全球食甚 UT |
| `sun_ra_j2000` | 太阳 J2000 视赤经（度） |
| `delta_alpha` | Δα = α☉(J2000) − α(π Sco)，度；负 = 太阳尚未到房宿 |
| `sun_lon_global` | 全球食甚时太阳视黄经（度） |
| `gon_mag`, `gon_alt`, `gon_az` | 哥诺尔德佩本地极大食分 / 真高度 / 方位（N→E） |
| `luo_mag`, `luo_alt` | 洛阳本地极大食分 / 太阳真高度 |
| `near_fang` | 房宿✓：\|Δα\| ≤ 15° |
| `in_prior_window` | 是否落在 BC 2100–1900 先验年代窗口 |
| `final_candidate` | `accepted` 且 `near_fang` 且 `in_prior_window` |
| `exclusion_reason` | 取值限定：`no_eclipse` / `below_horizon` / `mag_below_threshold` / `season_mismatch` / `accepted` |
| `exclusion_detail` | 逐条说明（哪一项条件未满足） |

---

## 7. 方法与已知边界

方法规格（时间系统、参考系、ΔT、星表、食分与方位角定义、可见性模型）见
[`docs/附录A_方法与口径.md`](docs/附录A_方法与口径.md)。

主要边界：

1. **ΔT 为模型外推**：BC 2000 附近 SMH2016 与 EM2006 相差约 556 s；
   只影响 UT 标签与站点高度（约 2°），不影响 TT 时刻、γ、黄经、Δα。
2. 早期试算曾使用简化解析星历（低精度 ΔT 与截断级数），与 DE441 结果最大可差数分钟，相关实现与数据均已废弃、不随仓库分发；本仓库全部数值仅来自 DE441 + swisseph，探针 retflag=3697、SELF-CHECK: PASS 后方可出数。
3. **自行长期外推**：J1991.25 → BC 2000 约 4000 年线性外推，忽略自行加速度与视差。
4. **网格穷举的年代窗口**：主表严格限定在**夏代早期信史年代窗口（BC 2100 – BC 1900）**内进行，
   以排除无关天文噪声、确保考古学关联性；全时段（天文年 −2500…−1500）结果作为**无约束对照**
   同步公布（`data/zhongkang_grid_full.csv`）。BC 2100–1900 是**先验年代约束**，不是由日食反推得到。

---

## 8. 许可与引用

- 代码：**MIT License**，见 [`LICENSE`](LICENSE)。
- 第三方组件：pyswisseph/AGPL-3.0、JPL DE441（NAIF）、VSOP87、Hipparcos 等的归属与许可见
  [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
- 星历：JPL DE441 不随仓库分发，遵循 NAIF 使用条款。
- 引用：

  > 《天道裁决：夏朝都城及广域实证推演》附录 A 星历回推代码与数据，2026。

  并请引用 VSOP87（Bretagnon & Francou 1988）、JPL DE441（Park et al. 2021）、
  ERFA/SOFA、Hipparcos（ESA 1997）、Schaefer (1990)。

---

*本仓库只登记物理量计算与复现口径，不作史学判断；论文结论的完整限定见论文正文。*

