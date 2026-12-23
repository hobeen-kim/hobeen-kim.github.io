"""CH77 3절 넘겨준 권한이 거둘 때 함께 사라지는지: GRANT OPTION과 ADMIN OPTION (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 41
W, H = 20, 6.4
PANELS = [
    (1.0, "WITH GRANT OPTION", "객체 권한(SELECT, INSERT 등)", False),
    (51.0, "WITH ADMIN OPTION", "시스템 권한과 역할", True),
]


def draw(d):
    P = d.P
    for x, title, what, stays in PANELS:
        d.box(x, 1.0, 48, 39.0, P["chip"])
        d.text(x + 24, 36.6, title, size=SIZE + 0.5, weight="bold")
        d.text(x + 24, 33.0, what, size=SIZE - 0.5, color=P["dim"])
        bx, cx = x + 4, x + 4 + W / 2
        for name, y, color in (("관리자", 23.0, "purple"), ("소라", 13.0, "gray"), ("준호", 3.0, "gray")):
            gone = name == "소라" or (name == "준호" and not stays)
            d.box(bx, y, W, H, P["bg"] if gone else P[color],
                  ec=P["orange"] if gone else (P["accent"] if name == "준호" else None),
                  lw=2.4 if name == "준호" or gone else 1.2)
            d.text(cx, y + H / 2, name, size=SIZE)
        d.arrow(cx, 22.6, cx, 19.8)
        d.arrow(cx, 12.6, cx, 9.8)
        d.text(bx + W + 1.6, 16.2, "관리자가 거두었다", size=SIZE - 0.5, ha="left", color=P["orange"])
        d.text(bx + W + 1.6, 6.2, "그대로 남는다" if stays else "함께 사라진다", size=SIZE - 0.5, ha="left",
               color=P["accent"] if stays else P["orange"], weight="bold")
        d.text(cx + 1.4, 11.2, "소라가 주었다", size=SIZE - 1.5, ha="left", color=P["dim"])
        d.text(cx + 1.4, 21.2, "관리자가 주었다", size=SIZE - 1.5, ha="left", color=P["dim"])


diagram("77-grant-chain", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
