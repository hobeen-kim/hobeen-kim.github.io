"""CH57 2절 반사와 증폭: 봇이 속인 질의, 정상 DNS 서버, 불어난 답 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 42
QUERY, ANSWER = 60, 3000
assert ANSWER / QUERY == 50


def draw(d):
    P = d.P

    def head(cx, name, sub):
        d.text(cx, 39.0, name, size=SIZE + 0.5, color=P["accent"])
        d.text(cx, 35.6, sub, size=SIZE - 1, color=P["dim"])

    head(8, "봇", "출발지를 속인다")
    head(50, "반사 서버", "감염되지 않은 정상 서버")
    head(92, "피해자", "묻지 않은 답을 받는다")

    ys = [27.0, 16.8, 6.6]
    mid = ys[1]
    for y in ys:
        d.box(1, y - 3.2, 14, 6.4, P["gray"], ec=P["orange"], lw=1.6)
        d.text(8, y, "봇", size=SIZE)
        d.box(41, y - 3.2, 18, 6.4, P["blue"])
        d.text(50, y, "DNS 서버", size=SIZE)
        d.arrow(15.4, y, 40.6, y, color=P["orange"], lw=1.2)
        d.arrow(59.4, y, 84.4, mid + (y - mid) * 0.3, color=P["orange"], lw=5.0)
    d.box(85, mid - 5.5, 14, 11, P["blue"])
    d.text(92, mid, "web", size=SIZE)

    d.text(28, ys[0] + 2.2, f"질의 {QUERY}바이트", size=SIZE)
    d.text(28, ys[0] - 2.4, "출발지: web으로 속임", size=SIZE - 1, color=P["dim"])
    d.text(74, ys[0] + 2.6, f"답 {ANSWER:,}바이트", size=SIZE)


diagram("57-reflection", draw, w=10.6, h=4.5, ymax=YMAX)
