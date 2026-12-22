"""CH20 5절 언제 보내느냐에 따라 민지가 기다리는 시간 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    left = 25

    def lane(y, name, parts, wait_end):
        d.text(11.5, y, name, size=10.5)
        x = left
        for label, w, color in parts:
            if color is None:            # 다른 스레드로 넘어가는 자리
                d.arrow(x, y, x + w - 0.6, y, lw=1.5, ls="--"); x += w; continue
            d.box(x, y - 2.6, w, 5.2, P[color]); d.text(x + w / 2, y, label, size=9.5); x += w + 0.5
        d.ax.plot([left, wait_end], [y - 4.2, y - 4.2], color=P["orange"], lw=2.4, solid_capstyle="butt")
        d.text(wait_end + 1, y - 4.2, "여기서 응답을 받는다", size=9, color=P["orange"], ha="left")

    login, commit, send = ("로그인 처리", 13, "purple"), ("DB 커밋", 9, "chip"), ("보내기", 30, "brown")
    lane(33.5, "이벤트를 받은\n자리에서", [login, send, commit], left + 53)
    lane(21, "DB 커밋 뒤에", [login, commit, send], left + 53)
    lane(8.5, "큐에 넣고 따로", [login, commit, (None, 7, None), ("보내기 (다른 스레드)", 30, "brown")], left + 22.5)
    d.ax.plot([left, left], [3, 37.5], color=P["edge"], lw=0.9, ls=(0, (3, 4)), zorder=0)


diagram("20-three-timings", draw, w=10.5, h=4.2, ymax=38.5)
