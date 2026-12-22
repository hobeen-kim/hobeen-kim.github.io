"""16장 6절: 등급은 토큰이 아니라 세션에 적힌다. 갱신하면 그때의 등급이 나온다."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    ax.set_ylim(1, 44)
    lo, hi = 21, 31
    d.text(8, hi, "strong", size=11, color=P["accent"], weight="bold")
    d.text(8, lo, "normal", size=11, color=P["dim"], weight="bold")
    d.text(8, 38.5, "세션에\n적힌 등급", size=10.5)
    ax.plot([14, 97], [hi, hi], color=P["edge"], lw=0.8, ls=(0, (2, 4)), zorder=1)
    ax.plot([14, 97], [lo, lo], color=P["edge"], lw=0.8, ls=(0, (2, 4)), zorder=1)
    ev = [20, 42, 63, 85]
    ax.plot([ev[0], ev[1], ev[1], ev[3], ev[3], 97], [lo, lo, hi, hi, lo, lo], color=P["accent"], lw=3.2, zorder=3, solid_joinstyle="round")
    names = ["비밀번호로 로그인\n11:46", "밭 넘기기\nacr_values=strong\nPasskey나 OTP를 묻는다", "토큰 갱신\n아무것도 묻지 않는다", "로그인 요청을 새로 보냄\n쿠키로 지나간다"]
    for x, n in zip(ev, names):
        ax.plot([x], [lo if x in (ev[0], ev[3]) else hi], marker="o", ms=8, color=P["accent"], zorder=6)
        d.text(x, 39.5, n, size=9.8)
        ax.plot([x, x], [13.8, 35.6], color=P["edge"], lw=0.8, ls=(0, (2, 3)), zorder=1)
    d.text(8, 8.4, "받은 토큰", size=10.5)
    toks = [("normal", "11:46"), ("strong", "11:49"), ("strong", "11:49"), ("normal", "11:49")]
    for x, (acr, t) in zip(ev, toks):
        d.box(x - 8.5, 3.4, 17, 10, P["blue"], ec=P["accent"] if acr == "strong" else None)
        d.text(x, 10.2, f"acr  {acr}", size=10.5, weight="bold", color=P["accent"] if acr == "strong" else None)
        d.text(x, 6.3, f"auth_time  {t}", size=9.8)


diagram("16-stepup", draw, w=10.5, h=4.8, ymax=45)
