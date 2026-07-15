# 1단계 정답 풀이
import torch

torch.manual_seed(0)
w = torch.randn(4, 2)

x = torch.arange(12).reshape(3, 4).float()
row_sums = x.sum(dim=1)
col_means = x.mean(dim=0)
scaled = x * 10
proj = x @ w

print("x:\n", x)
print("row_sums:", row_sums)
print("col_means:", col_means)
print("proj shape:", proj.shape)

torch.save(
    {"x": x, "row_sums": row_sums, "col_means": col_means, "scaled": scaled, "proj": proj},
    "results.pt",
)
print("results.pt 저장 완료!")
