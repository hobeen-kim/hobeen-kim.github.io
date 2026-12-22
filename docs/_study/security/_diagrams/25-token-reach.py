"""토큰 하나가 닿던 범위: 하려던 일은 한 칸, 통하던 일은 아홉 칸 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    cols = ("스테이징", "운영", "다른 프로젝트")
    rows = ("도메인을 붙이고 뗀다", "설정을 바꾼다", "볼륨을 지운다")
    x0, w, h, gap = 27, 23, 6.2, 1.2
    top = 23.2
    d.text(x0 + (3 * w + 2 * gap) / 2, top + 5.6, "어디에", size=11, color=P["dim"])
    d.text(11.5, top + 1.8, "무슨 일을", size=11, color=P["dim"])
    for c, name in enumerate(cols):
        d.text(x0 + c * (w + gap) + w / 2, top + 1.8, name, size=11.5, weight="bold")
    for r, name in enumerate(rows):
        y = top - (r + 1) * h - r * gap
        d.text(11.5, y + h / 2, name, size=11.5, weight="bold")
        for c in range(3):
            x = x0 + c * (w + gap)
            need, hit = (r, c) == (0, 1), (r, c) == (2, 1)
            d.box(x, y, w, h, P["green"] if need else P["brown"],
                  ec=P["accent"] if need else (P["orange"] if hit else None), lw=2.4 if need or hit else 1.1, r=0.02)
            d.text(x + w / 2, y + h / 2, "하려던 일" if need else ("지워진 볼륨" if hit else "통한다"), size=11)


diagram("25-token-reach", draw, w=9.6, h=3.2, ymax=31)
