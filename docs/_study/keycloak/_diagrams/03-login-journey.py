"""CH03 1절 로그인 요청이 토큰이 되기까지 거치는 부품 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    steps = [
        ("Realm", "어느 구역의\n일인가", "blue"),
        ("클라이언트", "어느 앱의\n요청인가", "blue"),
        ("인증 흐름", "무엇을 어떤\n순서로 확인하나", "purple"),
        ("세션", "로그인한 사실을\n어디에 적나", "brown"),
        ("클라이언트\n스코프와 매퍼", "무엇을\n담나", "green"),
        ("Realm의 키", "누가 만든\n토큰인가", "green"),
    ]
    w, gap, x0, y = 13.6, 2.6, 2.2, 13
    d.text(x0 + w * 1.0 + gap / 2, 33.4, "요청을 읽는다", size=10, color=P["dim"])
    d.text(x0 + (w + gap) * 2.5 + w / 2, 33.4, "사람을 확인한다", size=10, color=P["dim"])
    d.text(x0 + (w + gap) * 4.5 + w / 2, 33.4, "토큰을 만든다", size=10, color=P["dim"])
    for a, b in ((0, 1), (2, 3), (4, 5)):
        l, r = x0 + (w + gap) * a, x0 + (w + gap) * b + w
        d.ax.plot([l, r], [31.2, 31.2], color=P["edge"], lw=1.2)
    for i, (name, question, color) in enumerate(steps):
        x = x0 + (w + gap) * i
        d.box(x, y + 5, w, 11, P[color])
        d.text(x + w / 2, y + 10.5, name, size=11)
        d.text(x + w / 2, y - 0.4, question, size=9.6, color=P["dim"])
        if i:
            d.arrow(x - gap + 0.3, y + 10.5, x - 0.3, y + 10.5)
    d.text(x0 + w / 2, 4.4, "로그인 요청", size=10)
    d.arrow(x0 + w / 2, 6.2, x0 + w / 2, 9.6, color=P["edge"], lw=1.3)
    last = x0 + (w + gap) * 5 + w / 2
    d.text(last, 4.4, "서명된 토큰", size=10)
    d.arrow(last, 9.6, last, 6.2, color=P["edge"], lw=1.3)


diagram("03-login-journey", draw, w=11, h=4.1, ymax=36)
