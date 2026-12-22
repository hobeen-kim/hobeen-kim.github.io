"""비밀값을 코드에 적을 때와 실행할 때 받을 때, 비밀값이 닿는 곳의 차이 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽: 코드에 적는다
    d.text(24, 35.6, "코드에 적으면", size=12.5, weight="bold")
    d.box(11, 25.6, 26, 6.6, P["blue"])
    d.text(24, 28.9, "저장소의 코드\n(비밀값이 들어 있다)", size=10.5)
    for x, name in ((1.5, "개발자의\n노트북"), (13, "빌드 로그"), (24.5, "컨테이너\n이미지"), (36, "협력사")):
        d.box(x, 9.6, 10.5, 7.2, P["brown"])
        d.text(x + 5.25, 13.2, name, size=10.2)
        d.arrow(24, 25.2, x + 5.25, 17.3, color=P["orange"])
    d.text(24, 5.0, "코드가 가는 곳마다 비밀값도 따라간다", size=10.5)

    d.ax.plot([49.8, 49.8], [3, 37], color=P["edge"], lw=1, ls=(0, (4, 4)))

    # 오른쪽: 실행할 때 받는다
    d.text(75.5, 35.6, "실행할 때 받으면", size=12.5, weight="bold")
    d.box(54, 25.6, 19, 6.6, P["blue"])
    d.text(63.5, 28.9, "저장소의 코드\n(이름만 있다)", size=10.5)
    d.box(54, 9.6, 19, 7.2, P["green"])
    d.text(63.5, 13.2, "운영 중인\n새싹농장 API", size=10.5)
    d.box(82, 9.6, 16, 7.2, P["purple"])
    d.text(90, 13.2, "비밀값 보관소", size=10.5)
    d.arrow(63.5, 25.2, 63.5, 17.3)
    d.text(65, 21.2, "배포", size=10, ha="left")
    d.arrow(81.6, 13.2, 73.4, 13.2)
    d.text(77.5, 15.4, "뜰 때 받는다", size=9.6)
    d.text(75.5, 5.0, "바꿀 곳이 한 군데이고, 받아 간 기록이 남는다", size=10.5)


diagram("08-where-secrets-live", draw, w=10.4, h=3.9, ymax=38)
