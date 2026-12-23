"""CH93 1절 접속기록 하나를 두고 법에서 내부 관리계획까지 내려오며 구체적이 되는 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 46
H, STEP = 8.4, 11.2
# (이름, 정하는 곳, 접속기록을 두고 하는 말, 색)
LAYERS = [
    ("개인정보 보호법 제29조", "국회", "안전하게 지키는 데 필요한 조치를 하라", "purple"),
    ("시행령 제30조", "대통령", "접속기록을 저장하고 점검하고 안전하게 보관하라", "purple"),
    ("안전성 확보조치 기준", "개인정보 보호위원회", "다섯 항목을 적고 1년 이상 남겨라", "purple"),
    ("내부 관리계획", "새싹농장", "달마다 첫 월요일에 다른 부서 사람이 훑어본다", "bg"),
]


def draw(d):
    P = d.P
    for i, (name, who, says, color) in enumerate(LAYERS):
        y = YMAX - 1.6 - H - i * STEP
        own = color == "bg"
        d.box(1, y, 34, H, P[color], ec=P["accent"] if own else None, lw=2.2 if own else 1.4)
        d.text(18, y + 5.5, name, size=SIZE + 0.5, weight="bold", color=P["accent"] if own else None)
        d.text(18, y + 2.4, who, size=SIZE - 1)
        d.box(41, y, 58, H, P["chip"], ec=P["accent"] if own else None, lw=2.2 if own else 1.4)
        d.text(70, y + H / 2, says, size=SIZE)
        d.ax.plot([35.6, 40.4], [y + H / 2] * 2, color=P["edge"], lw=1.4, zorder=1)
        if i < len(LAYERS) - 1:
            d.arrow(18, y - 0.1, 18, y - STEP + H + 0.1)


diagram("93-rule-layers", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
