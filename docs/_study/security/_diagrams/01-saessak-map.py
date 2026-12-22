"""새싹농장의 지도: 사람과 기기, AWS 안의 프로그램과 자료, 코드가 지나는 길 (light/dark PNG).

스터디 전체가 이 지도를 쓴다. 다른 그림에서 덧그릴 때는 상자의 자리를 그대로 불러 쓴다.

    from importlib import import_module
    from _common import diagram
    base = import_module("01-saessak-map")

    def draw(d):
        base.draw(d)                         # 지도를 먼저 그린다
        x, y, w, h = base.BOX["api"][:4]     # 상자의 왼쪽 아래 자리와 크기
        d.box(x, y, w, h, "none", ec=d.P["accent"], lw=2.6)

    diagram("34-...", draw, **base.SIZE)
"""
from _common import diagram

SIZE = dict(w=12.4, h=7.0, ymax=56)
FONT = 11.6

# 이름: (왼쪽, 아래, 폭, 높이, 색, 글자)
BOX = {
    # 바깥: 사람과 기기
    "minji": (1.5, 32.6, 14, 6, "gray", "농장주 민지"),
    "junho": (1.5, 23.4, 14, 6, "gray", "작업자 준호"),
    "app": (20.5, 23.4, 13, 6, "blue", "휴대폰 앱"),
    "terminal": (20.5, 14.2, 13, 6, "blue", "트랙터 단말기"),
    # 위: 코드와 운영을 맡은 사람
    "devs": (1.5, 48.4, 14, 6, "gray", "개발자 다섯 명"),
    "github": (43, 48.4, 18, 6, "chip", "GitHub\n(코드와 배포)"),
    "sora": (78, 48.4, 16, 6, "gray", "운영 담당 소라"),
    # AWS 안, 쿠버네티스 안
    "web": (43, 32.6, 18, 6, "blue", "새싹농장 웹"),
    "api": (43, 23.4, 18, 6, "blue", "새싹농장 API"),
    "assistant": (43, 14.2, 18, 6, "blue", "농사 비서"),
    "batch": (43, 5.0, 18, 6, "blue", "밭 통계 배치"),
    # AWS 안, 쿠버네티스 밖
    "db": (76, 21.0, 19, 10.8, "green", "밭과 작업 기록\n(데이터베이스)"),
}

# 묶음: (왼쪽, 아래, 폭, 높이)
GROUP = {
    "aws": (37.6, 0.8, 60.6, 43.8),
    "k8s": (40.4, 3.0, 23.2, 39.2),
}


def side(key, where):
    """화살표를 댈 자리. where는 left, right, top, bottom."""
    x, y, w, h = BOX[key][:4]
    return {"left": (x - 0.4, y + h / 2), "right": (x + w + 0.4, y + h / 2),
            "top": (x + w / 2, y + h + 0.4), "bottom": (x + w / 2, y - 0.4)}[where]


def draw(d):
    P = d.P
    d.box(*GROUP["aws"], P["bg"], ec=P["dim"], r=0.04)
    d.box(*GROUP["k8s"], P["bg"], ec=P["edge"], r=0.04)
    d.text(96.6, 42.6, "AWS", size=FONT, color=P["dim"], ha="right")
    d.text(52, 40.5, "쿠버네티스", size=FONT - 0.8, color=P["dim"])

    for x, y, w, h, color, label in BOX.values():
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, label, size=FONT)

    def link(a, b):
        d.arrow(*a, *b, color=P["dim"], lw=1.6)

    link(side("minji", "right"), side("web", "left"))
    link(side("junho", "right"), side("app", "left"))
    link(side("app", "right"), side("api", "left"))
    link(side("terminal", "right"), (42.6, 24.6))
    link(side("web", "bottom"), side("api", "top"))
    link((49.4, 23.0), (49.4, 20.6))         # 물음을 넘긴다
    link((54.6, 20.6), (54.6, 23.0))         # 기록을 찾고 일정을 등록한다
    link(side("api", "right"), side("db", "left"))
    link(side("batch", "right"), (75.6, 22.4))
    # 코드와 운영
    link(side("devs", "right"), side("github", "left"))
    link(side("github", "bottom"), (52, 42.8))
    d.text(53.4, 46.4, "배포", size=FONT - 1, color=P["dim"], ha="left")
    link(side("sora", "bottom"), (86, 45.0))
    d.text(87.4, 46.6, "운영", size=FONT - 1, color=P["dim"], ha="left")


if __name__ == "__main__":
    diagram("01-saessak-map", draw, **SIZE)
