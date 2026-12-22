"""CH19 2절 테마 파일을 찾는 순서 (light/dark PNG)."""
from _common import diagram

COLS = [(38, "saessak\n(우리 테마)"), (62, "keycloak.v2\n(기본 로그인 테마)"), (86, "base\n(모두의 바탕)")]
# (찾는 파일, 처음 나오는 열)
ROWS = [("css/saessak.css", 0), ("css/styles.css", 1), ("login.ftl", 1), ("error.ftl", 2)]


def draw(d):
    P = d.P
    d.text(11, 42.5, "화면에 필요한 파일", size=10.5, color=P["dim"])
    for i, (x, name) in enumerate(COLS):
        d.box(x - 10, 39.5, 20, 6, P["blue"] if i == 0 else P["purple"])
        d.text(x, 42.5, name, size=10.5)
    for r, (name, found) in enumerate(ROWS):
        y = 32 - r * 8.6
        d.box(1, y - 2.4, 20, 4.8, P["gray"])
        d.text(11, y, name, size=10.5)
        prev = 21
        for i, (x, _) in enumerate(COLS[: found + 1]):
            hit = i == found
            d.box(x - 6, y - 2.2, 12, 4.4, (P["blue"] if i == 0 else P["purple"]) if hit else P["bg"], ec=P["accent"] if hit else P["edge"])
            d.text(x, y, "여기 것을 쓴다" if hit else "없다", size=9.5, color=P["text"] if hit else P["dim"])
            d.arrow(prev + 0.4, y, x - 6.4, y, lw=1.5)
            prev = x + 6


diagram("19-theme-lookup", draw, w=10.5, h=4.9, ymax=47)
