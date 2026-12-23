"""CH39 3절 컨테이너 둘 사이, 컨테이너와 커널 사이를 막는 네 장치 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 커널
    d.box(1, 1.2, 98, 6.6, P["gray"])
    d.text(50, 4.5, "호스트의 커널 하나", size=12.5)
    for x, name in ((1, "사진 보여 주기"), (63, "사진 크기 줄이기")):
        # 커널로 내려가는 문 둘
        d.box(x, 10.4, 36, 5.4, P["bg"], ec=P["accent"], lw=2.2)
        d.text(x + 19.5, 13.1, "seccomp: 허락한 시스템 호출만", size=11)
        d.box(x, 17.4, 36, 5.4, P["bg"], ec=P["accent"], lw=2.2)
        d.text(x + 19.5, 20.1, "capability: root의 힘 가운데 일부만", size=11)
        # 컨테이너
        d.box(x, 25.6, 36, 18.6, P["blue"])
        d.text(x + 18, 40.4, "컨테이너", size=11, color=P["text"])
        d.text(x + 18, 36.4, name, size=12.5, weight="bold")
        d.box(x + 3, 28.0, 30, 5.0, P["bg"], ec=P["accent"], lw=2.2)
        d.text(x + 18, 30.5, "cgroup: 메모리 512MB까지", size=11)
        d.arrow(x + 3.2, 25.3, x + 3.2, 8.2, lw=1.6)
    # 두 컨테이너 사이의 벽
    d.box(41, 25.6, 18, 18.6, P["bg"], ec=P["accent"], lw=2.2)
    d.text(50, 34.9, "namespace\n\n서로\n보이지 않는다", size=11.5)


diagram("39-four-walls", draw, w=11, h=5.0, ymax=46)
