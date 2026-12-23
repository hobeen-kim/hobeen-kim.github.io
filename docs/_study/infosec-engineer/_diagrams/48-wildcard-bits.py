"""CH48 3절 와일드카드 마스크 0.0.0.31의 마지막 수를 비트로. 앞의 세 비트만 견준다 (light/dark PNG)."""
from _common import fields

COMPARE = 3  # 와일드카드가 0인 비트의 수


def row(n, hot):
    """n을 여덟 비트로 편다. 견주는 비트에는 테두리를 두른다."""
    bits = f"{n:08b}"
    return [(b, 1, "accent" if hot and i < COMPARE else ("gray" if i >= COMPARE else "blue")) for i, b in enumerate(bits)]


fields("48-wildcard-bits", [
    row(31, False),
    row(160, True),
    row(166, True),
    row(23, True),
], bits=8, w=8.6, size=12, ruler=False,
    side=["와일드카드 31", "목록에 적은 160", "166: 앞이 같다, 걸린다", "23: 앞이 다르다, 안 걸린다"])
