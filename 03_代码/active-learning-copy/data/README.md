# 数据目录说明

本目录用于放置 TTA-Cluster-G 复现所需的预处理数据（数据集体积较大，未随归档包复制）。

## 期望结构

```text
data/
├─ gen_apigraph_drebin/
│  ├─ 2012-01to2012-12_selected.npz
│  ├─ 2013-01_selected.npz
│  ├─ 2013-02_selected.npz
│  ├─ ...
│  └─ 2018-12_selected.npz
└─ gen_androzoo_drebin_f32/
   ├─ 2019-01to2019-12_selected.npz
   ├─ 2020-01_selected.npz
   ├─ ...
   └─ 2021-12_selected.npz
```

## 文件格式

每个 `.npz` 文件由 `numpy.load` 读取，至少包含：

- `X_train`：特征矩阵，dtype float32；
- `y_train`：家族/类别标签（0 为良性，非 0 为恶意家族编号）；
- `y_mal_family`：恶意样本家族标签。

APIGraph 使用的数据集目录名为 `gen_apigraph_drebin`；AndroZoo 使用 `gen_androzoo_drebin_f32`。
