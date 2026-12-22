"""CH24 4절 계정 중개, LDAP 연동, SCIM이 저마다 대신해 주는 일 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    panels = [(1, "계정 중개", "로그인을 대신 받는다"), (34.5, "LDAP 연동", "비밀번호를 대신 확인한다"), (68, "SCIM", "계정을 대신 만들고 끈다")]
    for x, head, sub in panels:
        d.box(x, 1, 31, 56, P["bg"], lw=1.2)
        d.text(x + 15.5, 53.4, head, size=12.5)
        d.text(x + 15.5, 49.2, sub, size=10, color=P["dim"])
        d.box(x + 6, 21, 19, 8, P["purple"])
        d.text(x + 15.5, 25, "새싹농장\n인가 서버", size=10)

    def path(points, color):
        """꺾은 선. 마지막 토막에만 화살촉을 단다."""
        xs, ys = zip(*points)
        d.ax.plot(xs[:-1], ys[:-1], color=color, lw=1.8, zorder=3)
        d.arrow(*points[-2], *points[-1], color=color)

    # 계정 중개: 비밀번호는 조합에만 넣고, 확인했다는 말은 브라우저가 나른다
    x = 1
    d.box(x + 6, 37, 19, 8, P["purple"]); d.text(x + 15.5, 41, "조합의\n로그인 서버", size=10)
    d.box(x + 6, 5, 19, 8, P["gray"]); d.text(x + 15.5, 9, "민지의\n브라우저", size=10)
    path([(x + 6, 9), (x + 2, 9), (x + 2, 41), (x + 5.4, 41)], P["violet"])
    d.text(x + 2.9, 33, "비밀번호", size=9.3, color=P["violet"], ha="left")
    path([(x + 25, 41), (x + 29, 41), (x + 29, 9), (x + 25.6, 9)], P["accent"])
    d.text(x + 28.1, 33, "민지가 맞다", size=9.3, color=P["accent"], ha="right")
    d.arrow(x + 15.5, 13.6, x + 15.5, 20.4); d.text(x + 16.6, 17, "그 말을 전한다", size=9.3, ha="left")

    # LDAP: 비밀번호가 우리 인가 서버를 지나간다
    x = 34.5
    d.box(x + 6, 37, 19, 8, P["chip"]); d.text(x + 15.5, 41, "회사의\n직원 명부", size=10)
    d.box(x + 6, 5, 19, 8, P["gray"]); d.text(x + 15.5, 9, "소라의\n브라우저", size=10)
    d.arrow(x + 15.5, 13.6, x + 15.5, 20.4, color=P["violet"]); d.text(x + 16.6, 17, "비밀번호", size=9.3, color=P["violet"], ha="left")
    d.arrow(x + 15.5, 29.6, x + 15.5, 36.4, color=P["violet"]); d.text(x + 16.6, 33, "이것이 맞나", size=9.3, color=P["violet"], ha="left")

    # SCIM: 로그인하는 사람이 없다
    x = 68
    d.box(x + 6, 37, 19, 8, P["chip"]); d.text(x + 15.5, 41, "조합의\n인사 시스템", size=10)
    d.arrow(x + 15.5, 36.4, x + 15.5, 29.8); d.text(x + 16.6, 33, "이 계정을 꺼라", size=9.3, ha="left")
    d.ax.plot([x + 6, x + 25, x + 25, x + 6, x + 6], [5, 5, 13, 13, 5], color=P["edge"], lw=1.1, ls=(0, (4, 3)))
    d.text(x + 15.5, 9, "로그인하는 사람이\n없어도 된다", size=9.6, color=P["dim"])


diagram("24-three-ways", draw, w=11, h=6.0, ymax=58)
