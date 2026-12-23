"""CH52 2절 SNMP의 관리자와 에이전트, 161번과 162번 포트 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5


def draw(d):
    P = d.P

    # 관리자
    d.box(1.5, 2, 27, 39, P["blue"])
    d.text(15, 36.6, "관리자", size=SIZE + 1.5, weight="bold")
    d.text(15, 32.6, "log (192.168.20.30)", size=SIZE - 0.5)
    d.box(4, 5, 22, 9, P["chip"], ec=P["violet"], lw=2.2)
    d.text(15, 9.5, "162번(UDP)에서\n알림을 듣는다", size=SIZE)

    # 에이전트 둘
    def device(y, title, sub, port):
        d.box(66, y, 32.5, 18.5, P["gray"])
        d.text(82.2, y + 15.2, title, size=SIZE + 1, weight="bold")
        d.box(68, y + 2, 14, 10, P["chip"], ec=P["accent"] if port else None, lw=2.2 if port else 1.4)
        d.text(75, y + 7, sub, size=SIZE)
        d.box(84, y + 2, 12.5, 10, P["green"])
        d.text(90.2, y + 7, "MIB\n값의 목록", size=SIZE)

    device(22.5, "web 서버", "에이전트\n161번(UDP)", True)
    device(2, "스위치 SW1", "에이전트", False)

    # 묻고 답하기
    d.arrow(29.5, 32, 65, 32)
    d.text(47.2, 34.2, "묻는다 (GetRequest)", size=SIZE)
    d.arrow(65, 26.5, 29.5, 26.5, ls="--")
    d.text(47.2, 28.6, "답한다 (Response)", size=SIZE)
    # 알리기
    d.arrow(65, 9.5, 29.5, 9.5, color=P["violet"])
    d.text(47.2, 11.7, "먼저 알린다 (Trap)", size=SIZE)


diagram("52-snmp-structure", draw, w=11, h=4.8, ymax=43)
