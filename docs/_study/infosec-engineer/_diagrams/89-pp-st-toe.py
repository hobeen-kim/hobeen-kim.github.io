"""CH89 3절 보호 프로파일, 보안목표명세서, 평가 대상이 이어지는 길과 맞춰 보는 두 자리 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 40.5
W, H = 25, 12.6
DOCS = [
    (0.8, "사려는 쪽이 쓴다", "보호 프로파일(PP)", "방화벽이라면\n이래야 한다", "gray"),
    (37.5, "만든 쪽이 쓴다", "보안목표명세서(ST)", "우리 방화벽은\n이렇게 한다", "chip"),
    (74.2, "만든 쪽이 낸다", "평가 대상(TOE)", "방화벽 4.1", "blue"),
]
Y = 22.6


def draw(d):
    P = d.P
    for x, who, name, says, color in DOCS:
        d.text(x + W / 2, Y + H + 2.6, who, size=SIZE - 0.5, color=P["dim"])
        d.box(x, Y, W, H, P[color])
        d.text(x + W / 2, Y + 9.6, name, size=SIZE + 0.5, weight="bold")
        d.text(x + W / 2, Y + 4.2, says, size=SIZE - 0.5)

    # 맞춰 보는 두 자리
    checks = [(31.65, "ST가 PP를\n따랐나"), (68.35, "제품이\nST대로인가")]
    for (x1, x2), label in (((26.2, 37.1), "요구를 준다"), ((62.9, 73.8), "만든다")):
        d.arrow(x1, Y + H / 2, x2, Y + H / 2)
        d.text((x1 + x2) / 2, Y + H / 2 + 2.2, label, size=SIZE - 0.5, color=P["accent"])

    d.box(22.0, 1.6, 56.0, 8.0, P["purple"])
    d.text(50.0, 5.6, "평가기관", size=SIZE + 0.5, weight="bold")
    for x, label in checks:
        d.arrow(x, 10.0, x, Y + H / 2 - 1.0, color=P["dim"], ls="--", lw=1.5)
        d.text(x + 1.4, 15.8, label, size=SIZE - 0.5, ha="left")
    d.arrow(78.4, 5.6, 83.0, 5.6)
    d.box(83.4, 1.6, 15.8, 8.0, P["purple"])
    d.text(91.3, 5.6, "인증기관\n인증서를 낸다", size=SIZE - 0.5)


diagram("89-pp-st-toe", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
