"""CH03 4절 OAuth가 정하는 단계와 정하지 않는 단계 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    steps = (
        ("앱이\n허락을 청한다", True, ""),
        ("허락하는 사람이\n누구인지 확인한다", False, "방법은 서비스가 고른다"),
        ("허락을 받아\n토큰을 내준다", True, ""),
        ("앱이 토큰을 붙여\nAPI를 부른다", True, ""),
        ("어느 자료까지\n내줄지 정한다", False, "규칙은 API가 정한다"),
    )
    w, gap, y, h = 16.4, 3.6, 5.6, 8.6
    for i, (label, inside, who) in enumerate(steps):
        x = 1.6 + i * (w + gap)
        d.box(x, y, w, h, P["purple"] if inside else P["chip"], ec=P["accent"] if inside else None,
              lw=1.8 if inside else 1.2)
        d.text(x + w / 2, y + h / 2, label, size=10)
        if who:
            d.text(x + w / 2, y - 2.6, who, size=9.4, color=P["dim"])
        if i < len(steps) - 1:
            d.arrow(x + w + 0.3, y + h / 2, x + w + gap - 0.3, y + h / 2)

    # 색이 뜻을 가르므로 범례를 둔다
    for x, color, ec, label in ((24, "purple", P["accent"], "OAuth가 정한다"),
                                (55, "chip", P["edge"], "OAuth가 정하지 않는다")):
        d.box(x, 18.6, 3.2, 2.2, P[color], ec=ec, lw=1.4)
        d.text(x + 4.6, 19.7, label, size=10, ha="left")


diagram("03-oauth-part", draw, w=10.5, h=2.35, ymax=22.4)
