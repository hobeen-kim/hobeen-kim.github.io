"""46장 3절: 규칙은 정책에 한 번 적고, 어디에 어떻게 걸지는 바인딩마다 다르게 정한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 10, 24, 12, P["purple"])
    d.text(13.5, 18, "정책 image-version", size=10.5)
    d.text(13.5, 13.6, "이미지에 판 번호가 있나", size=9.8)
    rows = [(20.5, "Deny", "네임스페이스 farm", "거절한다", "orange"),
            (3, "Warn", "네임스페이스 stats", "경고하고 받는다", "accent")]
    for y, action, ns, result, c in rows:
        d.box(38, y, 21, 9, P["purple"])
        d.text(48.5, y + 6.2, "바인딩", size=10)
        d.text(48.5, y + 2.7, action, size=10.5)
        d.box(72, y, 26.5, 9, P["chip"])
        d.text(85.25, y + 6.2, ns, size=10)
        d.text(85.25, y + 2.7, result, size=10, color=P[c])
        d.arrow(25.9, 16, 37.6, y + 4.5)
        d.arrow(59.4, y + 4.5, 71.6, y + 4.5)


diagram("46-policy-binding", draw, w=11, h=3.7, ymax=32.5)
