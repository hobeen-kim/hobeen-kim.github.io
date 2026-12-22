"""CH14 3절 토큰의 kid를 본 앱이 키를 찾는 순서 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def node(x, y, w, h, label, fc, ec=None, size=10.5):
        d.box(x, y, w, h, P[fc], ec=P[ec] if ec else None, lw=1.6 if ec else 1.4)
        d.text(x + w / 2, y + h / 2, label, size=size)

    node(2, 34, 96, 6.4, "그 키로 서명을 확인한다", "chip", "accent")
    node(2, 2, 96, 6.4, "거절한다", "chip", "orange")

    node(2, 17, 21, 8.4, "기억한 목록에\n이 kid가 있는가", "blue")
    node(32, 17, 19, 8.4, "방금 다시\n읽었는가", "blue")
    node(60, 17, 14, 8.4, "목록을\n다시 읽는다", "gray")
    node(83, 17, 15, 8.4, "이제 있는가", "blue")

    # 가로: 다음 물음으로
    d.arrow(23.6, 21.2, 31.4, 21.2)
    d.text(27.5, 23.2, "아니오", size=9.5)
    d.arrow(51.6, 21.2, 59.4, 21.2)
    d.text(55.5, 23.2, "아니오", size=9.5)
    d.arrow(74.6, 21.2, 82.4, 21.2)

    # 위: 키를 찾았다
    for x in (12.5, 90.5):
        d.arrow(x, 25.9, x, 33.5)
        d.text(x + 1.2, 29.6, "예", size=9.5, ha="left")

    # 아래: 거절
    d.arrow(41.5, 16.5, 41.5, 8.9, color=P["orange"])
    d.text(42.7, 12.8, "예", size=9.5, ha="left")
    d.arrow(90.5, 16.5, 90.5, 8.9, color=P["orange"])
    d.text(91.7, 12.8, "아니오", size=9.5, ha="left")


diagram("14-unknown-kid", draw, w=10.5, h=4.4, ymax=42)
