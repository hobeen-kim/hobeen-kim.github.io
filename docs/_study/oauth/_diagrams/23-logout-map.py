"""CH23 3절 로그아웃을 누른 뒤 남는 것: 앱의 세션, 인가 서버의 세션, 이미 나간 토큰 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(14, 62.6, "민지의 브라우저", size=11.5)
    d.text(51, 62.6, "저마다의 서버에 있는 세션", size=11.5)
    d.text(87, 62.6, "이미 나간 토큰", size=11.5)
    d.box(2, 2, 24, 58, P["gray"])
    # 앱 셋을 묶는 테두리: 인가 서버에 묻는 화살표가 셋 모두에서 나온다
    d.ax.plot([34, 68, 68, 34, 34], [19.6, 19.6, 60, 60, 19.6], color=P["edge"], lw=1.1, ls=(0, (4, 3)))

    rows = [
        (46, "새싹농장 웹", "blue", True),
        (34, "밭 통계 사이트", "blue", False),
        (22, "수확일지", "blue", False),
        (3.5, "인가 서버", "purple", False),
    ]
    for y, name, color, gone in rows:
        line = P["orange"] if gone else P["accent"]
        d.box(4.5, y + 2.2, 19, 5.6, P["chip"], ec=line if gone else None)
        d.text(14, y + 5, f"{name}의 쿠키", size=10)
        d.box(36, y, 30, 10, P[color])
        d.text(44.5, y + 5, name, size=11)
        d.box(53.5, y + 2.2, 11, 5.6, P["chip"], ec=line if gone else None)
        d.text(59, y + 5, "민지", size=10.5, color=P["dim"] if gone else None)
        d.arrow(24.2, y + 5, 35.2, y + 5, color=line, ls="--" if gone else "-")
        d.text(29.8, y + 7, "지워짐" if gone else "그대로", size=9.5, color=line if gone else P["dim"])
        if color == "blue":
            d.box(77, y + 2.2, 20, 5.6, P["chip"])
            d.text(87, y + 5, "액세스 토큰", size=10)
            d.ax.plot([69, 76.2], [y + 5, y + 5], color=P["edge"], lw=1.2, ls=":")
    d.text(51, 57.9, "로그아웃을 누른 곳", size=9.5, color=P["orange"])
    d.arrow(51, 19.2, 51, 14.2, color=P["edge"], lw=1.4)
    d.text(53, 16.8, "로그인할 때 한 번만 묻는다", size=9.5, color=P["dim"], ha="left")
    d.text(87, 17.4, "세션을 지워도\n만료될 때까지 통한다", size=9.5, color=P["dim"])


diagram("23-logout-map", draw, w=10.5, h=6.8, ymax=65)
