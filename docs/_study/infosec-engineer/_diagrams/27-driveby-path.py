"""CH27 2절 페이지 하나를 열었을 때 경유지를 거쳐 유포지까지 가는 길 (light/dark PNG)."""
from _common import diagram

HOPS = [
    (24, "협회 누리집", "www.agri-assoc", "blue"),
    (43.5, "스크립트", "stat.press-bundle", "brown"),
    (63, "다른 주소로 넘김", "img.flower-mall", "brown"),
    (82.5, "공격 페이지와\n실행 파일", "dl.fontkit", "brown"),
]
W, Y, H = 16.5, 20, 11


def draw(d):
    P = d.P
    d.ax.set_ylim(6.5, 39.5)
    d.box(1, Y, 15, H, P["gray"])
    d.text(8.5, Y + H / 2, "직원의 PC\n(브라우저)", size=11)
    for i, (x, what, host, color) in enumerate(HOPS):
        d.box(x, Y, W, H, P[color])
        d.text(x + W / 2, Y + 6.9, what, size=10.5)
        d.text(x + W / 2, Y + 2.4, host, size=9.5, color=P["text"])
        if i:
            d.arrow(HOPS[i - 1][0] + W + 0.2, Y + H / 2, x - 0.2, Y + H / 2, color=P["orange"])
    d.arrow(16.3, Y + H / 2, 23.7, Y + H / 2)
    d.text(20, Y + H / 2 + 2.6, "연다", size=10)
    # 유포지에서 PC로 내려오는 실행 파일
    d.path([(82.5 + W / 2, Y - 0.2), (82.5 + W / 2, 9), (8.5, 9), (8.5, Y - 0.2)], color=P["orange"])
    d.text(47, 11.6, "악성코드가 내려와 실행된다", size=10.5)
    # 묶음 이름
    def brace(x1, x2, name):
        y = Y + H + 2.6
        d.ax.plot([x1, x1, x2, x2], [y - 1.2, y, y, y - 1.2], color=P["edge"], lw=1.4)
        d.text((x1 + x2) / 2, y + 2.8, name, size=11.5)
    brace(24, 63 + W, "경유지: 넘겨주는 곳")
    brace(82.5, 82.5 + W, "유포지: 내려 주는 곳")


diagram("27-driveby-path", draw, w=11.5, h=3.5, ymax=41)
