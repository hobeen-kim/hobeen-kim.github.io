"""CH01 2절 Keycloak이 맡는 일과 앱에 남는 일의 경계 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x, w, title, color, cells, ec):
        d.box(x, 15, w, 29, P["bg"], ec=ec, lw=1.8)
        d.text(x + w / 2, 41, title, size=12.5, weight="bold")
        cw, ch, gap = (w - 7) / 2, 6.2, 1.6
        for i, name in enumerate(cells):
            cx, cy = x + 2.7 + (i % 2) * (cw + gap), 31.2 - (i // 2) * (ch + 1.4)
            d.box(cx, cy, cw, ch, P[color])
            d.text(cx + cw / 2, cy + ch / 2, name, size=10.4)

    # 로그인하는 사람과 바깥 계정
    d.box(41, 49.5, 18, 7, P["gray"])
    d.text(50, 53, "민지의 브라우저", size=10.8)
    d.box(2, 49.5, 27, 7, P["brown"])
    d.text(15.5, 53, "카카오, 조합의 로그인 서버", size=10.4)

    panel(2, 41, "Keycloak", "purple",
          ["로그인 화면", "비밀번호, OTP 확인", "비밀번호 찾기", "계정 잠금", "로그인 유지, 로그아웃", "토큰 내주기"], P["accent"])
    panel(57, 41, "새싹농장", "blue",
          ["토큰 확인하기", "이 밭의 주인인가", "작업 기록 남기기", "씨앗 주문", "결제", "알림"], P["edge"])

    d.arrow(15.5, 49, 15.5, 44.6, color=P["edge"], lw=1.6)
    d.arrow(43.5, 49, 33, 44.6)
    d.text(41.6, 46.4, "로그인", size=10, color=P["dim"], ha="left")
    d.arrow(56.5, 49, 67, 44.6)
    d.text(65.6, 47.6, "농장 일", size=10, color=P["dim"], ha="left")

    d.arrow(43.7, 28, 56.3, 28)
    d.text(50, 32.2, "토큰", size=11.5, weight="bold")
    d.text(50, 24, "누구인지,\n어떤 역할인지", size=9.6, color=P["dim"])

    # 저마다의 DB
    for x, name, what in ((2, "Keycloak의 DB", "아이디, 비밀번호 해시, 역할"), (57, "새싹농장의 DB", "회원 표, 밭, 작업 기록, 주문")):
        d.box(x, 1.5, 41, 8.6, P["chip"])
        d.text(x + 20.5, 7.4, name, size=11)
        d.text(x + 20.5, 4, what, size=9.8, color=P["dim"])
        d.arrow(x + 20.5, 14.6, x + 20.5, 10.6, color=P["edge"], lw=1.6)
    d.ax.plot([43.6, 56.4], [5.8, 5.8], color=P["accent"], lw=1.8, ls=(0, (4, 3)), zorder=4)
    d.text(50, 8, "사용자 ID로\n잇는다", size=9.6, color=P["dim"], va="bottom")


diagram("01-boundary", draw, w=10.6, h=6.15, ymax=58)
