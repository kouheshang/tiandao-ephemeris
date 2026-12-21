# 第三方组件与许可声明（THIRD-PARTY NOTICES）

本项目运行依赖 **pyswisseph**（遵守其 **AGPL-3.0 双许可**）、**JPL DE441** 星历（**NASA NAIF**）、
**VSOP87**（天文算法）及 **Hipparcos** 星表。本仓库主代码采用 **MIT** 协议，上述依赖项版权归原作者所有。

---

## 明细

| 组件 | 用途 | 许可 / 归属 | 是否随仓库分发 |
|---|---|---|---|
| **pyswisseph / Swiss Ephemeris 2.10.03** | 读取 JPL 星历、计算日月位置 | Astrodienst AG；**AGPL-3.0** 或商业双许可（<https://www.astro.com/swisseph/>） | 否（运行时依赖） |
| **JPL DE441 星历**（`de441.eph`） | 月球/行星数值星历 | NASA/JPL；NAIF 使用条款（<https://naif.jpl.nasa.gov/>） | 否（2.79 GB，由用户自行下载） |
| **VSOP87**（Bretagnon & Francou 1988） | 太阳/行星解析理论（论文主管线） | 科学文献引用；IMCCE/CDS VI/81 | 本仓库脚本通过 pyswisseph/主管线引用，不再分发原始数据 |
| **Hipparcos 星表**（ESA 1997, I/239） | 四仲中星、π Sco 等恒星坐标与自行 | ESA；VizieR/CDS 使用条款 | 否（脚本内嵌少量坐标常量） |
| **numpy** | 数值运算 | BSD-3-Clause（NumPy 项目） | 否（运行时依赖） |

**pyswisseph / Swiss Ephemeris 合规说明**：本项目通过 Python 标准 `import` 调用 pyswisseph，
未修改其源码，未与其静态链接；不随仓库分发 Swiss Ephemeris 数据文件及 JPL DE441 星历文件。

## 说明

1. 本仓库的 **MIT License** 仅覆盖本仓库原创代码（`src/`、`run_all` 等脚本与文档），
   不改变上述第三方组件的许可条件。
2. `pyswisseph` 是 **AGPL-3.0** 软件；以运行时依赖方式调用时，使用/分发请遵守其 AGPL 条款，
   或在商业场景下向 Astrodienst 取得商业许可。
3. JPL DE441 星历体积过大，**不随仓库分发**；请从官方链接下载并按 README 第 3 节校验 MD5/SHA-256。
4. 引用本仓库时，请同时引用 VSOP87（Bretagnon & Francou 1988）、JPL DE441（Park et al. 2021）、
   Hipparcos（ESA 1997）与 Swiss Ephemeris / Astrodienst。
