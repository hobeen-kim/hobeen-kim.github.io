"""CH91 2절 이 정보를 모아도 되는지 차례로 묻는 순서도 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 60
QUESTIONS = [
    ("주민등록번호나 건강 정보처럼\n더 조심할 정보인가?", "예", "92장의 규칙을 따른다", "아니요"),
    ("목적에 꼭 필요한가?", "아니요", "받지 않는다\n묻더라도 답하지 않아도 되게", "예"),
    ("계약이나 법령상 의무 같은\n근거가 있는가?", "예", "동의 없이 모은다\n항목과 근거를 밝힌다", "아니요"),
]
X, W, H, STEP = 4, 42, 9.4, 15.6


def draw(d):
    P = d.P
    cx = X + W / 2
    for i, (ask, out, result, down) in enumerate(QUESTIONS):
        y = YMAX - 1.4 - H - i * STEP
        d.box(X, y, W, H, P["blue"])
        d.text(cx, y + H / 2, ask, size=SIZE)
        d.arrow(X + W + 0.5, y + H / 2, 61.4, y + H / 2, color=P["dim"])
        d.text(54, y + H / 2 + 2.0, out, size=SIZE, color=P["dim"])
        d.box(62, y, 36, H, P["chip"])
        d.text(80, y + H / 2, result, size=SIZE)
        d.arrow(cx, y - 0.4, cx, y - STEP + H + 0.4)
        d.text(cx + 1.6, y - (STEP - H) / 2, down, size=SIZE, color=P["accent"], ha="left")
    y = YMAX - 1.4 - H - 3 * STEP
    d.box(X, y, W, H, P["bg"], ec=P["accent"], lw=2.2)
    d.text(cx, y + H / 2, "동의를 받는다 (3절)", size=SIZE + 0.5, weight="bold")


diagram("91-collect-decision", draw, w=9.0, h=YMAX * 0.1, ymax=YMAX)
