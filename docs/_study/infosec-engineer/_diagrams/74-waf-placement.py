"""CH74 4절 웹 방화벽을 놓는 네 자리 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def user(y):
        d.box(22, y, 11, 7, P["gray"])
        d.text(27.5, y + 3.5, "손님", size=12)

    def server(y):
        d.box(81, y, 17, 7, P["blue"])
        d.text(89.5, y + 3.5, "웹 서버", size=12)

    def waf(x, y, w, h, label, ty):
        d.box(x, y, w, h, P["chip"], ec=P["accent"], lw=2.4)
        d.text(x + w / 2, ty, label, size=12, color=P["accent"], weight="bold")

    def name(y, s):
        d.text(2, y + 3.5, s, size=12.5, weight="bold", ha="left")

    # 리버스 프록시: 연결이 둘
    y = 49
    name(y, "리버스 프록시")
    user(y), server(y), waf(48, y, 18, 7, "웹 방화벽", y + 3.5)
    d.arrow(33.4, y + 3.5, 47.6, y + 3.5)
    d.arrow(66.4, y + 3.5, 80.6, y + 3.5)
    d.text(40.5, y + 5.8, "연결 1", size=10.5, color=P["dim"])
    d.text(73.5, y + 5.8, "연결 2", size=10.5, color=P["dim"])

    # 인라인: 연결 하나가 지나간다
    y = 36
    name(y, "인라인")
    user(y), server(y), waf(48, y - 0.5, 18, 9.5, "웹 방화벽", y + 6.8)
    d.arrow(33.4, y + 2.4, 80.6, y + 2.4)
    d.text(40.5, y + 4.7, "연결 하나", size=10.5, color=P["dim"])

    # 미러: 복사본만 본다
    y = 15
    name(y, "미러")
    user(y), server(y), waf(48, y + 11, 18, 6.4, "웹 방화벽", y + 14.2)
    d.box(48, y, 18, 7, P["bg"])
    d.text(57, y + 3.5, "스위치", size=12)
    d.arrow(33.4, y + 3.5, 47.6, y + 3.5)
    d.arrow(66.4, y + 3.5, 80.6, y + 3.5)
    d.arrow(57, y + 7.0, 57, y + 11.2, ls="--", lw=1.6)
    d.text(58.6, y + 9.1, "복사", size=10.5, color=P["dim"], ha="left")

    # 서버 내장형: 웹 서버의 모듈
    y = 2
    name(y, "서버 내장형")
    user(y)
    d.box(48, y - 1, 50, 9, P["blue"])
    d.text(88, y + 3.5, "웹 서버", size=12)
    waf(50, y + 0.4, 24, 6.2, "웹 방화벽 모듈", y + 3.5)
    d.arrow(33.4, y + 3.5, 47.6, y + 3.5)


diagram("74-waf-placement", draw, w=11.5, h=6.0, ymax=57)
