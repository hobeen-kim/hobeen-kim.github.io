"""CH11 7절 묻는 앱의 수와 규모로 고르는 세 방법 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    left, w, gap, h = 24.0, 35.5, 2.0, 13.4
    for i, s in enumerate(("밭 수십 곳\n규칙은 어쩌다 바뀐다", "밭 수만 곳\n담당자가 날마다 바뀐다")):
        d.text(left + (w + gap) * i + w / 2, 35.6, s, size=10.4)
    for y, s in ((18.4, "앱 하나만\n판단한다"), (3.0, "여러 앱이\n같은 답을\n내야 한다")):
        d.text(11.5, y + h / 2, s, size=10.4)
    cells = [
        (left, 18.4, 2 * w + gap, "blue", "앱에서 직접 확인", "앱의 밭 테이블에 적힌 주인과 담당자를 본다"),
        (left, 3.0, w, "purple", "Authorization Services", "규칙을 Keycloak에 모은다"),
        (left + w + gap, 3.0, w, "brown", "전용 시스템(SpiceDB)", "사람과 밭의 관계를 저장한다"),
    ]
    for x, y, bw, color, name, why in cells:
        d.box(x, y, bw, h, P[color])
        d.text(x + bw / 2, y + h / 2 + 2.2, name, size=11.5)
        d.text(x + bw / 2, y + h / 2 - 2.6, why, size=9.8, color=P["dim"])


diagram("11-choose", draw, w=10, h=3.9, ymax=39)
