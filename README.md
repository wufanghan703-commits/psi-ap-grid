# psi-ap-grid — ψ(x;q,a) 网格数据（q = 3..105，10¹⁰ ≤ x ≤ 10¹²）

这是为「4√x 网格证书」准备的第一层数据：把 `ψ(x;q,a) = Σ_{n≤x, n≡a (mod q)} Λ(n)` 在区间
[10¹⁰, 10¹²] 上按 10⁹ 的步长逐点算出，覆盖 q = 3..105 的全部剩余类 a（含非互素类，便于交叉核对）。

## 数据

| 文件 | 说明 |
|---|---|
| `data/psi_ap_grid.jsonl.gz` | 每行 `{"q":q,"x":hi,"s":[...]}`，`s[a]` = ψ(x;q,a)（累积值，float64，保留 6 位小数）；共 ~103×1000 行 |
| `data/stats.json` | 每个 q 的 `max_a |ψ(x;q,a) − x/φ(q)| / (4√x)` 与全局最大值 |

x 取值：10¹⁰+10⁹, 10¹⁰+2·10⁹, …, 10¹²（1000 个点）。

## 方法

`build/PsiGrid.cs`（C#，由 PowerShell `Add-Type` 编译）实现分段筛：

1. 先筛出 ≤ 10⁶ 的基素数（任何 ≤ 10¹² 的合数都有 ≤ 10⁶ 的因子）；
2. 对每个 4×10⁶ 的分段，用基素数标记合数；
3. 对每个素数 n，对全部 q 执行 `s[q][n % q] += log n`；
4. 最后补上素数幂 `p^e` 的贡献。

`build/worker2.ps1` 按 chunk 调用 `Window(lo,hi,qs)` 并写 JSONL；`scripts/aggregate.py` 把 8 个 worker 的分片合并成累积网格并计算统计。

## 校验（已通过）

- ψ(10⁶) = **999586.60**（与真值一致）；
- ψ(10¹⁰+10⁹) − ψ(10¹⁰) = 99,998,742（≈10⁹）；
- 对 q=3，三个剩余类之和 = q=1 的 ψ 总量；
- 全部网格点上 `|ψ(x;q,a) − x/φ(q)| / (4√x)` 的最大值见 `data/stats.json`，应 < 1.745（BMOBR 2018 Thm 1.9 的理论上界），否则说明计算有误。

## 复现

```powershell
$tmp = Join-Path $env:TEMP 'gcert'; New-Item -ItemType Directory -Force $tmp
Copy-Item build\*.cs $tmp; Copy-Item build\worker2.ps1 $tmp
# 8 个 worker，各 125 个 1e9 分片
.\run_all.ps1
python scripts/aggregate.py
```

## 限制

- 累积使用 float64，不是严格区间算术；要得到 Lean 可核验的证书，还需要把每个区间转成有理端点并补上误差控制。
- 本仓库只提供数据与生成器，**不构成证明**：`ψ(x;q,a)` 的精确值无法直接用于 Lean 核验（单文件 2 MiB 限制、格点数量 10⁷ 量级），真正的证书需要 Task670 那种「块内曲线拟合 + guardCell」结构，并依赖 L 零点数据。
- 本仓库数据可用于：交叉核对 BMOBR 表的实际误差分布、为将来的证书提供端点和反例检测。

## 许可

生成器代码 MIT。数据可自由使用，注明来源即可。
