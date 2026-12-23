"""CH95 1절 정보통신망 안의 이용자와 정보통신서비스 제공자 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 34
Y, H = 10.4, 9.6


def draw(d):
    P = d.P
    d.box(1, 1, 98, 32, P["chip"], r=0.04)
    d.text(3.6, 30.0, "정보통신망", size=SIZE + 1, weight="bold", ha="left")
    d.box(33, 3.4, 63.6, 23.4, P["bg"], ec=P["accent"], lw=2.4, r=0.04)
    d.text(64.8, 23.8, "정보통신서비스 제공자", size=SIZE + 0.5, weight="bold", color=P["accent"])

    for x, w, color, name, note, role in (
            (4, 20, "gray", "민지의 휴대폰", None, "이용자"),
            (37, 23, "chip", "통신사", "길을 이어 준다", "전기통신사업자"),
            (70, 23, "blue", "새싹농장 web", "모종을 판다", "영리로 정보를 제공하는 자")):
        d.box(x, Y, w, H, P[color])
        cx = x + w / 2
        if note:
            d.text(cx, Y + 6.4, name, size=SIZE, weight="bold")
            d.text(cx, Y + 3.1, note, size=SIZE - 0.5)
        else:
            d.text(cx, Y + H / 2, name, size=SIZE, weight="bold")
        d.text(cx, 7.0, role, size=SIZE - 0.5)
    d.arrow(24.4, Y + H / 2, 36.6, Y + H / 2)
    d.arrow(60.4, Y + H / 2, 69.6, Y + H / 2)


diagram("95-who-is-who", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
