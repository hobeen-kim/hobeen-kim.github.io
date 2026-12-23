"""CH14 2절 키의 상태: KISA 암호 키 관리 안내서(2014)의 여섯 상태 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.6, 45
X = {"준비": 10.5, "운영": 36.5, "정지": 62.5, "폐기": 89, "위험": 36.5, "사고": 89}
TOP, LOW = 28.5, 7
BW, BH = 15, 6.8


def draw(d):
    P, ax = d.P, d.ax
    h, v = BW / 2, BH / 2

    def node(name, y, color):
        d.box(X[name] - h, y - v, BW, BH, P[color])
        d.text(X[name], y, name, size=13)

    for name, color in (("준비", "gray"), ("운영", "green"), ("정지", "blue"), ("폐기", "gray")):
        node(name, TOP, color)
    node("위험", LOW, "brown")
    node("사고", LOW, "brown")

    for a, b, label in (("준비", "운영", "쓰기 시작"), ("운영", "정지", "기간이 끝남"), ("정지", "폐기", "더 쓸 일 없음")):
        d.arrow(X[a] + h, TOP, X[b] - h, TOP)
        d.text((X[a] + X[b]) / 2, TOP + 5.6, label, size=10.5)
    d.path([(X["준비"], TOP + v), (X["준비"], 41), (X["폐기"], 41), (X["폐기"], TOP + v)])
    d.text(50, 43, "한 번도 쓰지 않음", size=10.5)

    rail = 17.8                                      # 어느 상태에서든 샜다고 의심되면 내려온다
    for name in ("준비", "정지"):
        ax.plot([X[name]] * 2, [TOP - v, rail], color=P["orange"], lw=1.8, zorder=4)
    ax.plot([X["준비"], X["정지"]], [rail, rail], color=P["orange"], lw=1.8, zorder=4)
    d.arrow(X["운영"], TOP - v, X["위험"], LOW + v, color=P["orange"])
    d.text(X["운영"] + 12.5, rail - 3.4, "샜다고 의심됨", size=10.5)
    d.arrow(X["위험"] + h, LOW, X["사고"] - h, LOW, color=P["orange"])
    d.text(62.5, LOW + 2.2, "샌 키를 지움", size=10.5)
    d.arrow(X["폐기"], TOP - v, X["사고"], LOW + v, color=P["orange"])
    d.text(X["폐기"] - 1.6, 17.8, "샜던 것이\n뒤늦게 드러남", size=10.5, ha="right")


diagram("14-key-states", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
