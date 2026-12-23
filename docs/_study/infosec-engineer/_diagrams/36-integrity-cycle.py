"""CH36 5절 무결성 점검의 기준을 만들고 따로 두고 견주는 차례 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 36


def draw(d):
    P = d.P
    y, h = 21.0, 11.0
    boxes = [
        (1, 21, "깨끗할 때\n기준 만들기", "aide --init", "green", None),
        (27, 21, "다른 곳에 두기", "로그 서버, 읽기 전용 매체", "green", "accent"),
        (53, 21, "지금과 견주기", "aide --check", "blue", None),
        (79, 20, "누가 왜 바꿨는지\n알고 있나?", "", "gray", None),
    ]
    for x, w, name, sub, color, edge in boxes:
        d.box(x, y, w, h, P[color], ec=P[edge] if edge else None, lw=2.2 if edge else 1.4)
        if sub:
            d.text(x + w / 2, y + 7.2, name, size=SIZE)
            d.text(x + w / 2, y + 2.4, sub, size=SIZE - 1.8, color=P["dim"])
        else:
            d.text(x + w / 2, y + h / 2, name, size=SIZE)
    for x1, x2 in ((22.6, 26.4), (48.6, 52.4), (74.6, 78.4)):
        d.arrow(x1, y + h / 2, x2, y + h / 2)
    d.box(27, 3.0, 21, 9.0, P["green"])
    d.text(37.5, 9.0, "새 기준 만들기", size=SIZE)
    d.text(37.5, 5.4, "aide --update", size=SIZE - 1.8, color=P["dim"])
    d.box(79, 3.0, 20, 9.0, P["brown"], ec=P["orange"], lw=1.8)
    d.text(89, 7.5, "침입으로 보고 조사", size=SIZE)
    d.path([(84, 20.6), (84, 16.2), (63, 16.2), (63, 7.5), (48.8, 7.5)])
    d.text(72.5, 18.3, "안다: 패치, 설정 변경", size=SIZE - 1.5, color=P["accent"])
    d.arrow(94, 20.6, 94, 12.4, color=P["orange"])
    d.text(93.0, 16.4, "모른다", size=SIZE - 1.5, color=P["orange"], ha="right")
    d.arrow(37.5, 12.4, 37.5, 20.6)


diagram("36-integrity-cycle", draw, w=11, h=4.0, ymax=YMAX)
