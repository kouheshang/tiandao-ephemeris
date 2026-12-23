# 《天道裁决》——附录A 星历回推复现代码与预印本（版本 V12，2026-12-21）

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25508807.svg)](https://doi.org/10.5281/zenodo.25508807) [![DOI 中文版](https://zenodo.org/badge/DOI/10.5281/zenodo.25530157.svg)](https://doi.org/10.5281/zenodo.25530157)

**正式发布包**：[Release v12.0 · 《天道裁决》V12 中英文预印本与复现代码包](https://github.com/kouheshang/tiandao-ephemeris/releases/tag/v12.0)

> **许可边界（重要）**：代码与脚本：MIT License；论文正文、图表与数据说明：CC BY-NC-ND 4.0。引用、转载或商业使用前请注明作者与 DOI；不得断章取义摘引、不得修改后发布、不得商业搬运。
>
> ```
> Code and scripts: MIT License
> Paper text, figures, tables: CC BY-NC-ND 4.0
> ```
>
> 正文与图表协议全文：[`LICENSE-PAPER.md`](LICENSE-PAPER.md)；代码许可：[`LICENSE`](LICENSE)。


预印本已发布：Zenodo，英文版 DOI `10.5281/zenodo.25508807`，中文版 DOI `10.5281/zenodo.25530157`（v12，2026-12-22，开放获取）

本仓库是预印本的随文可复现包，含四仲中星黄昏可见性与仲康日食的全部计算代码、输入数据与逐条结果表。

## 目录说明

- `paper/`：中英文稿与图版。`paper/zh/` 为中文定稿 V12 的 DOCX、PDF、TXT；`paper/en/` 为英文同步版 V12 的 DOCX、PDF、TXT。
- `figures/`：中英文图版。`figures/zh/` 为图1–图7和表2图版（8张PNG）；`figures/en/` 为Figure 1–Figure 7和Table 2 plate（8张PNG）。表1以正文文字表为准，不另附图版。
- `code/`：计算脚本与输入、结果数据。`code/src/` 为源代码，`code/data/` 为CSV输入与逐条结果表，`code/tools/` 为附录构建脚本；环境、依赖与运行说明见本文件和 `code/README.md`。
- `docs/`：各轮核验记录、方法与口径说明，以及 `docs/.anchor/T1-timeline.md`。
- `CITATION.cff`：引用元数据。`LICENSE`：仓库原有 MIT 许可证，未改动。`SHA256SUMS.txt`：仓库内 49 个文件的 SHA-256 校验清单，路径为仓库内相对路径，格式为「哈希  字节数  路径」。

## 复现三步

① 环境：Python 3.11 + numpy + pyswisseph 2.10.03 + pyerfa；星历 JPL DE441（de441.eph，约2.6GB，需自行下载，仓库不含）。

② 跑：python code/src/a2_fourstars_visibility.py；python code/src/a3_zhongkang_eclipse.py（矩阵+窗口+全时段两轮网格，约8–15分钟）；python code/src/a4_diag_coords.py；python code/src/a5_skyfield_crosscheck.py（需 Skyfield）。

③ 对表：结果与 paper/zh 附录A 表A.3-2、A.3-3、A.3-4、A.6-1 逐列比对。

> 运行前请将 `EPHE_PATH` 指向存放 `de441.eph` 的纯 ASCII 目录；未设置时脚本回退 `D:/ephe`。建议先运行 `python code/src/probe_ephemeris.py`，须看到 `FLG_JPLEPH` 与 `SELF-CHECK: PASS` 后再计算。

## 关键数值锚点（供快速核对）

BC2006-10-14 全球食甚 TD 00:40:01.2 / UT 11:31:07.2；γ=0.84457；哥诺尔德佩本地极大 12:23:21.5 UT、食分 0.97176、太阳高度 +15.206°、方位 255.128°；洛阳本地极大 12:23:14.8 UT、食分 0.8293、高度 −25.074°（哥诺尔德佩本地极大时刻 12:23:21.5 UT 时的洛阳高度 −25.097°，两值相差小于 0.03°，故表 1 与图 3 统一记 −25.1°）；全时段候选 147 条 → 通过物理与站点条件 8 条 → 年代窗口内 27 条 → 仅 −2005。

## 完整性校验

完整性校验：sha256sum -c SHA256SUMS.txt。

根目录的 `SHA256SUMS.txt` 共 49 条，路径均为仓库内相对路径（`paper/…`、`figures/…`、`code/…`、`docs/…` 及根目录文件）。请在仓库根目录执行 `sha256sum -c SHA256SUMS.txt`；Windows 下可执行 `certutil -hashfile` 或 PowerShell `Get-FileHash` 逐行比对。

## 版本与引用

V12；作者 heshang kou，ORCID 0009-0007-4697-5099；预印本已发布于 Zenodo（英文版 DOI `10.5281/zenodo.25508807`，中文版 DOI `10.5281/zenodo.25530157`）。本包为工作假说预印本的配套材料，非同行评议出版物。引用元数据见 [`CITATION.cff`](CITATION.cff)。

## 环境、数据与已知边界（原代码包 README 并入）

### 环境依赖

| 组件 | 版本（实测） | 说明 |
|---|---|---|
| Python | 3.11.9 | 建议 Python 3.11；3.13 可能无 pyswisseph 预编译轮子 |
| pyswisseph | 2.10.3.2（内核 Swiss Ephemeris 2.10.03） | 读取 DE441 的视位置 |
| pyerfa | 2.0.1.5 | ERFA/SOFA（IAU 2006 恒星时） |
| numpy | 1.26.4 | 亦用 2.4.6 实测，输出 CSV 逐字节一致 |
| skyfield | 1.55 | 仅 `code/src/a5_skyfield_crosscheck.py` 需要（可选） |
| 星历 | JPL DE441（`de441.eph`） | 不随仓库分发 |

依赖锁文件为 [`code/requirements.txt`](code/requirements.txt)。在仓库根目录运行 `python -m pip install -r code/requirements.txt` 安装。

### DE441 星历的获取与校验

- 文件：`de441.eph`，大小 **2,788,676,624 字节**（约2.6 GB），覆盖 JED −3100015.5 至 8000016.5。
- JPL 官方下载：<https://ssd.jpl.nasa.gov/ftp/eph/planets/Linux/de441/linux_m13000p17000.441>，下载后重命名为 `de441.eph`。
- MD5：`4e3b924463d17b68ec9c4a18240300cd`
- SHA-256：`476096486def4e41bfceb29aa27f50784da0bce318902bcf7b88caad058cd4da`
- 脚本读取环境变量 `EPHE_PATH`（星历目录）和可选的 `A3_JPL_FILE`（默认 `de441.eph`）；未设置时回退 `D:/ephe`。
- **路径必须为纯 ASCII**。`set_jpl_file()` 失败时可能静默退回低精度星历，因此必须先跑探针，确认 `retflag` 含 `FLG_JPLEPH` 且 `SELF-CHECK: PASS`。

### 数据与结果表

- `code/data/a2_fourstars_SE.csv`：四仲中星黄昏可见性16组结果（4节气×4星），含 `ra_date`、`dec_date`、`ha_deg`、`alt_center_deg`、`duration_min` 等列。
- `code/data/zhongkang_grid.csv`：先验年代窗口内（BC 2100–1900）27条候选及逐条排除理由。
- `code/data/zhongkang_grid_full.csv`：全时段（天文年 −2500…−1500）147条候选及逐条排除理由。
- 结果表中的 `exclusion_reason` 取值：`no_eclipse`、`below_horizon`、`mag_below_threshold`、`season_mismatch`、`accepted`；`accepted` 仅表示通过物理与站点条件，最终候选还须满足房宿容差与先验年代窗口。
- 方法规格、参数、逐条结果与核验记录见 `docs/附录A_方法与口径.md`、`docs/附录A_数据来源与可复现性_第5轮.md`、`docs/坐标口径说明.md` 及各 `docs/核验_*.md`；`docs/.anchor/T1-timeline.md` 为原交接锚点记录。

### 方法与已知边界

1. **ΔT 为模型外推**。BC 2000 附近 SMH2016 与 EM2006 相差约 556 s，主要影响 UT 标签与站点高度（约2°），不影响 TT 时刻、γ、太阳视黄经和 Δα；敏感性见 `docs/核验_DeltaT敏感性.md`。
2. 早期试算曾使用简化解析星历（低精度 ΔT 与截断级数），与 DE441 结果最大可差数分钟；相关实现与数据均已废弃、不随仓库分发。本仓库所有数值仅来自 DE441 + swisseph，探针 `retflag=3697`、`SELF-CHECK: PASS` 后方可出数。
3. **自行长期外推**：Hipparcos J1991.25 → BC 2000 约4000年线性外推，忽略自行加速度与视差。
4. **年代窗口**：BC 2100–1900 是夏代早期年代框架的先验约束，不是由日食反推得到；全时段（−2500…−1500）结果作为无约束对照同步公布（`zhongkang_grid_full.csv`）。
5. 五脚本使用 `pyswisseph` 读取 DE441 的视位置（含光行时、周年光行差）；数值以本文件顶部 V12 锚点及论文附录A为准。

### 修订记录（原 DELTA_vs_98e7d16.md 并入）

相对基线 `main@98e7d16` 的第4轮修订主要包括：

- **网格**：`a3_zhongkang_eclipse.py` 同参数执行窗口内27条与全时段147条两轮扫描，新增 `exclusion_reason`、`exclusion_detail`、`near_fang`、`in_prior_window`、`final_candidate` 等列；`a2`/`a3` 站点几何改用 ERFA `gst06a` 恒星时，替代 Swiss Ephemeris 的长时段 `sidtime0`。
- **坐标口径**：新增 `a4_diag_coords.py` 与 `docs/坐标口径说明.md`，区分表1的 of-date 视赤经与附录A的 J2000 视赤经，避免混用。
- **几何交叉核验**：新增 `a5_skyfield_crosscheck.py`（需 Skyfield；可用 `DE441_BSP` 提供 BSP，默认 SE-bridge 模式），并记录与 NASA Canon / Kumar 2026 目录的覆盖边界。
- **依赖与合规**：`requirements.txt` 增加 `pyerfa`、`skyfield`、`jplephem` 等；`THIRD_PARTY_NOTICES.md` 载明 pyswisseph 的 AGPL 合规声明——本项目仅通过标准 `import` 调用，不修改其源码、不静态链接，也不随仓库分发 Swiss Ephemeris 或 DE441 数据文件。
- 第5–6轮继续完成 GMST 三方对比、ΔT 敏感性、唯一性计数与表格口径统一；当前结果见 `docs/核验_*.md`、`run_log.txt`、`data/` 及论文附录A。

### 许可与第三方声明

本仓库采用**分层许可**，请勿混用：

- **代码与脚本**（`code/` 目录及根目录构建、校验脚本）：**MIT License**，仓库既有 `LICENSE` 原样保留。
- **论文正文、图表与数据说明**（`paper/`、`figures/` 目录及本文档正文）：**CC BY-NC-ND 4.0**，与 Zenodo 两版预印本记录一致。引用请注明作者（heshang kou，ORCID 0009-0007-4697-5099）与 DOI（英文版 `10.5281/zenodo.25508807`；中文版 `10.5281/zenodo.25530157`）。允许署名、非商业地完整转载；不得修改后发布、不得断章取义摘引、不得商业搬运或二次销售。
- **第三方组件**（pyswisseph/AGPL-3.0、JPL DE441、VSOP87、Hipparcos、Skyfield 等）：归属、使用条件与许可说明见 [`code/THIRD_PARTY_NOTICES.md`](code/THIRD_PARTY_NOTICES.md)。JPL DE441 星历文件不随仓库分发。
- 任何一方以 MIT 名义对论文正文、图表进行的商业使用，均不构成本仓库或作者的授权。
- **协议文件**：`LICENSE`（MIT，代码）；`LICENSE-PAPER.md`（CC BY-NC-ND 4.0，论文正文/图表，中英双语全文）。
