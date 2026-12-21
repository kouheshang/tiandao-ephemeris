# T1 证据时间线

| # | 事件 | 时间(ISO) | commit | 文件 SHA-256 |
|---|------|-----------|--------|--------------|
| 1 | 日食带计算脚本首版 | 2026-12-05 17:57:59 +0800 | `4f701d7697acaee494d308ef6b31c7bc2c86795a` | `e3c219ae0cba8990a7e5abc7266bdee8744158ba9c7acf7a19a2867ae8ebc491` |
| 2 | 候选点集首次输出（含 41.50N 60.00E） | — | — | — |
| 3 | 首个含遗址关键词记录 | 2026-12-05 17:57:59 +0800 | `4f701d7697acaee494d308ef6b31c7bc2c86795a` | `7e5aee77a8b3f0d75c5482476652c21ae98ec7e08e6fbac8ccc43a4d0ffb7048` |

判定：C（表象为 B：S2/S3/S4 同落在单一根提交 `4f701d7`，仓库为单提交批量导入）

说明：仓库历史只有一个根提交，计算脚本、结果 CSV、run_log 与遗址名同时导入；无法用 git 自证“先算出中亚可见、再反推哥诺尔德佩”的先后。

作者与提交信息：
- `4f701d7697acaee494d308ef6b31c7bc2c86795a` | TianDao Adjudication <tiandao-project@users.noreply.github.com> | 2026-12-05 17:57:59 +0800 | Initial commit: TianDao Adjudication Ephemeris Verification Code
- 行 1 文件：`src/a3_zhongkang_eclipse.py`（根提交版本，20009 bytes）
- 行 3 文件：`README.md`（根提交版本，12004 bytes；含 `哥诺尔德佩`）
- 行 2：仓库内未找到显式含 `41.50N`/`60.00E` 的候选点集文件；`-G 41\.5|60\.0` 命中均为无关小数，且无 candidate/points/result/out 新增文件。

## 补充复核（2026-12-07，非 git；供人工判断）

- 本机 2026-11-07 **无文本/脚本文件**；仅有 `.dsh/attachments` 下 17 个图片对象（10:15–10:18），无聊天文本可检索。
- DSH 最早相关会话：2026-11-04T23:57Z「仲康日食最佳观测点核算」；2026-11-05T12:15Z「我昨天让dsh核算了仲康日食的所有观测点…」；2026-11-08T17:47Z「千问遍历仲康日食最佳观测点核验」。
- 2026-11-09 地图任务仍写「哥诺尔（土库曼斯坦，41.48°N,60.02°E）」；2026-11-13 才要求「将图中的‘哥诺尔’统一改为‘哥诺尔德佩’」。
- 判断：**“先算观测点、后改称哥诺尔德佩”的方向有本地旁证**；但“11月7日首次计算”这个具体日期无本地文本证据，需你提供当日聊天记录/截图/其他工具日志作为外部锚定。

### 外部材料 A（用户提供，2026-11-07 对话抄录的七候选表）

- 该表**不含任何遗址名**（无 Gonur / 哥诺尔 / 哥诺尔德佩），只有年份、JD、食类型、太阳 J2000 赤经、入宿度、季秋、判定；与“先算可能年代和可见范围、当时未出现遗址名”的说法一致。
- 与当前全时段表可对照的四条中心食候选：BC2155、BC2137、BC2089、BC1876；当前 Δα 分别为 −3.532、+7.990、−3.259、−0.682，表值为 −3.550、+7.973、−3.273、−0.698，系统性差约 −0.014～−0.018°。
- BC2128、BC2110、BC2085 在当前全时段表中缺席，原因是当前 A.3 以 **γ<1.05（中心食）** 过滤；复算 BC2128（−2127）γ≈1.082、BC2110（−2109）γ≈1.089，均为偏食。BC2085 的 9—10 月内无食，与表注一致。
- 该表自身有一处年份标注问题：两行都标 BC2089，但 `-2089-10-12` 实际对应 **BC2090**（天文年 −2089），`-2088-09-30` 才对应 BC2089。
- 该表“符合房宿（±3°）仅 2 个”的结论只对这七候选成立；BC2006（Δα≈−2.0°）同样落在 ±3° 内但不在表内，引用时不可外推为全局唯一。
- 用途：可作为“11 月 7 日先算候选、当时无遗址名”的**外部记录**；但它没有机器时间戳，不能替代 git 锚定，也不宜单独写进附录当证据。

### 外部材料 B（DSH 会话日志，带 `time` 字段；本机时区 Asia/Shanghai）

| 事件 | 时间 | 会话 | 证据 |
|---|---|---|---|
| 首次出现 BC2006 候选的中亚最佳点 41.50N / 60.00E | **2026-11-05 00:36:18.866** | `session-1f653128-4abd-4629-8684-7e7b5746735a` | tool/result：`S31 -2005-10-14 ... 41.50N 60.00E 1.0264 17.72 97.5 ... Görogly（Turkmenistan，约18 km）`；**无“哥诺尔”字样** |
| 首次出现“哥诺尔” | **2026-11-05 21:04:07** | `session-082344e6-c812-41f1-930d-3de25fe7b3bb` | user/message：图件指令“标注哥诺尔（41.5N,60E）在全食带内……” |
| 首次出现“哥诺尔德佩” | 2026-11-10 18:40:31 | `session-cca27ef1-40f3-4ca6-ad94-775538fa472b` | assistant/message |
| 首次出现英文 Gonur | 2026-11-05 21:04:19 | `session-082344e6-c812-41f1-930d-3de25fe7b3bb` | assistant/message |

- 两次关键事件相隔 **20 小时 27 分 48 秒**：先有 41.50N/60.00E 的 S31 中亚最佳点，后有“哥诺尔”文字。
- 会话文件 SHA-256：
  - `session-1f653128…`：`711a956764e900cc2acfc37f8330a41d1f425192dda620f123b5e4340eef74d8`（1,843,626 bytes）
  - `session-082344e6…`：`0324d61d01b9813911fdbc850ade205122b29005ff943acf3d4c7488660cf389`（1,078,893 bytes）
- **日期校正**：机器日志显示首次中亚点与首次“哥诺尔”都在 **2026-11-05**，不是 11 月 7 日；七候选表也在 2026-11-05 00:58 生成。若坚持写“11 月 7 日”，与本地 session 日志不符。
- 结论：**先算出 BC2006 中亚可见、后出现哥诺尔，方向已被本地带时间戳日志证明**；但可引用的准确日期是 **11 月 5 日**，且这是本机 DSH 会话日志，不是 git 历史。

## 原始输出

### S1 仓库基线

```text
$ git status --short
(空)
```

```text
$ git branch -vv
* main c180aed [origin/main: ahead 23] [R6-1] Clarify that -2463 passes physical/site criteria only; list window-external full-criterion candidates
```

```text
$ git log --oneline -20
c180aed [R6-1] Clarify that -2463 passes physical/site criteria only; list window-external full-criterion candidates
428ed08 [R6-4] Fix probe-guard explanation and 0.9703 attribution wording; ship final appendix outputs
e33876e [R6-3] Table integrity: CSV row traceability, column alignment, keep-together, uniform Gonur
651a487 [R6-2] Add narrow/wide dual-criterion table A.2-1 and full 16-row sensitivity table A.2-2
64255aa [R6-1] Qualify the uniqueness claim in text and appendix; disclose -2463 under no-prior control
841ed87 [附录] Form the new Appendix A (round-5 verification edition): Markdown source + DOCX/PDF builder
69e0c06 [D-1] Remove remaining '独立' wording from README intro
8913fbd [D-2] Add full provenance for Kumar 2026 catalog and verify Cat# 25783 entry
78e740f [D-4] List dependency changes separately: pyerfa (ERFA sidereal fix), skyfield/jplephem (geometry cross-check)
00325c7 [D-3] Add one-line rationale for the -2500..-1500 full-range interval
74d73ee [D-1] Rename P1-1 comparison to geometry-consistency check; no ephemeris-layer independence claimed
b92e4f6 [C-SUM] One-page summary of the three C checks: 1 final candidate; 0.9703 is VSOP87D sun chain; GMST offset 88.88 s
3d76e0b [C-2] Delta-T sensitivity: A/C 0.97176, B 0.97671; 0.9703 is the VSOP87D sun-chain result, not Delta-T
1d08b92 [C-3] Three-way GMST check: swe.sidtime0 deviates +88.88 s at BC2006 due to SE long-term model
eb47ee0 [C-1] Count final_candidate in the full-range table: 1 row (-2005)
969b366 [DELTA] Add DELTA_vs_98e7d16.md and final run_log; sync README/dependency table and A.5 wording
59c1bd2 [P2] Add explicit AGPL compliance statement for pyswisseph
a8b7704 [P1-1] Add Skyfield independent cross-check; fix sidereal-time model found by the check
a0655c5 [P0-2] Unify of-date vs J2000 coordinate convention (diagnostic before edits)
21a8a81 [P0-1] Restrict grid to BC 2100-1900, add full-range control table and per-row exclusion reasons
```

### S2 计算脚本候选（最早在前）

```text
$ git log --all --reverse --format='%H|%ad|%s' --date=iso -- "*.py" "eclipse*" "syzygy*"
4f701d7697acaee494d308ef6b31c7bc2c86795a|2026-12-05 17:57:59 +0800|Initial commit: TianDao Adjudication Ephemeris Verification Code
70bd9f7ab2665068a6df40612654ae7f2ce7c5de|2026-12-05 20:50:50 +0800|Add requirements lock, DE441 checksum/URL, EPHE_PATH env fallback; clarify pipeline conventions
98e7d166909885c5b3792e295d12233b7592faa0|2026-12-05 21:33:19 +0800|Restrict eclipse grid to early Xia window BC 2100-1900; add third-party notices; remove second-pipeline/grazing narrative
21a8a8162cb49d0ddbbf8f5fac37fc33a24c0d12|2026-12-06 21:30:33 +0800|[P0-1] Restrict grid to BC 2100-1900, add full-range control table and per-row exclusion reasons
a0655c5a6807ee120ced4565dba839ea66ff4f96|2026-12-06 21:30:40 +0800|[P0-2] Unify of-date vs J2000 coordinate convention (diagnostic before edits)
a8b77040c7e8d842ceaee455da3431a32fdffc40|2026-12-06 21:30:47 +0800|[P1-1] Add Skyfield independent cross-check; fix sidereal-time model found by the check
3d76e0bd12769dc0f7901e5b93773e5f91e64ced|2026-12-06 22:05:00 +0800|[C-2] Delta-T sensitivity: A/C 0.97176, B 0.97671; 0.9703 is the VSOP87D sun-chain result, not Delta-T
74d73ee99c726550a27a5d673dc9e53fa0689ee6|2026-12-06 22:10:36 +0800|[D-1] Rename P1-1 comparison to geometry-consistency check; no ephemeris-layer independence claimed
841ed874194e838f82c43107aa6508969f22f43b|2026-12-06 23:28:43 +0800|[附录] Form the new Appendix A (round-5 verification edition): Markdown source + DOCX/PDF builder
64255aa0a6f34cad828293bdb98d0ab74df12446|2026-12-07 18:08:51 +0800|[R6-1] Qualify the uniqueness claim in text and appendix; disclose -2463 under no-prior control
651a487c7ef672488638b5489ceb86ec3cda11b3|2026-12-07 18:08:51 +0800|[R6-2] Add narrow/wide dual-criterion table A.2-1 and full 16-row sensitivity table A.2-2
e33876ea2a18af693fc3cfd5e90c3f310ff1079b|2026-12-07 18:08:51 +0800|[R6-3] Table integrity: CSV row traceability, column alignment, keep-together, uniform Gonur
428ed08d053da4225768aa572c5a8d4923e7f12b|2026-12-07 18:08:52 +0800|[R6-4] Fix probe-guard explanation and 0.9703 attribution wording; ship final appendix outputs
c180aedf0e36518a76758a67fb8f091ce7e6f1ce|2026-12-07 18:14:58 +0800|[R6-1] Clarify that -2463 passes physical/site criteria only; list window-external full-criterion candidates
```

```text
$ git log --all --reverse -G"obscur|altitude|julian|deltaT|eclipse" --format='%H|%ad|%s' --date=iso
4f701d7697acaee494d308ef6b31c7bc2c86795a|2026-12-05 17:57:59 +0800|Initial commit: TianDao Adjudication Ephemeris Verification Code
70bd9f7ab2665068a6df40612654ae7f2ce7c5de|2026-12-05 20:50:50 +0800|Add requirements lock, DE441 checksum/URL, EPHE_PATH env fallback; clarify pipeline conventions
98e7d166909885c5b3792e295d12233b7592faa0|2026-12-05 21:33:19 +0800|Restrict eclipse grid to early Xia window BC 2100-1900; add third-party notices; remove second-pipeline/grazing narrative
21a8a8162cb49d0ddbbf8f5fac37fc33a24c0d12|2026-12-06 21:30:33 +0800|[P0-1] Restrict grid to BC 2100-1900, add full-range control table and per-row exclusion reasons
a0655c5a6807ee120ced4565dba839ea66ff4f96|2026-12-06 21:30:40 +0800|[P0-2] Unify of-date vs J2000 coordinate convention (diagnostic before edits)
a8b77040c7e8d842ceaee455da3431a32fdffc40|2026-12-06 21:30:47 +0800|[P1-1] Add Skyfield independent cross-check; fix sidereal-time model found by the check
969b366d919bed444eb9a33341e2e94c2bb0aeff|2026-12-06 21:31:37 +0800|[DELTA] Add DELTA_vs_98e7d16.md and final run_log; sync README/dependency table and A.5 wording
eb47ee0fd24a66a83d4ed84a5b7d8b78e6e62004|2026-12-06 22:01:56 +0800|[C-1] Count final_candidate in the full-range table: 1 row (-2005)
3d76e0bd12769dc0f7901e5b93773e5f91e64ced|2026-12-06 22:05:00 +0800|[C-2] Delta-T sensitivity: A/C 0.97176, B 0.97671; 0.9703 is the VSOP87D sun-chain result, not Delta-T
b92e4f6d4695c99e276996d2dca02f074392eb2d|2026-12-06 22:09:55 +0800|[C-SUM] One-page summary of the three C checks: 1 final candidate; 0.9703 is VSOP87D sun chain; GMST offset 88.88 s
78e740f8952ca894b9b26b51b69c26ae7d12f369|2026-12-06 22:14:13 +0800|[D-4] List dependency changes separately: pyerfa (ERFA sidereal fix), skyfield/jplephem (geometry cross-check)
8913fbdadd85a5fc6687446b0e63acfcc4feb5ca|2026-12-06 22:19:04 +0800|[D-2] Add full provenance for Kumar 2026 catalog and verify Cat# 25783 entry
841ed874194e838f82c43107aa6508969f22f43b|2026-12-06 23:28:43 +0800|[附录] Form the new Appendix A (round-5 verification edition): Markdown source + DOCX/PDF builder
e33876ea2a18af693fc3cfd5e90c3f310ff1079b|2026-12-07 18:08:51 +0800|[R6-3] Table integrity: CSV row traceability, column alignment, keep-together, uniform Gonur
428ed08d053da4225768aa572c5a8d4923e7f12b|2026-12-07 18:08:52 +0800|[R6-4] Fix probe-guard explanation and 0.9703 attribution wording; ship final appendix outputs
```

```text
$ git log --all --reverse -G"食分" --format='%H|%ad|%s' --date=iso
4f701d7697acaee494d308ef6b31c7bc2c86795a|2026-12-05 17:57:59 +0800|Initial commit: TianDao Adjudication Ephemeris Verification Code
70bd9f7ab2665068a6df40612654ae7f2ce7c5de|2026-12-05 20:50:50 +0800|Add requirements lock, DE441 checksum/URL, EPHE_PATH env fallback; clarify pipeline conventions
21a8a8162cb49d0ddbbf8f5fac37fc33a24c0d12|2026-12-06 21:30:33 +0800|[P0-1] Restrict grid to BC 2100-1900, add full-range control table and per-row exclusion reasons
a8b77040c7e8d842ceaee455da3431a32fdffc40|2026-12-06 21:30:47 +0800|[P1-1] Add Skyfield independent cross-check; fix sidereal-time model found by the check
969b366d919bed444eb9a33341e2e94c2bb0aeff|2026-12-06 21:31:37 +0800|[DELTA] Add DELTA_vs_98e7d16.md and final run_log; sync README/dependency table and A.5 wording
eb47ee0fd24a66a83d4ed84a5b7d8b78e6e62004|2026-12-06 22:01:56 +0800|[C-1] Count final_candidate in the full-range table: 1 row (-2005)
3d76e0bd12769dc0f7901e5b93773e5f91e64ced|2026-12-06 22:05:00 +0800|[C-2] Delta-T sensitivity: A/C 0.97176, B 0.97671; 0.9703 is the VSOP87D sun-chain result, not Delta-T
b92e4f6d4695c99e276996d2dca02f074392eb2d|2026-12-06 22:09:55 +0800|[C-SUM] One-page summary of the three C checks: 1 final candidate; 0.9703 is VSOP87D sun chain; GMST offset 88.88 s
74d73ee99c726550a27a5d673dc9e53fa0689ee6|2026-12-06 22:10:36 +0800|[D-1] Rename P1-1 comparison to geometry-consistency check; no ephemeris-layer independence claimed
78e740f8952ca894b9b26b51b69c26ae7d12f369|2026-12-06 22:14:13 +0800|[D-4] List dependency changes separately: pyerfa (ERFA sidereal fix), skyfield/jplephem (geometry cross-check)
8913fbdadd85a5fc6687446b0e63acfcc4feb5ca|2026-12-06 22:19:04 +0800|[D-2] Add full provenance for Kumar 2026 catalog and verify Cat# 25783 entry
841ed874194e838f82c43107aa6508969f22f43b|2026-12-06 23:28:43 +0800|[附录] Form the new Appendix A (round-5 verification edition): Markdown source + DOCX/PDF builder
64255aa0a6f34cad828293bdb98d0ab74df12446|2026-12-07 18:08:51 +0800|[R6-1] Qualify the uniqueness claim in text and appendix; disclose -2463 under no-prior control
e33876ea2a18af693fc3cfd5e90c3f310ff1079b|2026-12-07 18:08:51 +0800|[R6-3] Table integrity: CSV row traceability, column alignment, keep-together, uniform Gonur
428ed08d053da4225768aa572c5a8d4923e7f12b|2026-12-07 18:08:52 +0800|[R6-4] Fix probe-guard explanation and 0.9703 attribution wording; ship final appendix outputs
```

> 候选多于一条；最早均为 `4f701d7`。前 5 条最早：`4f701d7`、`70bd9f7`、`98e7d16`、`21a8a81`、`a0655c5`。按任务要求不自行选定“真正首版”。

### S3 候选点集首次输出

```text
$ git log --all --reverse -G"41\.5|60\.0|41\.50|60\.00" --format='%H|%ad|%s' --date=iso
4f701d7697acaee494d308ef6b31c7bc2c86795a|2026-12-05 17:57:59 +0800|Initial commit: TianDao Adjudication Ephemeris Verification Code
98e7d166909885c5b3792e295d12233b7592faa0|2026-12-05 21:33:19 +0800|Restrict eclipse grid to early Xia window BC 2100-1900; add third-party notices; remove second-pipeline/grazing narrative
21a8a8162cb49d0ddbbf8f5fac37fc33a24c0d12|2026-12-06 21:30:33 +0800|[P0-1] Restrict grid to BC 2100-1900, add full-range control table and per-row exclusion reasons
a0655c5a6807ee120ced4565dba839ea66ff4f96|2026-12-06 21:30:40 +0800|[P0-2] Unify of-date vs J2000 coordinate convention (diagnostic before edits)
a8b77040c7e8d842ceaee455da3431a32fdffc40|2026-12-06 21:30:47 +0800|[P1-1] Add Skyfield independent cross-check; fix sidereal-time model found by the check
969b366d919bed444eb9a33341e2e94c2bb0aeff|2026-12-06 21:31:37 +0800|[DELTA] Add DELTA_vs_98e7d16.md and final run_log; sync README/dependency table and A.5 wording
```

```text
$ git log --all --reverse --diff-filter=A --format='%H|%ad|%s' --date=iso -- "*candidate*" "*points*" "*result*" "*out*"
(空)
```

```text
$ git grep -n -E "41\.5.*60\.0|60\.0.*41\.5" 4f701d7
(空)
```

> 未找到显式含 `41.50N 60.00E` 的候选点集文件；首个 `-G` 命中来自无关小数，不能作为候选点集首次输出。

### S4 遗址关键词最早提交（逐关键词）

```text
KEY Gonur
  -S     : 4f701d7697acaee494d308ef6b31c7bc2c86795a|2026-12-05 17:57:59 +0800|Initial commit: TianDao Adjudication Ephemeris Verification Code
  --grep : 3d76e0bd12769dc0f7901e5b93773e5f91e64ced|2026-12-06 22:05:00 +0800|[C-2] Delta-T sensitivity: A/C 0.97176, B 0.97671; 0.9703 is the VSOP87D sun-chain result, not Delta-T
KEY gonur
  -S     : NONE
  --grep : NONE
KEY BMAC
  -S     : NONE
  --grep : NONE
KEY bmac
  -S     : NONE
  --grep : NONE
KEY Margiana
  -S     : NONE
  --grep : NONE
KEY margiana
  -S     : NONE
  --grep : NONE
KEY Turkmen
  -S     : NONE
  --grep : NONE
KEY turkmen
  -S     : NONE
  --grep : NONE
KEY 土库曼
  -S     : NONE
  --grep : NONE
KEY 哥诺尔
  -S     : 4f701d7697acaee494d308ef6b31c7bc2c86795a|2026-12-05 17:57:59 +0800|Initial commit: TianDao Adjudication Ephemeris Verification Code
  --grep : NONE
KEY 哥诺尔德佩
  -S     : 4f701d7697acaee494d308ef6b31c7bc2c86795a|2026-12-05 17:57:59 +0800|Initial commit: TianDao Adjudication Ephemeris Verification Code
  --grep : NONE
KEY 马尔吉阿纳
  -S     : NONE
  --grep : NONE
```

> 全局最早内容命中：`4f701d7`（`Gonur`、`哥诺尔`、`哥诺尔德佩` 均在根提交出现）；`--grep` 只匹配提交信息，最早为 `3d76e0b`。

### S5 SHA-256（root commit `4f701d7` 版本）

```text
$ python -c "hashlib.sha256(git show 4f701d7:<path>)"   # Windows 无 sha256sum，等价
e3c219ae0cba8990a7e5abc7266bdee8744158ba9c7acf7a19a2867ae8ebc491  src/a3_zhongkang_eclipse.py  (20009 bytes)
7e5aee77a8b3f0d75c5482476652c21ae98ec7e08e6fbac8ccc43a4d0ffb7048  README.md  (12004 bytes)
e423f448ce95a337a8a4816f8041adf231b6d7ab2655ee0c6fb40c2a45da3340  data/zhongkang_grid.csv  (3965 bytes)
```

> SHA-256 由 Python `hashlib` 对 `git show` 字节计算（与 `sha256sum` 等价）；行 2 无锁定文件，故无 SHA-256。


