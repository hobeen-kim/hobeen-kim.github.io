"""CH08 2절 그룹의 나무와 그룹에 붙인 역할, 그 안에 든 세 사람 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def tag(right, y, role):
        tw = 1.16 * len(role) + 1.6
        d.box(right - tw, y - 1.9, tw, 3.8, P["bg"], ec=P["accent"], lw=1.3)
        d.text(right - tw / 2, y, role, size=10.6, color=P["accent"])

    def group(x, y, w, h, name, role):
        d.box(x, y, w, h, P["purple"])
        d.text(x + 1.6, y + h / 2, name, size=11.4, ha="left")
        tag(x + w - 1.4, y + h / 2, role)

    d.box(1.5, 9.5, 66.5, 33.5, P["chip"])
    d.text(4, 39.2, "/farms", size=12, ha="left")
    tag(27, 39.2, "field-viewer")
    for x, farm in ((4, "east-farm"), (35.6, "west-farm")):
        d.box(x, 12, 29.8, 23.6, P["gray"])
        d.text(x + 1.8, 32.4, farm, size=11.6, ha="left")
        group(x + 1.6, 22, 26.6, 6.8, "owners", "farm-owner")
        group(x + 1.6, 13.6, 26.6, 6.8, "workers", "worker")
    d.box(71.5, 18.6, 27, 24.4, P["chip"])
    d.text(74, 39.2, "/staff", size=12, ha="left")
    group(73.2, 22, 23.6, 6.8, "support", "operator")

    for x, y, name in ((27.4, 48, "민지"), (11, 1, "준호"), (78, 48, "소라")):
        d.box(x, y, 14, 5.8, P["gray"])
        d.text(x + 7, y + 2.9, name, size=12)
    d.arrow(32, 47.6, 28.6, 29.2)
    d.arrow(38.4, 47.6, 52, 29.2)
    d.arrow(18, 7.2, 18, 13.2)
    d.arrow(85, 47.6, 85, 29.2)


diagram("08-group-tree", draw, w=10, h=5.5, ymax=55)
