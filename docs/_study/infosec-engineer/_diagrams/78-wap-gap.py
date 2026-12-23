"""CH78 5절 WAP 게이트웨이에서 드러나는 평문과 지금의 TLS (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 40
W, H = 20, 7.4


def draw(d):
    P = d.P
    # 위: WAP 1.x
    d.text(1.4, 36.6, "WAP", size=SIZE + 0.5, weight="bold", ha="left")
    for x, name, color in ((1.4, "휴대전화", "gray"), (40, "WAP 게이트웨이", "chip"), (78.6, "웹 서버", "blue")):
        d.box(x, 24.4, W, H, P[color], ec=P["orange"] if name.startswith("WAP") else None,
              lw=2.4 if name.startswith("WAP") else 1.2)
        d.text(x + W / 2, 24.4 + H / 2, name, size=SIZE)
    for x1, x2, name in ((22.0, 39.4, "WTLS"), (60.6, 78.0, "TLS")):
        d.arrow(x1, 28.1, x2, 28.1, style="<|-|>")
        d.text((x1 + x2) / 2, 31.0, name, size=SIZE, weight="bold", color=P["accent"])
    d.arrow(50, 19.8, 50, 23.8, color=P["orange"])
    d.text(50, 17.6, "풀었다가 다시 암호화하는 사이 평문", size=SIZE, color=P["orange"])

    d.ax.plot([1.4, 98.6], [13.6, 13.6], color=P["edge"], lw=1.0, ls=":")
    # 아래: 지금
    d.text(1.4, 10.8, "지금", size=SIZE + 0.5, weight="bold", ha="left")
    for x, name, color in ((1.4, "휴대전화", "gray"), (78.6, "웹 서버", "blue")):
        d.box(x, 1.2, W, H, P[color])
        d.text(x + W / 2, 1.2 + H / 2, name, size=SIZE)
    d.arrow(22.0, 4.9, 78.0, 4.9, style="<|-|>")
    d.text(50, 7.8, "TLS", size=SIZE, weight="bold", color=P["accent"])


diagram("78-wap-gap", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
