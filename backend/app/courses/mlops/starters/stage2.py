# 2단계: Embedding 신경망 정의
import torch
import torch.nn as nn


class MusicEmbedder(nn.Module):
    """토큰 id 시퀀스 (B, L) → 곡 임베딩 벡터 (B, embed_dim)"""

    def __init__(self, vocab_size: int, embed_dim: int):
        super().__init__()
        # TODO: padding_idx=0 인 nn.Embedding을 만드세요
        self.embedding = ...

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (B, L) LongTensor, 0은 패딩
        vectors = self.embedding(x)  # (B, L, D)

        # TODO: 패딩(0)을 제외한 평균 풀링을 구현하세요
        # 힌트: mask = (x != 0).unsqueeze(-1).float()
        #       합산 후 실제 토큰 개수로 나누기 (clamp(min=1)로 0 나눗셈 방지)
        ...


# 자가 테스트 (채점 시에는 실행되지 않습니다 — 클래스 정의는 위에 두세요)
if __name__ == "__main__":
    model = MusicEmbedder(vocab_size=100, embed_dim=32)
    x = torch.randint(1, 100, (4, 12))
    out = model(x)
    print(f"입력 {tuple(x.shape)} → 출력 {tuple(out.shape)}")  # (4, 12) → (4, 32)

    # 패딩 마스킹 검증: 패딩을 붙여도 결과가 같아야 합니다
    a = model(torch.tensor([[5, 7, 3]]))
    b = model(torch.tensor([[5, 7, 3, 0, 0, 0]]))
    print(f"패딩 불변: {torch.allclose(a, b, atol=1e-5)}")
