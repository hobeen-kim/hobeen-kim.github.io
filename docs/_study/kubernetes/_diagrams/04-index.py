"""4장 5절: 태그가 인덱스를, 인덱스가 CPU별 이미지를, 이미지가 설정과 층을 가리킨다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 17, 15, 7, P["green"])
    d.text(9, 20.5, "태그\nalpine:3", size=10)

    d.box(25, 12.5, 17, 16, P["chip"], ec=P["accent"], lw=2.2)
    d.text(33.5, 20.5, "인덱스\n(이미지의 목록)\ndeacde…", size=10)
    d.arrow(17, 20.5, 24.6, 20.5)

    rows = ((31, "linux/amd64\n498231…", False), (17, "linux/arm64\nb5ac4d…", True), (3, "linux/s390x\nb862f8…", False))
    for y, label, hot in rows:
        d.box(51, y, 19, 7, P["brown"] if hot else P["bg"], ec=P["accent"] if hot else None, lw=2.2 if hot else 1.2)
        d.text(60.5, y + 3.5, label, size=9.5, color=None if hot else P["dim"])
        d.arrow(42.4, 20.5, 50.6, y + 3.5, color=None if hot else P["edge"], lw=1.8 if hot else 1.2)
    d.text(60.5, 13.5, "…", size=12, color=P["dim"])

    for y, label in ((25, "설정\nd465df…"), (9, "층\na41bd7…")):
        d.box(80, y, 18.5, 7, P["brown"])
        d.text(89.25, y + 3.5, label, size=9.5)
        d.arrow(70.4, 20.5, 79.6, y + 3.5)


diagram("04-index", draw, w=11, h=4.5, ymax=41)
