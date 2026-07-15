# 2단계: 어텐션 메커니즘 구현
import math

import torch
import torch.nn.functional as F


def scaled_dot_product_attention(
    Q: torch.Tensor, K: torch.Tensor, V: torch.Tensor, causal: bool = False
) -> tuple[torch.Tensor, torch.Tensor]:
    """Attention(Q, K, V) = softmax(QKᵀ / √d) V

    Q, K, V: (L, d)
    반환: (출력 (L, d), 어텐션 가중치 (L, L))
    """
    L, d = Q.shape

    # ① 유사도 점수 (L, L) — √d로 스케일링
    scores = ...  # TODO: Q @ K.T / math.sqrt(d)

    # ② 인과 마스크: 미래 위치(위삼각)를 -inf로
    if causal:
        ...  # TODO: torch.triu(..., diagonal=1) 마스크 + masked_fill

    # ③ softmax → 가중 평균
    weights = ...  # TODO: F.softmax(scores, dim=-1)
    output = ...   # TODO: weights @ V

    return output, weights


# 자가 테스트 (채점 시에는 실행되지 않습니다)
if __name__ == "__main__":
    torch.manual_seed(0)
    L, d = 5, 8
    Q, K, V = torch.randn(L, d), torch.randn(L, d), torch.randn(L, d)

    out, w = scaled_dot_product_attention(Q, K, V)
    print(f"출력: {tuple(out.shape)}, 가중치: {tuple(w.shape)}")
    print(f"가중치 행 합 (모두 1이어야 함): {w.sum(dim=-1)}")

    out_c, w_c = scaled_dot_product_attention(Q, K, V, causal=True)
    print(f"\ncausal 가중치 (위삼각이 0이어야 함):\n{w_c.round(decimals=2)}")

    # PyTorch 내장 구현과 비교
    ref = F.scaled_dot_product_attention(Q, K, V, is_causal=True)
    print(f"\n내장 구현과 일치: {torch.allclose(out_c, ref, atol=1e-5)}")
