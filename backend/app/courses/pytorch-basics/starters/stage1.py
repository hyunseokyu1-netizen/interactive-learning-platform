# 1단계: 텐서 연산 기초
import torch

# 행렬곱에 사용할 가중치 (수정하지 마세요)
torch.manual_seed(0)
w = torch.randn(4, 2)

# ① torch.arange(12)를 (3, 4) 실수 텐서로
x = ...  # TODO

# ② 각 행의 합 → shape (3,)
row_sums = ...  # TODO (힌트: dim=1)

# ③ 각 열의 평균 → shape (4,)
col_means = ...  # TODO (힌트: dim=0)

# ④ 모든 원소에 10을 곱한 텐서 (브로드캐스팅)
scaled = ...  # TODO

# ⑤ x와 w의 행렬곱 → shape (3, 2)
proj = ...  # TODO (힌트: @ 연산자)

print("x:\n", x)
print("row_sums:", row_sums)
print("col_means:", col_means)
print("proj shape:", proj.shape if isinstance(proj, torch.Tensor) else proj)

torch.save(
    {"x": x, "row_sums": row_sums, "col_means": col_means, "scaled": scaled, "proj": proj},
    "results.pt",
)
print("results.pt 저장 완료!")
