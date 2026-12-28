"""3장 5절: 힘이 모자랄 때 서버를 키우는 세 방법. 더 좋은 한 대, 베낀 서버, 쪼갠 서버 (light/dark PNG)."""
from _common import diagram


def server(d, x, y, w, h, name, held, hot=False):
    P = d.P
    d.box(x, y, w, h, P["purple"], ec=P["accent"] if hot else None, lw=2.0 if hot else 1.2)
    d.text(x + w / 2, y + h - 2.4, name, size=9.5)
    d.box(x + 1.4, y + 1.2, w - 2.8, h - 5.4, P["blue"], lw=1.0)
    d.text(x + w / 2, y + 1.2 + (h - 5.4) / 2, held, size=9.5)


def draw(d):
    P = d.P
    for x, w, title in ((1, 30, "더 좋은 한 대로 바꾸기"), (33, 32, "베낀 서버 더하기"), (67, 32, "쪼개서 나눠 담기")):
        d.box(x, 1, w, 32, P["chip"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)
        d.text(x + w / 2, 30, title, size=11)
    d.text(16, 36.4, "수직 확장", size=10.5, color=P["dim"])
    d.text(66, 36.4, "수평 확장", size=10.5, color=P["dim"])
    for x1, x2 in ((1, 31), (33, 99)):
        d.ax.plot([x1, x1, x2, x2], [34, 34.7, 34.7, 34], color=P["edge"], lw=1.0)

    server(d, 2.6, 9.5, 10.6, 11, "서버", "회원\n30만")
    d.arrow(13.6, 15, 16.6, 15)
    server(d, 17.2, 5, 12.4, 20, "더 큰 서버", "회원\n30만", hot=True)

    server(d, 41, 17, 16, 9.6, "원본", "회원 30만")
    server(d, 34.6, 2.8, 13.8, 9.6, "사본", "회원 30만", hot=True)
    server(d, 49.6, 2.8, 13.8, 9.6, "사본", "회원 30만", hot=True)
    d.arrow(46, 16.6, 41.8, 13)
    d.arrow(52, 16.6, 56.2, 13)

    for i in range(3):
        server(d, 68.4 + i * 9.9, 8.5, 9.4, 13, f"서버 {i + 1}", "회원\n10만", hot=True)


diagram("03-scale-up-out", draw, w=10, h=3.8, xmax=100, ymax=38)
