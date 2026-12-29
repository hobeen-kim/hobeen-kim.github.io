"""58장 2절: 부탁이 API 서버 안에서 지나는 네 단계. 앞의 둘은 고쳐서 받고 뒤의 둘은 돌려보낸다 (light/dark PNG)."""
from _common import diagram

STEPS = [
    ("모르는 칸\n버리기", "dyas: 14"),
    ("빈칸\n채우기", "days: 7"),
    ("칸마다\n검사", "days: 400"),
    ("칸끼리\n규칙(CEL)", "csv, 14일"),
]


def draw(d):
    P = d.P
    d.box(0.5, 18, 11, 10, P["gray"])
    d.text(6, 23, "부탁", size=11)
    d.box(16, 12.5, 69, 25, P["chip"])
    d.text(50.5, 34.8, "API 서버", size=11)
    xs = [18, 35, 52, 69]
    for i, (x, (name, ex)) in enumerate(zip(xs, STEPS)):
        d.box(x, 18, 14, 10, P["purple"])
        d.text(x + 7, 23, name, size=10.2)
        if i:
            d.arrow(x - 2.8, 23, x - 0.4, 23)
        if i == 0:
            d.arrow(x + 7, 17.6, x + 7, 7.4, color=P["dim"], ls="--")
            d.text(x + 7, 4.6, f"{ex}\n조용히 사라진다", size=9.2, color=P["dim"])
        elif i == 1:
            d.arrow(x + 7, 7.4, x + 7, 17.6, color=P["dim"], ls="--")
            d.text(x + 7, 4.6, f"{ex}\n기본값이 들어온다", size=9.2, color=P["dim"])
        else:
            d.arrow(x + 7, 17.6, x + 7, 7.4, color=P["orange"])
            d.text(x + 7, 4.6, f"{ex}\n거절", size=9.2, color=P["orange"])
    d.arrow(12, 23, 17.6, 23)
    d.box(90, 18, 9.5, 10, P["brown"])
    d.text(94.7, 23, "etcd", size=10.5)
    d.arrow(83.4, 23, 89.6, 23)


diagram("58-checks", draw, w=11.5, h=4.4, ymax=39)
