"""로그인이 지나는 길의 네 자리와, 저마다 공격자에게 넘어가는 것 (light/dark PNG).

07-passkey-covers.py가 draw(d, passkey=True)로 같은 그림을 다시 쓴다.
"""
from _common import diagram

W, STEP = 13.4, 16.6
SIZE = dict(w=11, h=4.5, ymax=45)
# 방법, 넘어가는 것, Passkey를 요구하면 막히는가
METHODS = (
    ("1 번호 중계", "번호", True),
    ("2 승인 폭탄", "승인", True),
    ("3 기기 코드", "코드", False),
    ("4 중간자 피싱", "세션", True),
    ("5 세션 훔치기", "세션", False),
    ("6 창구 속이기", "새 열쇠", False),
)


def left(i):
    return 1.5 + i * STEP


def draw(d, passkey=False):
    P, ax = d.P, d.ax
    hand = "지문을 댄다. 적을 것도 누를 것도 없다\n(남의 코드를 넣는 화면은 그대로다)" if passkey else "사람이 번호를 적고, 승인을 누르고,\n코드를 넣는다"
    places = (
        ("손에서", 0, 3, hand, "gray"),
        ("사이에서", 3, 1, "로그인 서버가\n세션을 내준다", "purple"),
        ("뒤에서", 4, 1, "브라우저가\n세션을 쓴다", "blue"),
        ("옆에서", 5, 1, "창구가 잃은\n열쇠를 바꿔 준다", "chip"),
    )
    top, ph = 32.6, 7.0
    for name, col, span, label, color in places:
        x, w = left(col), W + (span - 1) * STEP
        d.text(x + w / 2, 42.6, name, size=11, weight="bold")
        d.box(x, top, w, ph, P[color])
        d.text(x + w / 2, top + ph / 2, label, size=10)
    for col in (3, 4):
        d.arrow(left(col) - STEP + W + 0.4, top + ph / 2, left(col) - 0.4, top + ph / 2)

    my, mh = 17.2, 5.2
    d.box(1.5, 2.6, 96.4, 6.0, P["brown"], ec=P["orange"], lw=1.8)
    d.text(49.7, 5.6, "공격자의 브라우저가 그 사람으로 로그인돼 있다", size=10.8)
    for i, (name, thing, blocked) in enumerate(METHODS):
        x = left(i)
        cx = x + W / 2
        cut = passkey and blocked
        if cut:
            d.arrow(cx, top - 0.3, cx, my + mh + 3.6, color=P["orange"])
            ax.plot([cx - 4.4, cx + 4.4], [my + mh + 2.7] * 2, color=P["accent"], lw=4.0, solid_capstyle="round", zorder=6)
            d.box(x, my, W, mh, P["bg"], ec=P["edge"], lw=1.0)
            d.text(cx, my + mh / 2, name, size=10.2, color=P["dim"])
        else:
            d.arrow(cx, top - 0.3, cx, my + mh + 0.3, color=P["orange"])
            d.text(cx + 1.0, (top + my + mh) / 2, thing, size=9.8, ha="left")
            d.box(x, my, W, mh, P["brown"])
            d.text(cx, my + mh / 2, name, size=10.2)
            d.arrow(cx, my - 0.3, cx, 9.0, color=P["orange"])


if __name__ == "__main__":
    diagram("07-login-places", draw, **SIZE)
