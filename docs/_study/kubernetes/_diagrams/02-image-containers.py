"""02장 3절: 이미지 하나에서 컨테이너 둘이 나오고, 고친 파일은 그 컨테이너에만 남는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(3, 11, 30, 17, P["brown"])
    d.text(18, 24.4, "이미지\nnginx:1.29-alpine", size=11)
    d.box(5.5, 13, 25, 6, P["bg"])
    d.text(18, 16, "첫 화면: Welcome to nginx!", size=9.5)

    for y, name, port, page, changed in ((22, "web", 8080, "첫 화면: 새싹농장 준비 중", True),
                                         (2, "web2", 8081, "고친 것 없음", False)):
        d.box(58, y, 39, 15.5, P["blue"])
        d.text(77.5, y + 12, f"컨테이너 {name} (포트 {port})", size=11)
        d.box(61, y + 2, 33, 6, P["bg"], ec=P["accent"] if changed else None, lw=2.4 if changed else 1.4)
        d.text(77.5, y + 5, page, size=9.5, color=None if changed else P["dim"])
        d.arrow(33.6, 19.5, 57.4, y + 7.7)
    d.text(44, 28.6, "docker run", size=10, color=P["accent"])
    d.text(44, 10, "docker run", size=10, color=P["accent"])


diagram("02-image-containers", draw, w=10, h=4, ymax=40)
