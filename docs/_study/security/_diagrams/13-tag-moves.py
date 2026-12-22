"""태그가 옮겨졌을 때: 태그로 부른 빌드, 해시로 부른 빌드, 잠금 파일을 둔 빌드 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for x, t in ((13.5, "우리 워크플로"), (49, "부르는 액션"), (84.5, "그 액션이 안에서 부르는 액션")):
        d.text(x, 38.4, t, size=11, weight="bold")
    # (y, 우리가 적은 것, [(부르는 방식, 도는 것, 당했나)] 두 칸)
    rows = (
        (27.2, "태그로 적었다", (("태그로", "옮겨진 커밋", True), ("태그로", "옮겨진 커밋", True))),
        (14.6, "커밋 해시로\n적었다", (("해시로", "적어 둔 커밋", False), ("태그로", "옮겨진 커밋", True))),
        (2.0, "태그로 적고\n잠금 파일을 두었다", (("잠금대로", "잠긴 커밋", False), ("잠금대로", "잠긴 커밋", False))),
    )
    h = 8.0
    for y, left, cells in rows:
        d.box(2, y, 23, h, P["blue"])
        d.text(13.5, y + h / 2, left, size=10.6)
        for x, start, (how, label, bad) in zip((38, 73.5), (25.4, 60.4), cells):
            d.box(x, y, 22, h, P["brown"] if bad else P["green"], ec=P["orange"] if bad else None,
                  lw=2.0 if bad else 1.4)
            d.text(x + 11, y + h / 2, label, size=10.6)
            d.arrow(start, y + h / 2, x - 0.4, y + h / 2, color=P["orange"] if bad else None)
            d.text((start + x) / 2 - 0.4, y + h / 2 + 2.4, how, size=9.6)


diagram("13-tag-moves", draw, w=10.2, h=4.1, ymax=41)
