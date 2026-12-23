"""CH72 1절 XSS의 세 종류: 스크립트가 있는 자리 (light/dark PNG)."""
from _common import diagram

# (이름, [(상자의 글, 색, 스크립트가 있나)], [화살표의 글])
LANES = [
    ("저장형", [("공격자", "brown", False), ("web과 db\n후기에 남아 있다", "green", True),
              ("후기를 연 모두", "gray", False)], ["글로 올린다", "화면에 실려 간다"]),
    ("반사형", [("링크를 누른 사람\n주소에 실려 있다", "gray", True), ("web\n받은 값을 되돌린다", "blue", False),
              ("누른 사람의 화면", "gray", False)], ["요청", "응답에 섞인다"]),
    ("DOM 기반", [("링크를 누른 사람\n주소에 실려 있다", "gray", True), ("브라우저 안의\n자바스크립트", "purple", False),
                ("누른 사람의 화면", "gray", False)], ["주소에서 꺼낸다", "화면에 써 넣는다"]),
]


def draw(d):
    P = d.P
    xs, w, h, step = (13, 46, 79), 20, 9, 14.6
    for i, (name, boxes, labels) in enumerate(LANES):
        y = 31.4 - i * step
        d.text(1, y + h / 2, name, size=13, ha="left", weight="bold")
        for (label, color, hot), x in zip(boxes, xs):
            d.box(x, y, w, h, P[color], ec=P["orange"] if hot else None, lw=2.4 if hot else 1.2)
            d.text(x + w / 2, y + h / 2, label, size=11.5)
        for k, label in enumerate(labels):
            x1, x2 = xs[k] + w + 0.4, xs[k + 1] - 0.4
            d.arrow(x1, y + h / 2 - 0.8, x2, y + h / 2 - 0.8, color=P["orange"])
            d.text((x1 + x2) / 2, y + h / 2 + 1.6, label, size=10.5)


diagram("72-xss-kinds", draw, w=12, h=5, ymax=42)
