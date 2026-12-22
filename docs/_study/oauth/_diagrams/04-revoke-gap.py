"""CH04 4절 연결을 끊은 뒤에도 토큰이 통하는 틈 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    start, cut, end, right = 27, 47, 77, 97      # 10:00, 10:02, 10:05, 그 뒤
    rows = (
        (17.6, "수확일지가\n새 토큰 받기", ((start, cut, "green", "받는다"), (cut, right, "gray", "못 받는다"))),
        (10.0, "인가 서버에\n물어보는 API", ((start, cut, "green", "통과"), (cut, right, "gray", "거절"))),
        (2.4, "스스로\n확인하는 API", ((start, cut, "green", "통과"), (cut, end, "brown", "끊었는데도 통과"),
                                    (end, right, "gray", "거절"))),
    )
    h = 5.2
    for y, name, spans in rows:
        d.text(13, y + h / 2, name, size=10)
        for x1, x2, color, label in spans:
            hot = color == "brown"
            d.box(x1 + 0.25, y, x2 - x1 - 0.5, h, P[color], ec=P["orange"] if hot else None, lw=1.8 if hot else 1.1, r=0.02)
            d.text((x1 + x2) / 2, y + h / 2, label, size=10)
    for x, t in ((start, "10:00\n토큰을 받음"), (cut, "10:02\n연결을 끊음"), (end, "10:05\n토큰이 만료됨")):
        d.ax.plot([x, x], [1.0, 24.4], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=0.5)
        d.text(x, 27.0, t, size=10)


diagram("04-revoke-gap", draw, w=10.5, h=3.15, ymax=30)
