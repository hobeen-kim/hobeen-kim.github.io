"""3장 3절: 네임스페이스는 보이는 것을, cgroup은 쓰는 양을 나눈다. 커널은 함께 쓴다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 1.5, 97, 44, P["chip"])
    d.text(4, 42.6, "서버", size=11, ha="left")

    for x, name in ((4, "컨테이너 (장부)"), (51.5, "컨테이너 (farm-api)")):
        d.box(x, 15, 44.5, 25, P["blue"])
        d.text(x + 22.25, 37, name, size=11)
        d.box(x + 2.5, 18, 19, 15.5, P["bg"])
        d.text(x + 12, 30.2, "리눅스 네임스페이스", size=10.5, color=P["accent"])
        d.text(x + 12, 23.6, "보이는 것을 나눈다\n프로세스, 주소, 파일", size=9.5)
        d.box(x + 23, 18, 19, 15.5, P["bg"])
        d.text(x + 32.5, 30.2, "cgroup", size=10.5, color=P["violet"])
        d.text(x + 32.5, 23.6, "쓰는 양을 나눈다\nCPU, 메모리", size=9.5)
        d.arrow(x + 22.25, 14.6, x + 22.25, 10.4)

    d.box(4, 3.6, 92, 6.4, P["gray"], ec=P["accent"], lw=2.6)
    d.text(50, 6.8, "커널 하나를 모두가 함께 쓴다", size=11)


diagram("03-two-walls", draw, w=11, h=5.1, ymax=47)
