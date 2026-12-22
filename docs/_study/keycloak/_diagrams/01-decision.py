"""CH01 5절 우리 서비스에 Keycloak이 필요한지 묻는 세 질문 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    questions = [
        "앱이 하나이고,\n로그인 방법도\n한두 가지인가",
        "판을 올리고\nDB를 돌볼\n사람이 있는가",
        "요금, 자료 위치,\n고쳐 쓰기 가운데\n걸리는 것이 있는가",
    ]
    answers = [("프레임워크의\n로그인으로 충분", "gray"), ("맡기는 제품", "brown"), ("맡기는 제품과\n견줘 본다", "brown")]
    turns, passes = ("예", "아니오", "아니오"), ("아니오", "예", "예")
    w, gap, x0 = 19.5, 5.6, 1.5
    for i, q in enumerate(questions):
        x = x0 + (w + gap) * i
        d.box(x, 22, w, 13, P["chip"], ec=P["accent"], lw=1.8)
        d.text(x + w / 2, 28.5, q, size=10.8)
        name, color = answers[i]
        d.box(x + 1.2, 2, w - 2.4, 9, P[color])
        d.text(x + w / 2, 6.5, name, size=10.6)
        d.arrow(x + w / 2, 21.4, x + w / 2, 11.6)
        d.text(x + w / 2 + 1.2, 16.4, turns[i], size=10, color=P["dim"], ha="left")
        nx = x + w + gap
        d.arrow(x + w + 0.5, 28.5, nx - 0.5, 28.5)
        d.text(x + w + gap / 2, 31, passes[i], size=10, color=P["dim"])
    x = x0 + (w + gap) * 3
    d.box(x, 23.5, 98.5 - x, 10, P["purple"])
    d.text((x + 98.5) / 2, 28.5, "직접 운영하는 제품\n(Keycloak)", size=11.2)


diagram("01-decision", draw, w=10.6, h=3.95, ymax=37.3)
