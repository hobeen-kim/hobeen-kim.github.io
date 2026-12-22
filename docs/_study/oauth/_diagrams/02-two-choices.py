"""CH02 3절 상태를 두는 곳과 증표를 보내는 방법은 따로 고른다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(15, 42.6, "상태를 어디에 두나", size=11, color=P["accent"])
    d.text(65, 46.6, "증표를 어떻게 보내나", size=11, color=P["orange"])
    d.ax.plot([31, 99], [44.6, 44.6], color=P["orange"], lw=1.6)
    d.ax.plot([28.6, 28.6], [2, 36], color=P["accent"], lw=1.6)

    cols = [(31, "쿠키로", "브라우저가 저절로 붙인다"), (66, "헤더로", "프로그램이 직접 적는다")]
    for x, head, sub in cols:
        d.text(x + 16.5, 42.0, head, size=11.5)
        d.text(x + 16.5, 38.8, sub, size=10, color=P["dim"])

    rows = [
        (20, "서버에 적어 둔다", "증표에는 번호만 있다",
         ("세션 ID를 담은 쿠키", "흔한 웹 로그인"),
         ("번호뿐인 토큰을 적은 헤더", "찾아봐야 아는 토큰")),
        (2, "증표에 적는다", "내용과 서명이 있다",
         ("서명된 토큰을 담은 쿠키", "쿠키에 넣은 JWT"),
         ("서명된 토큰을 적은 헤더", "읽으면 아는 토큰, JWT")),
    ]
    for y, head, sub, *cells in rows:
        d.text(15, y + 9.8, head, size=11.5)
        d.text(15, y + 6.4, sub, size=10, color=P["dim"])
        for (x, _, _), (a, b) in zip(cols, cells):
            d.box(x, y, 33, 16, P["gray"])
            d.text(x + 16.5, y + 10, a, size=11)
            d.text(x + 16.5, y + 5.8, b, size=10, color=P["dim"])


diagram("02-two-choices", draw, w=10.5, h=5.0, ymax=49)
