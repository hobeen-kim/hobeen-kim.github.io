"""CH37 3절 공격이 밟는 네 단계와, 단계마다 끊는 보호 기법 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 36
W = 21
XS = [1.5, 27, 52.5, 78]
STEPS = ["길이를 넘겨\n버퍼에 쓴다", "돌아갈 주소를\n덮는다", "심어 둔 코드로\n뛴다", "있는 코드로 뛴다\n(RTL, ROP)"]
GUARDS = ["길이를 받는 함수", "카나리", "NX (DEP)", "ASLR과 PIE"]
HOW = ["넘치지 않게 한다", "돌아가기 전에 확인", "스택과 힙의 실행 금지", "주소를 섞어 못 맞히게"]
TOP, H = 21.0, 8.6
LOW, GH = 3.0, 8.6


def draw(d):
    P = d.P
    d.text(1.5, 33.6, "공격이 밟는 단계", size=SIZE, color=P["orange"], ha="left")
    for i, x in enumerate(XS):
        d.box(x, TOP, W, H, P["brown"])
        d.text(x + W / 2, TOP + H / 2, STEPS[i], size=SIZE)
        d.box(x, LOW, W, GH, P["bg"], ec=P["accent"], lw=2.4)
        d.text(x + W / 2, LOW + 5.8, GUARDS[i], size=SIZE, color=P["accent"], weight="bold")
        d.text(x + W / 2, LOW + 2.6, HOW[i], size=SIZE - 1.5)
        d.arrow(x + W / 2, LOW + GH + 0.4, x + W / 2, TOP - 0.5)
        if i < len(XS) - 1:
            detour = i == 2
            d.arrow(x + W + 0.3, TOP + H / 2, XS[i + 1] - 0.3, TOP + H / 2, color=P["orange"],
                    ls="--" if detour else "-")
    d.text((XS[2] + W + XS[3]) / 2, TOP + H + 1.8, "막히면", size=SIZE - 1.5, color=P["orange"])
    d.text(XS[0] + W / 2 + 1.6, 16.2, "끊는다", size=SIZE - 1.5, color=P["accent"], ha="left")


diagram("37-defense-chain", draw, w=11.5, h=YMAX * 0.115, ymax=YMAX)
