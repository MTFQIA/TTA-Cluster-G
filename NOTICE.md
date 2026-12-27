# 第三方代码与引用说明

本归档包中的 `03_代码/active-learning-copy/` 基础实现基于以下公开工作及代码：

- Yizheng Chen, Zhoujie Ding, David Wagner. *Continuous Learning for Android Malware Detection*. USENIX Security 2023. 论文：https://arxiv.org/abs/2302.04332
- 原始代码/数据说明见 `03_代码/active-learning-copy/README.md`（保留原作者的 README 与引用信息）。

本归档在原基础上进行了针对 TTA-Cluster-G 的修改与扩展，主要包括：

- 新增 `tta_cluster.py`（簇辅助测试时适配）；
- 在 `relabel.py` 中加入 TTA-Cluster-G 的月度适配、方向性接受闸门、临时重置与 CPU/CUDA RNG 恢复；
- 新增 `selector_cluster_cap.py`（簇上限伪损失选样），替换并清理与本方法无关的旧选择器分支与参数；
- 清理旧文件与不相关模块名称，并将实验脚本改为包内相对路径。

使用与再分发时请遵循上游仓库的许可证与使用条款；如原仓库未附许可证文件，请先向原作者/仓库确认许可条件。APIGraph 与 AndroZoo 数据集未包含在本归档包中，其获取与使用须遵循数据集各自的许可与访问条款。
