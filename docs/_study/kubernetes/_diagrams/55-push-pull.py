"""CH55 1절 밀어 넣기와 가져오기 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 위: CI가 밀어 넣는다
    d.text(2, 45.5, "CI가 밀어 넣는다", size=11, color=P["dim"], ha="left")
    d.box(3, 32, 17, 9, P["gray"])
    d.text(11.5, 36.5, "Git 저장소", size=11)
    d.box(34, 30.5, 20, 12, P["gray"])
    d.text(44, 39, "CI", size=11.5, weight="bold")
    d.box(37, 32.2, 14, 4, P["bg"], ec=P["orange"])
    d.text(44, 34.2, "운영의 열쇠", size=9.8)
    d.box(68, 29, 29, 15, P["chip"])
    d.text(82.5, 41.4, "클러스터", size=10, color=P["dim"])
    d.box(73, 31.5, 19, 7, P["purple"])
    d.text(82.5, 35, "API 서버", size=11)
    d.arrow(20.6, 36.5, 33.4, 36.5)
    d.text(27, 38.7, "커밋 때마다", size=9.3, color=P["dim"])
    d.arrow(54.6, 35, 72.4, 35, color=P["orange"])
    d.text(61.3, 37.2, "apply", size=9.5, color=P["dim"])

    d.ax.plot([2, 98], [25, 25], color=P["edge"], lw=1, ls=":")

    # 아래: 클러스터가 가져온다
    d.text(2, 21.5, "클러스터가 가져온다", size=11, color=P["dim"], ha="left")
    d.box(3, 6.5, 17, 9, P["gray"])
    d.text(11.5, 11, "Git 저장소", size=11)
    d.box(40, 2, 57, 18, P["chip"])
    d.text(68.5, 17.3, "클러스터", size=10, color=P["dim"])
    d.box(44, 6.5, 21, 8, P["green"])
    d.text(54.5, 10.5, "맞추는 프로그램", size=11)
    d.box(73, 6.5, 19, 8, P["purple"])
    d.text(82.5, 10.5, "API 서버", size=11)
    d.arrow(43.4, 11, 20.6, 11)
    d.text(30.3, 13.2, "읽어 온다", size=9.5, color=P["dim"])
    d.arrow(65.6, 12, 72.4, 12)
    d.arrow(72.4, 9, 65.6, 9, ls="--")
    d.text(69, 14.2, "맞춘다", size=9.3, color=P["dim"])
    d.text(69, 6.6, "본다", size=9.3, color=P["dim"])


diagram("55-push-pull", draw, w=11, h=5.4, ymax=48)
