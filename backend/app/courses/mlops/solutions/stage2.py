# 2단계 정답 풀이
import torch
import torch.nn as nn


class MusicEmbedder(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        vectors = self.embedding(x)
        mask = (x != 0).unsqueeze(-1).float()
        summed = (vectors * mask).sum(dim=1)
        count = mask.sum(dim=1).clamp(min=1)
        return summed / count


if __name__ == "__main__":
    model = MusicEmbedder(vocab_size=100, embed_dim=32)
    x = torch.randint(1, 100, (4, 12))
    print(f"출력 형태: {tuple(model(x).shape)}")
