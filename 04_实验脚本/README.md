# 04 实验脚本说明

本目录提供按相对路径运行的复现脚本，默认从本包根目录解析代码位置：

- 代码：`../03_代码/active-learning-copy`
- Python：由 `-Python` 指定，默认 `python`

## 文件

| 文件 | 用途 |
|---|---|
| `run_tta_androzoo.ps1` | 运行 AndroZoo 单 seed / 单配置 |
| `run_tta_apigraph.ps1` | 运行 APIGraph 单 seed / 单配置 |
| `run_final_3seeds.ps1` | 最终版（`-ResetTta 1 -GuardRatio 2 -SaveScores 1`）两数据集三 seed 串行复现 |

## 示例

在 PowerShell 中切换到本目录执行：

```powershell
# 最终版三 seed 全流程（输出默认写到 ../rerun_results）
.\run_final_3seeds.ps1 -Python python

# 单个 AndroZoo 运行
.\run_tta_androzoo.ps1 -Seed 1 -SaveDir ..\rerun_results\androzoo_seed1 -ResetTta 1 -GuardRatio 2 -SaveScores 1 -Python python

# 单个 APIGraph 运行
.\run_tta_apigraph.ps1 -Seed 1 -SaveDir ..\rerun_results\apigraph_seed1 -ResetTta 1 -GuardRatio 2 -SaveScores 1 -Python python
```

运行前请确认数据集已按要求放在 `../03_代码/active-learning-copy/data/` 下（见 `01_文档/02_实验协议与复现.md`）。

## 消融参数速查

| 配置 | 参数 |
|---|---|
| 最终版 ABCD | `-ResetTta 1 -GuardRatio 2 -SaveScores 1` |
| 无 TTA 基线 | `-NoTta 1` |
| 初始 TTA（A+B） | 不传 `-ResetTta` / `-GuardRatio` |
| 仅重置（关闭闸门） | `-ResetTta 1 -GuardRatio 0` |
| 关闭重置（仅闸门） | `-GuardRatio 2` |
| 阈值 ratio=1 / 3 | `-ResetTta 1 -GuardRatio 1` / `-ResetTta 1 -GuardRatio 3` |
| 去 A（BCD） | `-AnchorOnly 1 -ResetTta 1 -GuardRatio 2` |
| 去 B（ACD） | `-TtaAnchorW 0 -ResetTta 1 -GuardRatio 2` |
| 去 C（ABD） | `-ResetTta 1 -GuardRatio 0` |
