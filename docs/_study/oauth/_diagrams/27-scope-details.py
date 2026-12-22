"""CH27 3절 fields.write가 여는 칸과 authorization_details가 여는 칸 (light/dark PNG)."""
from _common import diagram

FIELDS = ("1번 밭", "2번 밭", "3번 밭")
PARTS = ("이름", "넓이", "작물", "지우기")


def draw(d):
    P = d.P

    def panel(x, title, opened):
        d.box(x, 1.5, 46.5, 37, P["chip"])
        d.text(x + 23.2, 35.2, title, size=11)
        for c, part in enumerate(PARTS):
            d.text(x + 13.8 + c * 8.8, 29.6, part, size=10, color=P["dim"])
        for r, field in enumerate(FIELDS):
            y = 19.6 - r * 8
            d.text(x + 5.6, y + 3.4, field, size=10, color=P["dim"])
            for c, part in enumerate(PARTS):
                need = (field, part) == ("3번 밭", "이름")
                on = opened == "all" or need
                fc = P["green"] if need else P["bg"] if on else P["gray"]
                ec = P["accent"] if need else P["orange"] if on else P["edge"]
                d.box(x + 9.8 + c * 8.8, y, 8.0, 6.8, fc, ec=ec, lw=2.4 if need else 1.4 if on else 0.6)
                label = ("필요한 칸" if opened == "all" else "오늘까지") if need else "열린다" if on else ""
                d.text(x + 13.8 + c * 8.8, y + 3.4, label, size=9, color=P["text"] if need else P["orange"])

    panel(1.5, "스코프 fields.write", "all")
    panel(52, "authorization_details", "one")


diagram("27-scope-details", draw, w=10.5, h=4.1, ymax=40)
