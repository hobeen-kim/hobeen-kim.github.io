"""CH28 4절 처음 한 번은 파일로, 그 뒤로는 코드로 운영에 옮기는 두 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(1.5, 38.6, "처음 한 번: 빈 서버를 채운다", size=10.8, ha="left")
    d.box(1.5, 25, 18, 10, P["purple"])
    d.text(10.5, 30, "개발의\nsaessak Realm", size=10.2)
    d.box(31, 25, 18, 10, P["chip"])
    d.text(40, 30, "내보낸 파일\n(설정, 사용자)", size=10.2)
    d.box(56, 25, 18, 10, P["chip"])
    d.text(65, 30, "손질한 파일\n(키와 시험 사용자를 뺀다)", size=10.2)
    d.box(81, 25, 17.5, 10, P["purple"])
    d.text(89.7, 30, "운영의\nsaessak Realm", size=10.2)
    d.arrow(20, 30, 30.5, 30)
    d.text(25.2, 32.4, "export", size=9.4, color=P["dim"])
    d.arrow(49.5, 30, 55.5, 30)
    d.text(52.5, 32.4, "jq", size=9.4, color=P["dim"])
    d.arrow(74.5, 30, 80.5, 30)
    d.text(77.5, 32.4, "들여오기", size=9.4, color=P["dim"])

    d.ax.plot([1.5, 98.5], [21, 21], color=P["edge"], lw=1.0, ls=":")
    d.text(1.5, 17.6, "그 뒤로 되풀이해서: 코드를 두 곳에 적용한다", size=10.8, ha="left")
    d.box(31, 2.5, 18, 10, P["gray"])
    d.text(40, 7.5, "main.tf\n(코드 하나)", size=10.2)
    d.box(1.5, 2.5, 18, 10, P["purple"])
    d.text(10.5, 7.5, "개발의\nsaessak Realm", size=10.2)
    d.box(81, 2.5, 17.5, 10, P["purple"])
    d.text(89.7, 7.5, "운영의\nsaessak Realm", size=10.2)
    d.arrow(30.5, 7.5, 20, 7.5)
    d.text(25.2, 9.9, "개발 변수", size=9.4, color=P["dim"])
    d.arrow(49.5, 7.5, 80.5, 7.5)
    d.text(65, 9.9, "운영 변수", size=9.4, color=P["dim"])


diagram("28-two-roads", draw, w=10, h=4.1, ymax=41)
