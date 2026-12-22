"""CH10 4절 브라우저의 쿠키와 서버의 세션이 저마다 끝나는 때 (light/dark PNG)."""
from _common import diagram

CASES = [
    # 이름, 쿠키의 끝, 세션의 끝, 10분 뒤, 한 시간 뒤
    ("그냥 로그인", 34, 58, False, False),
    ("Remember me를\n고름", 99, 58, True, False),
    ("Remember me를 고름\n(유휴 14일로 늘림)", 99, 99, True, True),
]
START, CLOSE, TEN, IDLE, HOUR = 25, 34, 43, 58, 80


def draw(d):
    P, ax = d.P, d.ax
    top = 46.0
    for x, s, c in ((CLOSE, "브라우저를\n닫는다", "dim"), (TEN, "10분 뒤\n다시 연다", "text"),
                    (IDLE, "30분이\n지난다", "dim"), (HOUR, "한 시간 뒤\n다시 연다", "text")):
        ax.plot([x, x], [1.5, top - 2.6], color=P["edge"], lw=1.1, ls=(0, (3, 3)), zorder=1)
        d.text(x, top, s, size=9.8, color=P[c])

    for i, (name, cookie, session, ten, hour) in enumerate(CASES):
        y = 34.6 - i * 14.6
        d.text(1.5, y + 2.4, name, size=10.4, ha="left")
        for end, dy, color, label in ((cookie, 3.6, "gray", "쿠키"), (session, 0, "purple", "세션")):
            d.box(START, y + dy, end - START, 2.9, P[color])
            d.text(START + 0.9, y + dy + 1.45, label, size=9.2, ha="left")
        for x, ok in ((TEN, ten), (HOUR, hour)):
            d.box(x - 6.2, y - 4.3, 12.4, 3.2, P["bg"], ec=P["accent"] if ok else P["orange"], lw=1.2)
            d.text(x, y - 2.7, "바로 들어간다" if ok else "로그인 화면", size=9.2,
                   color=P["accent"] if ok else P["orange"])


diagram("10-cookie-session", draw, w=11, h=4.9, ymax=49)
