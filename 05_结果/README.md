# 05 结果说明

本目录保存 TTA-Cluster-G 及其修补/消融实验的原始运行输出。

## 目录

| 目录 | 内容 |
|---|---|
| `01_最终版_ABCD/` | 最终版（ABCD，ratio=2 + 重置）AndroZoo_seed1–3、APIGraph_seed1–3 |
| `02_初始TTA/` | 初始 TTA-Cluster（无闸门/无重置）三 seed，以及 `早期消融/`（shuffle、anchor_only、anchor_w0） |
| `03_修补与消融_AndroZoo/` | 无 TTA、早期/当前仅重置、ratio=1、ratio=3（seed1–3）、noreset（seed1–3）、noA（seed1–3）、noB（seed1） |
| `04_修补与消融_APIGraph/` | 无 TTA、noA、noB、noguard、ratio=1（seed1） |
| `07_队列日志/` | 各实验队列的执行日志（完成时间与 exit code） |

## 文件格式

每个运行目录包含：

- `*_stat.csv`：`date, Total, TP, TN, FP, FN`（逐月混淆矩阵，报告指标据此计算）
- `*_family.csv`：`Month, New, Family, FNR, Cnt`
- `*.csv`：逐月 `TPR/TNR/FPR/FNR/ACC/PREC/F1`
- `*_sample.csv`、`*_sample_explanation.csv`：选样与选样统计
- `*_tta_scores.csv`：TTA 前/后逐样本阳性分数（`-SaveScores 1` 时）
- `run.log`、`*.log`、`progress.txt`：运行日志与完成标记

发布包中的运行日志已去除本机绝对路径（替换为 `<RUN_DIR>`、`<CODE_DIR>` 等占位符），旧方法名的日志标签已统一改为本方法的组件名称。

## 指标索引

- 人工阅读版：`01_文档/07_结果明细表.md`
- 机器可读版：`result_index.csv`
- 最终版汇总与对比：`01_文档/03_实验结果.md`；消融分析：`01_文档/04_消融与敏感性分析.md`
