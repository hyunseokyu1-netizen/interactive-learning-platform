# 2단계 정답 풀이
import math

import torch
import torch.nn.functional as F


def scaled_dot_product_attention(
    Q: torch.Tensor, K: torch.Tensor, V: torch.Tensor, causal: bool = False
) -> tuple[torch.Tensor, torch.Tensor]:
    L, d = Q.shape

    scores = Q @ K.T / math.sqrt(d)

    if causal:
        mask = torch.triu(torch.ones(L, L, dtype=torch.bool), diagonal=1)
        scores = scores.masked_fill(mask, float("-inf"))

    weights = F.softmax(scores, dim=-1)
    output = weights @ V

    return output, weights


if __name__ == "__main__":
    torch.manual_seed(0)
    L, d = 5, 8
    Q, K, V = torch.randn(L, d), torch.randn(L, d), torch.randn(L, d)

    out, w = scaled_dot_product_attention(Q, K, V)
    print(f"출력: {tuple(out.shape)}, 가중치 행 합: {w.sum(dim=-1)}")

    out_c, _ = scaled_dot_product_attention(Q, K, V, causal=True)
    ref = F.scaled_dot_product_attention(Q, K, V, is_causal=True)
    print(f"내장 구현과 일치: {torch.allclose(out_c, ref, atol=1e-5)}")
