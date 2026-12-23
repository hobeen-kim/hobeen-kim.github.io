"""CH67 3절 PGP가 메일을 만드는 다섯 단계에서 메일의 모양이 바뀌는 그림 (light/dark PNG)."""
from _common import diagram

SIZE = 11
STEPS = [
    ("1 서명", "민지의 개인키", [("서명", 14, "purple", True), ("글", 40, "green", False)]),
    ("2 압축", "", [("압축한 서명과 글", 34, "green", True)]),
    ("3 암호화", "세션 키", [("암호문", 34, "blue", True)]),
    ("4 세션 키 감싸기", "소라의 공개키", [("감싼 세션 키", 20, "purple", True), ("암호문", 34, "blue", False)]),
    ("5 글자로 바꾸기", "", [("-----BEGIN PGP MESSAGE-----  hQGMAz35rBlO…", 62, "gray", True)]),
]


def draw(d):
    P = d.P
    h, step, top = 6.0, 9.2, 40.4
    for i, (name, key, parts) in enumerate(STEPS):
        y = top - i * step
        d.text(1, y + h / 2, name, size=SIZE + 0.5, ha="left")
        if key:
            d.box(18, y + 0.4, 15, h - 0.8, P["chip"])
            d.text(25.5, y + h / 2, key, size=SIZE - 0.5)
        x = 37
        for label, w, color, new in parts:
            d.box(x, y, w, h, P[color], ec=P["accent"] if new else None, lw=2.4 if new else 1.2)
            d.text(x + w / 2, y + h / 2, label, size=SIZE)
            x += w + 0.8
        if i < len(STEPS) - 1:
            d.arrow(54, y - 0.3, 54, y - step + h + 0.3, lw=1.6)


diagram("67-pgp-steps", draw, w=10.5, h=5.0, ymax=47)
