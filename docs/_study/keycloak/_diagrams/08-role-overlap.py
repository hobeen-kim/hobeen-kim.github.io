"""CH08 5절 준호의 역할과 새싹농장 웹에 허락한 역할이 겹치는 만큼만 토큰에 실린다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def span(x1, x2, y, tip, label, ly):
        d.ax.plot([x1, x1, x2, x2], [tip, y, y, tip], color=P["dim"], lw=1.4)
        d.text((x1 + x2) / 2, ly, label, size=12)

    d.box(3, 11, 34, 25, P["purple"])
    d.box(63, 11, 34, 25, P["blue"])
    d.box(37, 11, 26, 25, P["bg"], ec=P["accent"], lw=2.6)
    span(3, 63, 40, 38, "준호가 실제로 가진 역할", 43)
    span(37, 97, 7, 9, "새싹농장 웹의 토큰에 실어도 되는 역할", 4)
    d.text(20, 23.5, "worklog-reviewer\n\ndefault-roles-saessak\n과 그 속의 다섯", size=11.4)
    d.text(50, 32.4, "토큰에 실린다", size=11.4, color=P["accent"])
    d.text(50, 21.6, "worker\nworklog-writer\nfield-viewer", size=12)
    d.text(80, 23.5, "farm-owner\nfield-editor", size=11.4)


diagram("08-role-overlap", draw, w=10, h=4.6, ymax=46)
