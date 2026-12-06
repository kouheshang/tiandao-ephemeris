# C-3 核验：GMST 三方对比（BC2006）

> 生成时间：2026-12-06 22:02:18
> 工具：pyswisseph 2.10.03 + pyerfa 2.0.1.5 + astropy 8.0.3；星历 DE441（不影响恒星时）

## 1. 时间基准与取值

- `swe.sidtime0(tjd_ut, eps, nut)`：按 pyswisseph 文档传入 **UT**（不是 TT）；本次 eps=nut=0，
  函数内部用其 ΔT 求 TT，并返回**视恒星时（GAST，含分点差）**；未显式传 deltat。
- `erfa.gst06a(UT1, TT)`：UT1 取 UT（本仓库无 UT1−UTC 细改，UTC=UT1 近似），TT=UT+ΔT(SMH2016)。
- `astropy Time.sidereal_time("mean","greenwich")`：scale=ut1；通过 `t.delta_ut1_utc = 32.184−ΔT`
  强制其 TT 与 UT1 同本仓库一致（否则 astropy 对公元前日期按 UT1=UTC 处理，ΔT 仅约 31 s）。
  注意 astropy 该调用返回的是 **GMST（mean）**，不是 GAST。

## 2. 三方式数值（UT 时刻）

| UT JD | UT 时刻 | ΔT(SMH) s | TT JD | swe.sidtime0 (GAST) | ERFA gst06a (GAST) | ERFA gmst06 (GMST) | astropy GMST |
|---:|---|---:|---|---:|---:|---:|---:|
| 989017.5 | 00:00 | 47334.370 | 989018.047852 | 00:20:22.701 | 00:18:53.824 | 00:18:44.317 | 00:18:44.317 |
| 989018.0 | 12:00 | 47334.336 | 989018.547851 | 12:22:20.976 | 12:20:52.097 | 12:20:42.595 | 12:20:42.595 |

## 3. 两两差（秒 / 度）

| UT | swe − ERFA GAST | swe − astropy GMST | ERFA GAST − astropy GMST | astropy GMST − ERFA GMST |
|---:|---:|---:|---:|---:|
| 00:00 | +88.88 s / +0.37032° | +98.38 s / +0.40993° | +9.51 s（分点差） | −0.000 s |
| 12:00 | +88.88 s / +0.37033° | +98.38 s / +0.40992° | +9.50 s（分点差） | +0.000 s |

> 说明：`swe` 返回视恒星时，`astropy` 返回平恒星时；两者相差的约 +9.50 s 正是
> 分点差（GAST−GMST），不是模型误差。`astropy GMST` 与 `ERFA gmst06` 一致到 0.01 s 量级。

## 4. 根因判断

1. **swe 的 UT 参数没有传错**：在 1850–2050 区间内 swe 与 ERFA 差 < 1 s（见第 5 节）；
   传入 UT 是 `swe_sidtime0` 的正确口径。
2. BC2006 处 swe 比 ERFA GAST **大 +88.88 s（+0.3703°）**。Swiss Ephemeris 源码（`data/swephlib.c`）
   在 1850-01-01 之前 / 2050-01-01 之后自动切换到 `sidtime_long_term()`：用 Simon et al. (1994)
   平均地球黄经 + SE 岁差模型推恒星时（注释明确只保证 2003-01-01 与 IERS 2010 一致）。
   该长时段模型在公元前数千年偏离 IERS/ERFA，误差随离现代越远而增大（第 5 节）。
3. 因此这是 **SE 长时段恒星时模型误差**，不是 UT/TT 调用参数问题，也不是 ΔT 取值问题；
   pyswisseph 2.10.3.2 未暴露 SIDT 模型切换接口（`dir(swe)` 仅有 MODEL_SIDT 常量，无 setter），
   无法通过“正确调用参数”消除。正确做法：远程历元一律用 ERFA `gst06a`/`gmst06`（本仓库 a2/a3 已改）。

## 5. 误差随历元变化（UT 0h，swe − ERFA GAST）

| 历元 | JD | swe − ERFA GAST | 说明 |
|---|---:|---:|---|
| 1850-01-01 | 2396758.5 | +0.01 s（+0.00000°） | 现代窗口边界，正常 |
| 1900-01-01 | 2415020.5 | −1.07 s（−0.00000°） | 窗口内，正常 |
| 2000-01-01 | 2451544.5 | +0.85 s（+0.00000°） | 窗口内，正常 |
| 1000-01-01 | 2086302.5 | +2.47 s（+0.00001°） | 长时段模型接管 |
| 公元 1 年 | 1721423.5 | +21.77 s（+0.00009°） | 长时段模型接管 |
| BC2006-10-14 | 989017.5 | **+88.88 s（+0.37032°）** | 长时段模型接管 |
| BC3001 | 625000.5 | +113.57 s（+0.47321°） | 长时段模型接管 |

## 6. 污染面清单（同一时间基准错误是否进入其他调用）

| 调用 | 本仓库是否使用 | 现用参数值 / 结论 |
|---|---|---|
| `swe.calc` | 是（a2/a3 取日月位置） | 传 **TT**（`tjd_et`），正确；不经过 sidtime0 |
| `swe.calc_ut` | 否 | 若使用须传 UT；本仓库未调用 |
| `swe.sidtime0` | **原 a2/a3 使用，已移除** | 现全部改为 `erfa.gst06a(jd_ut, jd_tt)`；全库无残留 |
| `swe_houses` | 否 | 若使用须传 UT；未调用 |
| `swe_rise_trans` | 否 | 若使用须传 UT；未调用 |
| `swe_solcross` | 否 | `swe_solcross` 传 TT、`swe_solcross_ut` 传 UT；未调用（a2 用视黄经扫描定节气） |

## 7. 复现

```powershell
python -c "import swisseph as swe; print(swe.sidtime0(989018.0,0,0))"
# astropy 需安装 astropy==8.0.3 / astropy-iers-data；见第 1 节时间基准设置
```
