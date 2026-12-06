# DELTA vs 98e7d16（第 4 轮修订）

> 基线：`main@98e7d16`
> 本轮完成 P0-1 / P0-2 / P1-1 / P1-2 / P2 五项；**未推送 GitHub**，等待人工确认。
> 所有运行均在 `D:/ephe/de441.eph`（2,788,676,624 字节，MD5 `4e3b92…`）上完成，
> 最终日志 `run_log.txt` 由 numpy 1.26.4 + pyswisseph 2.10.3.2 + pyerfa 2.0.1.5 +
> Skyfield 1.55 生成（2026-12-06 21:28）。

---

## P0-1　网格窗口：保留窗口表 + 增加全时段对照表

**改了什么**

- `src/a3_zhongkang_eclipse.py`
  - 新增 `GRID_FULL_FROM=-2500` / `GRID_FULL_TO=-1500`；
  - 一次运行执行**两轮同参数扫描**：窗口内 `-2100…-1900`（27 条）与全时段 `-2500…-1500`（147 条）；
  - 新增列：`exclusion_reason`、`exclusion_detail`、`near_fang`、`in_prior_window`、`final_candidate`；
  - `exclusion_reason` 严格限定为：`no_eclipse / below_horizon / mag_below_threshold / season_mismatch / accepted`；
  - 所有候选均计算 Gonur/洛阳站点量（不再按 Δα 截断）；
  - 运行时自动把表 A3-1 / A3-2 写入 `docs/附录A_方法与口径.md` 的 `GRID_TABLES` 标记块。
- 新增 `data/zhongkang_grid_full.csv`（147 行，全时段对照）。
- `README.md`：窗口先验说明、参数表、目录结构、数据字典。
- `docs/附录A_方法与口径.md`：窗口先验说明、可调参数表、两张表、逐条 `exclusion_detail`。

**被排除解的逐条解释**（窗口内表 A3-1 中）：

| 年 | Δα | 排除理由（原文） |
|---|---|---|
| −1913 | +0.19° | `below_horizon`：Gonur 真高度 −12.6°（地平线下），且本地食分 0（无食） |
| −1978 | −0.53° | `below_horizon`：Gonur 真高度 −52.5°（地平线下） |
| −1959 | −0.61° | `no_eclipse`：Gonur 本地食分 0（无食） |
| −1940 | −1.06° | `below_horizon`：Gonur 真高度 −39.8°（地平线下），且本地食分 0（无食） |
| −2024 | −2.17° | `no_eclipse`：Gonur 本地食分 0（无食） |
| −2043 | −2.22° | `no_eclipse`：Gonur 本地食分 0（无食） |

> −1913 的排除说明明确包含"Δα 单指标最优不构成候选资格"的语义：其 Δα=+0.19° 虽为全场最小，
> 但 Gonur 地平线下且无食，不满足《胤征》日食记录的核心条件。

**窗口先验说明**（README + 附录 A）：BC 2100–1900 是**先验年代约束**（依据夏代早期年代框架），
不是由日食反推得到；全时段结果作为**无约束对照**同步公布。

**验收证据**

- `run_log.txt` 同一次运行出现两轮扫描记录：
  - `窗口内（BC 2100–1900） 扫描完成：共 27 条候选（accepted 1 条）`
  - `全时段对照（−2500…−1500） 扫描完成：共 147 条候选（accepted 8 条）`
- 两张表可从 `python src/a3_zhongkang_eclipse.py` 的参数直接复现；
- 提交：`21a8a81`（[P0-1]）。

---

## P0-2　黄经/赤经口径统一

**先诊断、后改数字**

- 新增 `src/a4_diag_coords.py`：对 BC2006-10-14 全球食甚（TT JD 989018.528193）输出五项：
  `lon_tropical_ofdate`、`lon_j2000`、`ra_ofdate`、`ra_j2000`、`DeltaT_used`。
- 实测：

| 量 | 值 |
|---|---:|
| `lon_tropical_ofdate` | 184.5338° |
| `lon_j2000` | 239.9933° |
| `ra_ofdate` | **184.1458°** |
| `ra_j2000` | **237.7120°** |
| ΔT（SMH2016 / EM2006） | 47334.300 s / 46778.702 s |

**结论**

- 表 1 的 **184.2°** 对应 `ra_ofdate`（当日真赤道视赤经，含岁差；本程序 184.146°，差 +0.054°）；
- 表 A1 的 **237.703°** 对应 `ra_j2000`（J2000 平赤道视赤经；本程序 237.712°，差 −0.009°）；
- 两者相差 `−53.57°`，即 BC2006 处约 4000 年的**岁差量**，不是算错；
- 184.2° 与太阳视黄经 184.534° 只差 0.39°，但**不是同一个量**，不得混用。

**文件**

- 新增 `docs/坐标口径说明.md`：诊断表、结论、建议表头（"太阳视赤经（BC2006，of-date，当日真赤道，含岁差）" vs
  "太阳视赤经（J2000 平赤道）"）、换算说明与全库检索约定。
- 论文表 1 / 附录表 A1 本身在论文正文，不在本仓库；本仓库提供诊断与建议表头供替换。

**验收证据**

- `python src/a4_diag_coords.py` 输出与上表一致（见 `run_log.txt` 中 `a4_diag_coords` 段）；
- 全库"赤经"检索：均带 `J2000` 或 `of-date` 限定（详见 `docs/坐标口径说明.md` 第 4 节）。

**提交**：`a0655c5`（[P0-2]）。

---

## P1-1　独立实现对照（Skyfield / NASA Canon / Kumar）

**改了什么**

- 新增 `src/a5_skyfield_crosscheck.py`：
  - 优先读取 `DE441_BSP` 环境变量指向的 `de441_part-1.bsp`（Skyfield 标准路径）；
  - 本机无法下载 3.2 GB BSP（JPL/NAIF 不可达），故实际运行采用 **SE-bridge**：
    `pyswisseph` 从 `de441.eph` 取 DE441 几何位置（AU, AU/day），构造最小 `VectorFunction`，
    **光行时、站心、地平坐标、食分几何全部由 Skyfield 完成**；
  - 表 A5-1 / A5-2 自动写入 `docs/附录A_方法与口径.md` 的 `SKYFIELD_TABLE` 标记块；
  - 输出明确标注所用模式（BSP / SE-bridge）。
- `docs/附录A_方法与口径.md` 新增 A.5 节：三方对照说明、NASA Canon 覆盖边界、表述统一为
  "两条独立实现（swisseph / Skyfield）与 NASA Canon 三方比对"。

**结果**

| 来源 | 全球食甚 TD | γ | Gonur 食分 | Gonur 高度 | 洛阳高度 |
|---|---|---:|---:|---:|---:|
| 本仓库（swisseph+DE441） | 00:40:01.2 | 0.84457 | 0.97176 | +15.206° | −25.074° |
| Skyfield（DE441） | 00:40:01.5 | 0.844567 | 0.971660 | +15.236° | −25.052° |
| NASA Canon | **无条目**（下限 −1999；BC2006=−2005） | — | — | — | — |
| Kumar 2026（同源 DE441） | 00:40:01 | 0.8446 | 1.0297（食甚食分，口径不同） | — | — |

**差值（Skyfield − 本仓库）**：时刻 **+0.30 s**、γ **+0.000001**、Gonur 食分 **−0.000098**、
高度 **+0.030°**。均远小于 1 分钟/0.1°，无需归因大于 1 分钟的差异；残差来源为光行时迭代、
周年光行差与站心几何的数值实现。

> **注意**：NASA Five Millennium Canon 覆盖下限为天文年 −1999，BC 2006（−2005）超出，
> 无条目可抄；第三列以同源 DE441 的 Kumar (2026) 目录替代并明确标注，未冒充 NASA 数据。

**验收证据**：`run_log.txt` 中 `a5_skyfield_crosscheck` 段；表 A5-1/A5-2；脚本可用
`DE441_BSP=... python src/a5_skyfield_crosscheck.py` 切换到完全独立的 BSP 路径。

**提交**：`a8b7704`（[P1-1]，含下述 ERFA 修正）。

### 附：交叉核验发现的实现修正（重要）

P1-1 对照暴露出一个真实实现问题：Swiss Ephemeris 的 `swe.sidtime0` 在公元前数千年
与 IAU 2006/ERFA 恒星时相差约 **0.4°**（BC2006 处约 94 s 地球自转），会传导到站点高度/方位与
本地极大时刻。本仓库原先在 `a2`/`a3` 中使用 `sidtime0`，已改为 **ERFA `gst06a`**：

| 量 | 修正前（SE sidtime0） | 修正后（ERFA） |
|---|---:|---:|
| Gonur 本地极大 UT | 12:23:33.8 | 12:23:21.5 |
| Gonur 本地食分 | 0.97262 | **0.97176** |
| Gonur 真高度 | +14.886° | **+15.206°** |
| 方位（N→E） | 255.412° | 255.128° |
| 洛阳高度 | −25.322° | −25.074° |

修正后与 Skyfield 的差值降到 0.3 s / 1e-4 量级（见上表），并与论文主管线（ERFA）口径一致。
A.2 的可见时长/时角/中天高度不变（仅上中天 UT 时刻微调约 1.5 min）。
`requirements.txt` 因此新增 `pyerfa==2.0.1.5`。

---

## P1-2　早期试算留痕（按指定原文替换）

README 第 7 节第 2 条已替换为指定原文：

> 早期试算曾使用简化解析星历（低精度 ΔT 与截断级数），与 DE441 结果最大可差数分钟，相关实现与数据均已废弃、不随仓库分发；本仓库全部数值仅来自 DE441 + swisseph，探针 retflag=3697、SELF-CHECK: PASS 后方可出数。

**验收证据**：全库检索（`*.md` / `*.py`，不含数据）比对禁用词表，**无命中**；旧实现与旧数据未随仓库分发。

---

## P2　AGPL 合规实质声明

`THIRD_PARTY_NOTICES.md` 的 pyswisseph 条目下新增：

> 本项目通过 Python 标准 `import` 调用 pyswisseph，未修改其源码，未与其静态链接；
> 不随仓库分发 Swiss Ephemeris 数据文件及 JPL DE441 星历文件。

`README.md` 第 8 节链接该文件。**提交**：`59c1bd2`（[P2]）。

---

## D-4　依赖变更单列

| 依赖 | 锁定版本 | 引入原因 | 首次使用位置 |
|---|---|---|---|
| **pyerfa** | `2.0.1.5` | Swiss Ephemeris 的 `swe_sidtime0` 在 1850–2050 之外启用 `sidtime_long_term` 模型，BC2006 处比 IERS/ERFA 大 +88.88 s（+0.3703°），不能用于远程历元站心几何；改用 ERFA/IAU 2006 `gst06a` 求 GAST | `src/a2_fourstars_visibility.py::lst_deg`；`src/a3_zhongkang_eclipse.py::site_vector`；`src/c2_deltat_sensitivity.py` |
| **skyfield** | `1.55` | P1-1 几何变换一致性核验：独立完成光行时、站心、地平坐标与食分几何 | `src/a5_skyfield_crosscheck.py`（当前 SE-bridge 模式；提供 `DE441_BSP` 时走 BSP） |
| **jplephem** | `2.24` | Skyfield 读取 `.bsp` 星历的依赖；BSP 路径启用时需要 | 同上（当前 SE-bridge 未实际加载 BSP） |

以上三项写入 `requirements.txt`；不随仓库分发 Swiss Ephemeris/DE441 数据文件。

---

## 运行与验收清单

| 验收项 | 证据 |
|---|---|
| 两个扫描记录同时出现 | `run_log.txt`：27 条 / 147 条 |
| 两张网格表可复现 | `data/zhongkang_grid.csv`、`data/zhongkang_grid_full.csv`，由 `a3` 同参数生成 |
| 参数表 | README 第 5 节 + 附录 A（11 项阈值/步长） |
| 坐标诊断 | `src/a4_diag_coords.py` 输出；`docs/坐标口径说明.md` |
| Skyfield 对照表 | 附录 A 表 A5-1/A5-2；差值 0.30 s / 1e-4 |
| NASA Canon 缺失说明 | 附录 A A.5 与表 A5-1 明确标注 |
| 早期试算留痕句 | README 第 7 节 |
| 禁用词审计 | 无命中（见上） |
| AGPL 声明 | `THIRD_PARTY_NOTICES.md` + README 第 8 节链接 |
| 最终日志 | `run_log.txt`（五脚本、逐脚本参数/时间戳/星历/版本） |

## 提交与推送状态

- 基线：`98e7d16`
- 本轮提交：`21a8a81`（P0-1）→ `a0655c5`（P0-2）→ `a8b7704`（P1-1）→ `59c1bd2`（P2）
  → 本文件与 `run_log.txt` 的收尾提交
- **未推送**：`origin/main` 仍停在 `4f701d7`；等待人工确认后再执行 `git push`。
