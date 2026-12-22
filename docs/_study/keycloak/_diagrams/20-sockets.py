"""CH20 1절 로그인이 지나는 길에 놓인 SPI와 거기 꽂는 Provider (light/dark PNG)."""
from _common import diagram

# (단계, 꽂는 것, 다루는 장, 이 장인가)
STEPS = [("사용자를 찾는다", "User Storage", "22장", False), ("본인인지 확인한다", "Authenticator", "21장", False),
         ("토큰에 값을 담는다", "매퍼", "9장", False), ("이벤트를 알린다", "이벤트 리스너", "이 장", True)]


def draw(d):
    P = d.P
    d.box(1, 17, 98, 18.6, P["chip"])
    d.text(3, 33.2, "Keycloak", size=11, color=P["dim"], ha="left")
    w, gap = 20.4, 4
    for i, (step, plug, ch, here) in enumerate(STEPS):
        x = 3.2 + i * (w + gap); cx = x + w / 2
        d.box(x, 25, w, 5.6, P["purple"]); d.text(cx, 27.8, step, size=10.5)
        if i < len(STEPS) - 1:
            d.arrow(x + w + 0.3, 27.8, x + w + gap - 0.3, 27.8, lw=1.5)
        d.box(x + 5, 17, w - 10, 4.4, P["bg"], ec=P["accent"]); d.text(cx, 19.2, "SPI", size=10)
        d.arrow(cx, 21.7, cx, 24.7, lw=1.3)
        d.box(x, 4.6, w, 6.8, P["blue"] if here else P["gray"], ec=P["accent"] if here else None)
        d.text(cx, 8, f"{plug}\n({ch})", size=10.5)
        d.arrow(cx, 11.7, cx, 16.7, lw=1.5, color=None if here else P["edge"])
    d.text(50, 2, "꽂아 넣는 구현(Provider)", size=10, color=P["dim"])


diagram("20-sockets", draw, w=10.5, h=4.1, ymax=37)
