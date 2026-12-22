"""CH30 4절 멈추지 않고 올릴 수 있는지 고르는 순서 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    qs = [
        "1. 마이너가\n그대로인가?",
        "2. 안내문이\n허락하는가?",
        "3. 확인 명령이\n0으로 끝나는가?",
    ]
    w, gap, x0, y = 18, 6.6, 1.5, 19
    for i, q in enumerate(qs):
        x = x0 + (w + gap) * i
        d.box(x, y, w, 11, P["gray"])
        d.text(x + w / 2, y + 5.5, q, size=10.8)
        d.arrow(x + w + 0.6, y + 5.5, x + w + gap - 0.6, y + 5.5)
        d.text(x + w + gap / 2, y + 8, "예", size=10, color=P["dim"])
        d.arrow(x + w / 2, y - 0.6, x + w / 2, 11.4, color=P["orange"])
        d.text(x + w / 2 + 1.2, 15.2, "아니요", size=10, color=P["orange"], ha="left")
    x = x0 + (w + gap) * 3
    d.box(x, y - 1, 98.5 - x, 13, P["green"], ec=P["accent"], lw=1.8)
    d.text((x + 98.5) / 2, y + 5.5, "한 대씩\n바꾼다", size=11.6)
    d.box(x0, 2.6, (w + gap) * 2 + w, 8, P["brown"])
    d.text(x0 + ((w + gap) * 2 + w) / 2, 6.6, "모두 멈췄다가 새 판으로 올린다", size=11.6)


diagram("30-rolling-decision", draw, w=11, h=3.8, ymax=34)
