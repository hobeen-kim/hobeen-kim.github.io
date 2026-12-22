"""CH19 5절 복사한 템플릿은 복사한 날에 멈춘다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.ax.set_ylim(5, 38)
    xs = {"26.0": 25, "26.3": 48, "26.8": 71}
    for v, x in xs.items():
        d.text(x, 35.5, v, size=11, weight="bold")
        d.ax.plot([x, x], [14, 33.5], color=P["edge"], lw=0.9, ls=(0, (3, 4)), zorder=0)
    d.text(8, 27, "Keycloak에\n들어 있는 login.ftl", size=10.5)
    d.text(8, 11, "복사해 둔\nlogin.ftl", size=10.5)
    # 위: 판마다 자란다
    d.box(17, 23.6, 16, 6.8, P["purple"]); d.text(25, 27, "아이디, 비밀번호", size=10)
    d.box(40, 23.6, 16, 6.8, P["purple"]); d.text(48, 27, "아이디, 비밀번호\n+ Passkey", size=10)
    d.box(63, 23.6, 16, 6.8, P["purple"]); d.text(71, 27, "아이디, 비밀번호\n+ Passkey", size=10)
    d.arrow(33.4, 27, 39.6, 27, lw=1.5); d.arrow(56.4, 27, 62.6, 27, lw=1.5)
    # 아래: 그대로다
    d.arrow(25, 23.2, 25, 14.8, color=P["orange"], ls="--"); d.text(26.2, 19, "복사", size=9.5, color=P["orange"], ha="left")
    d.box(17, 7.6, 62, 6.8, P["blue"]); d.text(48, 11, "아이디, 비밀번호", size=10)
    # 오른쪽: 26.8 서버가 그리는 화면
    d.text(91, 35.5, "26.8의 화면", size=11, weight="bold")
    d.arrow(79.4, 27, 84, 27, lw=1.5); d.arrow(79.4, 11, 84, 11, lw=1.5)
    d.text(91.6, 27, "Passkey 단추가\n나온다", size=10)
    d.text(91.6, 11, "단추가 없다", size=10, color=P["orange"])


diagram("19-template-freeze", draw, w=10.5, h=3.6, ymax=38)
