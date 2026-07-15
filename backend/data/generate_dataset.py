"""UCI 음악 메타데이터 스타일의 가상 데이터셋 생성 스크립트.

시드가 고정되어 있어 언제 실행해도 같은 데이터가 생성된다.

산출물:
- music_metadata.csv  : 10,000행 (track_id,title,artist,album,genre,year,duration_sec)
- duplicate_pairs.csv : 같은 곡의 변형(중복) 쌍 정답지 (track_id_a,track_id_b)
"""

import csv
import random
from pathlib import Path

SEED = 42
N_TOTAL = 10_000
N_DUPLICATES = 800

ADJECTIVES = [
    "midnight", "golden", "broken", "electric", "silent", "crimson", "lonely",
    "dancing", "burning", "frozen", "wild", "gentle", "neon", "fading",
    "rising", "velvet", "hollow", "shining", "distant", "secret",
]
NOUNS = [
    "love", "dream", "river", "fire", "heart", "city", "star", "rain",
    "road", "summer", "shadow", "ocean", "memory", "night", "light",
    "storm", "garden", "echo", "horizon", "wind",
]
GENRES = [
    "rock", "pop", "jazz", "hiphop", "electronic",
    "classical", "rnb", "folk", "metal", "indie",
]
FIRST_NAMES = [
    "luna", "max", "aria", "leo", "nova", "kai", "mia", "finn", "zoe", "ash",
    "ruby", "dean", "iris", "cole", "jade", "rex", "lila", "owen", "nina", "seth",
]
LAST_NAMES = [
    "park", "stone", "rivers", "kim", "blake", "frost", "moon", "hayes",
    "cruz", "lane", "fox", "reed", "wolf", "vance", "york", "gray",
    "bell", "nash", "holt", "pike",
]
TITLE_SUFFIXES = [
    " (remastered)", " (live)", " - single version", " (radio edit)",
    " (acoustic)", " (deluxe mix)",
]


def make_title(rng: random.Random) -> str:
    pattern = rng.randrange(4)
    adj, noun, noun2 = rng.choice(ADJECTIVES), rng.choice(NOUNS), rng.choice(NOUNS)
    if pattern == 0:
        return f"the {adj} {noun}"
    if pattern == 1:
        return f"{adj} {noun}"
    if pattern == 2:
        return f"{noun} of {noun2}"
    return f"{adj} {noun} {noun2}"


def make_artist(rng: random.Random) -> str:
    pattern = rng.randrange(3)
    if pattern == 0:
        return f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
    if pattern == 1:
        return f"the {rng.choice(ADJECTIVES)} {rng.choice(NOUNS)}s"
    return f"dj {rng.choice(FIRST_NAMES)}"


def make_variant(rng: random.Random, base: dict) -> dict:
    """같은 곡의 '중복' 레코드: 제목/아티스트 표기가 조금씩 다르다."""
    variant = dict(base)
    transforms = rng.sample(range(5), k=rng.randrange(1, 4))
    if 0 in transforms:
        variant["title"] = base["title"] + rng.choice(TITLE_SUFFIXES)
    if 1 in transforms:
        variant["title"] = variant["title"].upper()
    if 2 in transforms:
        variant["artist"] = base["artist"] + f" feat. {rng.choice(FIRST_NAMES)}"
    if 3 in transforms:
        variant["duration_sec"] = base["duration_sec"] + rng.randrange(-5, 6)
    if 4 in transforms:
        variant["album"] = "greatest hits"
    return variant


def main() -> None:
    rng = random.Random(SEED)
    out_dir = Path(__file__).parent

    # 1) 유니크한 (title, artist) 조합으로 원곡 생성
    n_base = N_TOTAL - N_DUPLICATES
    seen: set[tuple[str, str]] = set()
    base_rows: list[dict] = []
    while len(base_rows) < n_base:
        title, artist = make_title(rng), make_artist(rng)
        if (title, artist) in seen:
            continue
        seen.add((title, artist))
        base_rows.append(
            {
                "title": title,
                "artist": artist,
                "album": f"{rng.choice(ADJECTIVES)} {rng.choice(NOUNS)}",
                "genre": rng.choice(GENRES),
                "year": rng.randrange(1970, 2025),
                "duration_sec": rng.randrange(90, 421),
            }
        )

    # 2) 일부 원곡의 변형(중복) 레코드 추가 + 정답 쌍 기록
    duplicated_bases = rng.sample(base_rows, N_DUPLICATES)
    pairs: list[tuple[dict, dict]] = []
    all_rows = list(base_rows)
    for base in duplicated_bases:
        variant = make_variant(rng, base)
        all_rows.append(variant)
        pairs.append((base, variant))

    # 3) 섞은 뒤 track_id 부여
    rng.shuffle(all_rows)
    for i, row in enumerate(all_rows, start=1):
        row["track_id"] = f"T{i:05d}"

    fields = ["track_id", "title", "artist", "album", "genre", "year", "duration_sec"]
    with open(out_dir / "music_metadata.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(all_rows)

    with open(out_dir / "duplicate_pairs.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["track_id_a", "track_id_b"])
        for a, b in pairs:
            writer.writerow([a["track_id"], b["track_id"]])

    print(f"music_metadata.csv: {len(all_rows)}행")
    print(f"duplicate_pairs.csv: {len(pairs)}쌍")


if __name__ == "__main__":
    main()
