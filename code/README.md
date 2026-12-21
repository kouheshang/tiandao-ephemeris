# `code/` · 《天道裁决》附录A 星历回推复现代码

本目录为 V12 预印本附录A 的源代码、输入与结果数据，来自 `workbuddy_handoff` 交接包。完整的环境、DE441 设置、复现步骤、数据字典与修订说明已合并到仓库根 [`README.md`](../README.md)。

- `src/`：计算与核验脚本。
  - `probe_ephemeris.py`：DE441 加载探针，运行计算前必须先通过。
  - `a2_fourstars_visibility.py`：四仲中星黄昏可见性。
  - `a3_zhongkang_eclipse.py`：仲康日食候选矩阵与窗口/全时段两轮网格。
  - `a4_diag_coords.py`：黄经/赤经口径诊断。
  - `a5_skyfield_crosscheck.py`：几何变换一致性核验（需 Skyfield）。
  - `c2_deltat_sensitivity.py`：ΔT 敏感性检查。
- `data/`：`a2_fourstars_SE.csv`、`zhongkang_grid.csv`、`zhongkang_grid_full.csv`。
- `tools/`：`build_appendix.py`。
- `requirements.txt`、`THIRD_PARTY_NOTICES.md`、`run_log.txt`：依赖锁定、第三方许可与最终运行日志。

在仓库根目录按以下命令运行（星历目录需先通过 `EPHE_PATH` 指定）：

```bash
python code/src/probe_ephemeris.py
python code/src/a2_fourstars_visibility.py
python code/src/a3_zhongkang_eclipse.py
python code/src/a4_diag_coords.py
python code/src/a5_skyfield_crosscheck.py
```

数值以根 README 顶部 V12 锚点及 `paper/zh` 附录A 表A.3-2、A.3-3、A.3-4、A.6-1 为准。
