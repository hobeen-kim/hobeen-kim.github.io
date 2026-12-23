"""CH85 5절 회원 정보가 들어와서 지워질 때까지의 길과 단계마다 새는 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 37
W, GAP = 17.0, 3.0
TOP_Y, LOW_Y, H = 23.0, 13.8, 7.0
# (단계, 이름, 색, 새는 모습)
STAGES = [
    ("수집", "가입 화면\n(web)", "blue", "쓰지 않는\n생년월일도 받는다"),
    ("보유", "회원 정보\n(db)", "green", "백업본이 암호화되지\n않았다"),
    ("이용", "직원 PC", "gray", "내려받은 명단이\n남아 있다"),
    ("위탁", "배송 회사", "bg", "보내는 길이나\n맡은 회사에서 샌다"),
    ("파기", "탈퇴 처리", "gray", "백업본에는\n그대로 남는다"),
]


def draw(d):
    P = d.P

    def x(i):
        return 1.0 + i * (W + GAP)

    for i, (stage, name, color, leak) in enumerate(STAGES):
        cx = x(i) + W / 2
        d.box(x(i), 12.4, W, 23.6, P["chip"], r=0.02)
        d.text(cx, 33.4, stage, size=SIZE + 1, weight="bold")
        d.box(x(i) + 1.4, TOP_Y, W - 2.8, H, P[color], r=0.02)
        d.text(cx, TOP_Y + H / 2, name, size=SIZE)
        if i:
            d.arrow(x(i) - GAP - 1.6, TOP_Y + H / 2, x(i) + 1.6, TOP_Y + H / 2, lw=1.6)
        d.arrow(cx, 12.2, cx, 8.6, color=P["orange"], lw=1.6)
        d.box(x(i), 1.0, W, 7.4, P["brown"], ec=P["orange"], r=0.02)
        d.text(cx, 4.7, leak, size=SIZE - 0.5)

    # 보유 단계에는 사본이 하나 더 있다
    cx = x(1) + W / 2
    d.box(x(1) + 1.4, LOW_Y, W - 2.8, H, P["green"], r=0.02)
    d.text(cx, LOW_Y + H / 2, "DB 백업본\n(file)", size=SIZE)
    d.arrow(cx, TOP_Y + 0.3, cx, LOW_Y + H - 0.3, lw=1.6)


diagram("85-privacy-flow", draw, w=10.4, h=YMAX * 0.108, ymax=YMAX)
