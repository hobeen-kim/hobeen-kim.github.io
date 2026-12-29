"""4장 4절: 태그는 새 이미지로 옮겨 붙고, 떠 있던 컨테이너는 앞의 이미지를 계속 쓴다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(39, 33, 22, 6.4, P["green"], ec=P["accent"], lw=2.2)
    d.text(50, 36.2, "태그 memo:1.0", size=11)

    for x, digest, body in ((8, "sha256:bb5161…", "hello"), (60, "sha256:3026dd…", "hello\nbye")):
        d.box(x, 14.5, 32, 11.5, P["brown"])
        d.text(x + 16, 23, f"이미지 {digest}", size=10)
        d.text(x + 16, 18, body, size=10)

    d.arrow(42, 32.6, 26, 26.5, color=P["orange"], ls="--")
    d.text(24.5, 30.6, "처음 붙은 곳", size=9.5, color=P["orange"])
    d.arrow(58, 32.6, 74, 26.5)
    d.text(76, 30.6, "옮겨 붙은 곳", size=9.5, color=P["accent"])

    for x, name in ((8, "컨테이너 old\n(그대로 돈다)"), (60, "컨테이너\n(지금 띄운 것)")):
        d.box(x + 5, 1.5, 22, 7, P["blue"])
        d.text(x + 16, 5, name, size=9.5)
        d.arrow(x + 16, 9, x + 16, 14)


diagram("04-tag-moves", draw, w=10, h=4.1, ymax=41)
