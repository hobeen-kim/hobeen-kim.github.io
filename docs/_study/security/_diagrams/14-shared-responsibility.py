"""서비스에 따라 달라지는 책임의 경계: 직접 깐 DB, 맡긴 DB, 파일 저장소 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    cols = ((27, "EC2에 직접 깐 DB"), (51.5, "RDS에 맡긴 DB"), (76, "S3에 둔 파일"))
    w, h, gap = 22.5, 5.0, 0.9
    rows = (
        ("무엇을 넣어 두나", "우우우"),
        ("누가 무엇을 할 수 있나", "우우우"),
        ("누가 닿을 수 있나", "우우우"),
        ("DB 프로그램 고치기", "우A-"),
        ("운영체제 고치기", "우AA"),
        ("하드웨어, 전기, 건물", "AAA"),
    )
    top = 6 * (h + gap) + 1.0
    for x, t in cols:
        d.text(x + w / 2, top + 2.6, t, size=11, weight="bold")
    for i, (name, who) in enumerate(rows):
        y = top - (i + 1) * (h + gap) + gap
        d.text(24.6, y + h / 2, name, size=10.6, ha="right")
        for (x, _), c in zip(cols, who):
            if c == "-":
                d.box(x, y, w, h, P["bg"], lw=1.0)
                d.text(x + w / 2, y + h / 2, "해당 없음", size=10.2)
                continue
            ours = c == "우"
            d.box(x, y, w, h, P["blue"] if ours else P["chip"])
            d.text(x + w / 2, y + h / 2, "우리" if ours else "AWS", size=10.6)


diagram("14-shared-responsibility", draw, w=10.2, h=4.2, ymax=41)
