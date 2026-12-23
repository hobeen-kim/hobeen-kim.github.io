"""CH94 2절 유출의 원인을 세 물음으로 가르는 흐름과 먼저 볼 기록 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 52
QH, STEP = 7.6, 13.4
ASKS = [
    ("밖의 사람이\n뚫고 들어왔나", "해킹", "웹과 DB의 로그,\n방화벽의 기록"),
    ("안의 사람이\n일부러 빼냈나", "내부자의 고의", "접속기록과\n내려받은 내역"),
    ("사람이 잘못\n보내거나 올렸나", "업무 과실", "보낸 메일, 올린 글과\n받은 사람"),
]


def draw(d):
    P = d.P

    def leaf(y, name, logs):
        d.box(45, y, 20, QH, P["brown"], ec=P["orange"])
        d.text(55, y + QH / 2, name, size=SIZE + 0.5, weight="bold")
        d.ax.plot([65.6, 70.4], [y + QH / 2] * 2, color=P["edge"], lw=1.3, zorder=1)
        d.box(71, y, 28, QH, P["chip"])
        d.text(85, y + QH / 2, logs, size=SIZE)

    d.text(55, YMAX - 1.9, "원인", size=SIZE, color=P["dim"])
    d.text(85, YMAX - 1.9, "먼저 볼 기록", size=SIZE, color=P["dim"])
    top = YMAX - 4.2 - QH
    for i, (ask, name, logs) in enumerate(ASKS):
        y = top - i * STEP
        d.box(1, y, 28, QH, P["gray"])
        d.text(15, y + QH / 2, ask, size=SIZE)
        d.arrow(29.4, y + QH / 2, 44.6, y + QH / 2)
        d.text(37, y + QH / 2 + 1.9, "예", size=SIZE)
        leaf(y, name, logs)
        if i < len(ASKS) - 1:
            d.arrow(15, y - 0.2, 15, y - STEP + QH + 0.2)
            d.text(19.6, y - (STEP - QH) / 2, "아니요", size=SIZE)
    y = top - (len(ASKS) - 1) * STEP
    last = 1.0
    d.path([(15, y - 0.2), (15, last + QH / 2), (44.6, last + QH / 2)])
    d.text(19.6, y - 2.9, "아니요", size=SIZE)
    leaf(last, "시스템 오류", "배포한 시각과\n바뀐 코드")


diagram("94-cause-flow", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
