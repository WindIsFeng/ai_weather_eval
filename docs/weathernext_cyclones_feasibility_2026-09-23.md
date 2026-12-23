# WeatherNext Cyclones 接入可行性（2026-09-23）

**执行进展：** 已下载 2023–2024 年全部四个每日起报周期的集合成员和集合均值文件（5,848 个），并完成与 IBTrACS 最佳路径的初步配对验证；见 [数据清单](../data/manifests/wnc_weatherlab_2023_2024.md)与[结果简报](../reports/wnc_2023_2024_best_track.md)。

## 数据范围

Google Weather Lab 提供 WeatherNext Cyclones（WN-C）的历史 CSV/ATCF 轨迹产品。
这些文件包含风暴位置、强度和风圈属性。当前归档仅含轨迹表，不含用于网格场验证的预报场。

资料来源包括 [Nature 论文](https://www.nature.com/articles/s41586-026-10953-2)、[Google 的 Weather Lab 文档](https://developers.google.com/weathernext/guides/weatherlab)、[开源模型仓库](https://github.com/google-deepmind/weathernext)及下述原始文件抽查。

## 可直接复用的数据

- Weather Lab 提供约 2023 年至今的热带气旋历史预测、集合成员和集合均值，格式为 CSV 或 ATCF；论文明确称有 WN-C 回报预测和业务运行预测。
- 已直接从 Google 下载 [2024-10-07 00 UTC 的 FNV3P2 集合 CSV](https://deepmind.google.com/science/weatherlab/download/cyclones/FNV3P2/ensemble/paired/csv/FNV3P2_2024_10_07T00_00_paired.csv)及[集合均值 CSV](https://deepmind.google.com/science/weatherlab/download/cyclones/FNV3P2/ensemble_mean/paired/csv/FNV3P2_2024_10_07T00_00_paired.csv)，分别为 1,040,479 和 25,780 字节，SHA-256 分别为 `02a21e2ac13b9bf3afbfeb804abda2b72db1f790053af8f82bdb67149d782da6` 和 `0249395376e293fec45ad2fcad754afb4570b9be01aba20e50a797eb01c2fc67`。
- 集合文件有 3,993 行、50 个 `sample` 值（0–49）、4 个 `track_id`；集合均值有 85 行，`sample=-1`。每行的粒度为**起报时刻 × ATCF 风暴编号 × 成员 × 有效时刻**，包含经纬度、最低气压（hPa）、最大持续风速（kt）、最大风速半径与 34/50/64 kt 四象限风圈半径（km）。样例有少量风圈半径空值，各成员轨迹长度不同。文件只含轨迹表，不含 `u10`、`v10` 或高空网格场。
- [2023-09-15 00 UTC 的集合 CSV](https://deepmind.google.com/science/weatherlab/download/cyclones/FNV3P2/ensemble/paired/csv/FNV3P2_2023_09_15T00_00_paired.csv)可下载，但比 2024 样例多 `lead_time_hours` 一列；`sample` 格式也有差异。下载适配器应按列名解析并容忍这个可选字段。另对 2022-09-28 的 FNV3P2 文件、2025-10-28 的 `OPER` 文件进行了 HTTP 探测，均返回 200；这只是单点可用性证据，不代表全年无缺档。
- 两份历史样例的文件头标注 CC BY 4.0。Google 文档也将历史预测列为 CC BY 4.0；实时资料适用单独条款。研究使用须保留来源与许可信息。

## 数据使用限制

- WN-C 的 `Vmax` 是 1 分钟最大持续风速，与 ERA5 网格 `u10/v10` 极值的定义不同。
  普通 WeatherNext 2/3 网格数据不能直接作为 WN-C 轨迹产品对应的预报场。
- WN-C 原文使用 2022 年作验证，2023–2024 年作回报预测测试，并按测试年前一年末训练。
  Weather Lab 的 `FNV3P2` 文件名未标注逐年的具体权重版本。
- 原文记录 ECMWF 分析资料约在标准时次后 6.5 h 可用。文件中的 `init_time` 表示名义起报时刻，
  无法单凭该字段推断业务预报的实际发布时间。
- CSV 的 `track_id` 使用 ATCF 编号，项目风暴键为 IBTrACS `SID`。
  两套标识的匹配依据见[配对简报](../reports/wnc_2023_2024_best_track.md)和
  [NOAA 字段文档](https://www.ncei.noaa.gov/sites/g/files/anmtlf171/files/2025-02/IBTrACS_v04r01_column_documentation.pdf)。
- 成员轨迹时长不一，集合均值也可能早于部分成员终止。原文在集合均值风暴存活率低于 30% 时终止该轨迹。
  `paired` 文件对虚警风暴的覆盖尚未确认，成员缺测也不能直接解释为风暴消散。
- 原文的路径和强度主评估限于热带或副热带风暴，项目的[沿海目录](methodology.md)还保留热带后与温带化阶段。
  该目录按已发生的沿海接触事件筛选，不能单独用于估计所有风暴的沿海虚警率。
