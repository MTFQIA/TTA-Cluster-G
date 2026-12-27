# 03 代码说明

`active-learning-copy/` 是运行 TTA-Cluster-G 所需的源码快照（顶层 Python 源文件和 `environment.yml`），包括：

| 文件 | 作用 |
|---|---|
| `relabel.py` | 主动学习主循环：数据加载、月度评估、TTA、选样、warm-start |
| `tta_cluster.py` | 簇辅助测试时适配（临时簇头 + anchor 联合训练、shuffle/anchor_only 分支） |
| `selector_cluster_cap.py` | 簇上限伪损失选样实现（含 `plan_with_structure`、`capped_fill` 等） |
| `model.py`, `train.py`, `losses.py`, `samplers.py`, `data.py`, `utils.py`, `common.py` | 基础 HCC 模型、训练、损失、采样与数据读取 |
| `selector_pseudo_loss.py`, `selector_simple.py`, `selector_def.py`, `xgboost_wrapper.py` | 伪损失选择与通用基线选择器支持模块 |
| `environment.yml`, `README.md` | 环境与原始项目说明 |

## 运行入口

推荐通过 `04_实验脚本/` 下的 PowerShell 脚本运行；也可以直接在 `active-learning-copy/` 目录下调用 `relabel.py`，参数见 `relabel.py --help` 或 `04_实验脚本/` 的脚本。

## 数据放置

数据集文件体积较大，不随包复制。请把预处理后的 `.npz` 文件按下面结构放到 `active-learning-copy/data/`：

```text
data/
├─ gen_apigraph_drebin/
│  ├─ 2012-01to2012-12_selected.npz
│  ├─ 2013-01_selected.npz
│  └─ ... 2018-12_selected.npz
└─ gen_androzoo_drebin_f32/
   ├─ 2019-01to2019-12_selected.npz
   ├─ 2020-01_selected.npz
   └─ ... 2021-12_selected.npz
```

每个 `.npz` 包含 `X_train`、`y_train`、`y_mal_family` 三个数组。具体来源与说明见 `active-learning-copy/data/README.md`。

## 代码中的开关

`relabel.py` 与 TTA-Cluster-G 直接相关的参数：

- `--tta_cluster`：启用簇辅助 TTA；
- `--tta_epochs` / `--tta_lr` / `--tta_batch` / `--tta_anchor_batch` / `--tta_anchor_w`：TTA 训练参数；
- `--tta_shuffle_lab`：随机打乱簇标签（早期消融）；
- `--tta_anchor_only`：去掉簇辅助（去 A；BCD）；
- `--tta_reset`：临时适配并在评估/选样后恢复模型与 CPU/CUDA RNG（D）；
- `--tta_guard_ratio`：方向性接受闸门阈值（C；0 表示关闭，最终版为 2）；
- `--tta_save_scores`：保存 TTA 前/后的逐样本阳性分数（诊断用）。

## 第三方代码与引用

基础模型与训练代码基于 Chen et al. (USENIX Security 2023) 的公开实现；详见包根目录 `NOTICE.md` 与 `active-learning-copy/README.md`。本包已移除与 TTA-Cluster-G 无关的旧选择器分支与参数。
