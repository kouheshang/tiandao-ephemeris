# D-2 核验：Kumar 2026 目录的完整出处与条目核对

> 生成时间：2026-12-06
> 核验对象：正文表 A5-1 第三列所用的 Kumar (2026) 目录条目（`Cat# 25783`）

## 1. 完整出处

| 项 | 内容 |
|---|---|
| 作者 | Anish Kumar（PV Anish Kumar） |
| 标题 | *A Validated 30,000-Year Solar Eclipse Catalog: Foundations for Statistical Eclipse Identification In Archaeoastronomy* |
| 类型 | **Dataset**（Zenodo），version 1 |
| 平台 | Zenodo（CERN） |
| 数据集 DOI | **10.5281/zenodo.19066334**（issued 2026-03-17） |
| 预印本 DOI | 10.5281/zenodo.19318999（companion paper，issued 2026-03-29） |
| 访问日期 | **2026-12-06** |
| 许可 | 目录数据 CC BY 4.0；companion paper © 作者；源代码未公开 |
| 引用（建议） | Kumar, A. (2026). *A Validated 30,000-Year Solar Eclipse Catalog: Foundations for Statistical Eclipse Identification In Archaeoastronomy* (Version 1) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.19066334 |

> 说明：文件头自引 DOI 为 `10.5281/zenodo.19066334`（数据集）；DataCite 另有同标题的预印本记录 `10.5281/zenodo.19318999`。正文引用数据集 DOI，预印本作为 companion paper 并列。

## 2. 文件与校验

| 项 | 值 |
|---|---|
| 文件 | `solar_eclipse_final.txt` |
| 大小 | 10,652,975 字节 |
| SHA256 | `f491f711d47aa10be86d1da051f8e3f89606a58f8b7fe24a3515bc4cd9e701db` |
| 目录规模 | 70,647 条日食（文件头：v1.0，generated 2026-03-15） |
| 下载 URL | `https://zenodo.org/records/19318999/files/solar_eclipse_final.txt?download=1`（record 19318999 的 file 区；数据集 DOI 记录 19066334） |

## 3. 条目核对（Cat# 25783）

目录原始行：

```text
 25783  -2005 OCT 15  00:40:01   46778  -49526     21  T     t-  +0.8446  1.0297   52.3N    21.6E   32  211.2     188  02m12s  184.557  216.650  Vrishchika
```

字段：

| 字段 | 值 |
|---|---|
| Cat# | 25783 |
| Date（TD 日期） | −2005 OCT 15 |
| TD（TT） | 00:40:01 |
| ΔT | 46778 s（Morrison & Stephenson 2004 抛物线模型） |
| Saros | 21 |
| Type | T（全食） |
| QLE | t− |
| γ | +0.8446 |
| Mag | 1.0297（**食甚最大食分**，非 Gonur 本地食分） |
| Lat / Lon | 52.3N / 21.6E（食甚点） |
| Alt / Azm | 32° / 211.2° |
| Width / Dur | 188 km / 02m12s |
| TropLon | 184.557° |
| SidLon | 216.650°（Lahiri） |

与表 A5-1 的对应：

- γ `+0.8446` 与本仓库 `0.84457` 一致（差 0.0000）；
- TD `00:40:01` 与本仓库 TD `00:40:01.2` 一致（差 0.2 s）；
- Mag `1.0297` 是**食甚最大食分**，与表内 Gonur 本地食分 `0.97176` 口径不同，不能直接相减；
- 该目录 ΔT=46778 s（Morrison & Stephenson 2004）与我们的 SMH2016（47334 s）不同，只影响 UT 标签，不影响 TD/γ/Mag。

## 4. 结论

Kumar 2026 有正式 Zenodo 数据集出处（DOI、版本、访问日期齐全），条目 `Cat# 25783` 与表 A5-1 的 γ/TD 数值一致；因此第三列**保留**，并改标为"DE441 目录，Cat# 25783"，同时明确其 Mag 为食甚食分口径。NASA Canon 覆盖下限 −1999、BC2006 无条目这一事实不变。
