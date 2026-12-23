"""CH24 3절 참조 모니터를 보안 커널이 만들고 TCB가 그것을 품는 관계 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(20, 1, 60, 41, P["chip"], ec=P["edge"], lw=1.6)
    d.text(50, 38.8, "TCB: 보안 정책을 지키는 데 쓰이는 것 전체", size=12.5)
    d.box(32, 13, 36, 21.5, P["blue"], lw=1.6)
    d.text(50, 31.4, "보안 커널: 실제로 만든 것", size=12)
    d.box(37, 15.5, 26, 11.5, P["purple"], ec=P["accent"], lw=2.4)
    d.text(50, 21.2, "참조 모니터(개념)\n모든 접근을 검사한다", size=12)

    for i, name in enumerate(["CPU와\n메모리 보호", "펌웨어", "로그인\n프로그램", "감사 기록"]):
        x = 22.5 + i * 14.2
        d.box(x, 3, 12.6, 7.4, P["gray"])
        d.text(x + 6.3, 6.7, name, size=10.5)

    d.box(1, 16.2, 13, 10, P["gray"])
    d.text(7.5, 21.2, "주체\n(프로세스)", size=12)
    d.box(86, 16.2, 13, 10, P["green"])
    d.text(92.5, 21.2, "객체\n(파일)", size=12)
    d.arrow(14.4, 21.2, 36.6, 21.2)
    d.arrow(63.4, 21.2, 85.6, 21.2)


diagram("24-tcb", draw, w=11, h=4.8, ymax=43)
