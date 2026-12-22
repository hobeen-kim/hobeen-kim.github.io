"""CH31 4절 계정 서버와 그것에 기대는 것, 그것이 기대는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 바깥
    d.text(1.4, 55.2, "인터넷", size=10.5, color=P["dim"], ha="left")
    d.box(1.4, 44.8, 19, 8, P["gray"])
    d.text(10.9, 48.8, "브라우저, 휴대폰 앱,\n트랙터 단말기", size=10.2)
    d.box(1.4, 34.6, 19, 8, P["blue"])
    d.text(10.9, 38.6, "수확일지, AI 비서\n(다른 회사)", size=10.2)
    d.box(1.4, 26, 19, 6.4, P["brown"])
    d.text(10.9, 29.2, "카카오, 네이버", size=10.2)
    d.box(1.4, 3.4, 19, 20.4, P["chip"])
    d.text(10.9, 21.2, "초록영농조합", size=10.4)
    d.box(3, 12.4, 15.8, 6.4, P["brown"])
    d.text(10.9, 15.6, "로그인 서버", size=10)
    d.box(3, 4.6, 15.8, 6.4, P["brown"])
    d.text(10.9, 7.8, "인사 시스템", size=10)

    # 프록시
    d.box(33.4, 3.4, 14, 49.4, P["bg"], ec=P["accent"], lw=1.8)
    d.text(40.4, 48.8, "프록시", size=11.5)
    d.text(40.4, 45, "TLS를 푼다", size=9.4, color=P["dim"])
    d.text(40.4, 29, "밖에 여는 곳\n/realms/\n/resources/\n/.well-known/", size=9.4)
    d.text(40.4, 8.6, "안에만 여는 곳\n/admin/\n/realms/master/", size=9.4, color=P["dim"])
    d.arrow(20.9, 48.8, 32.9, 44)
    d.arrow(20.9, 38.6, 32.9, 37.6)
    d.arrow(20.9, 29.2, 32.9, 31.4, style="<|-|>", color=P["violet"])
    d.text(27, 28, "OIDC, OAuth 2.0", size=9.2, color=P["violet"])
    d.arrow(20.9, 15.6, 32.9, 25.4, style="<|-|>", color=P["violet"])
    d.text(28.6, 18.6, "SAML", size=9.2, color=P["violet"])
    d.arrow(20.9, 7.8, 32.9, 21, color=P["violet"])
    d.text(28.6, 12.6, "SCIM", size=9.2, color=P["violet"])

    # 내부망
    d.box(51, 1, 47.6, 56, P["chip"])
    d.text(52.4, 55.2, "내부망", size=10.5, color=P["dim"], ha="left")
    for y, name in ((43.6, "node1"), (30.6, "node2")):
        d.box(57.6, y, 16, 9, P["purple"])
        d.text(65.6, y + 4.5, f"Keycloak\n{name}", size=10.4)
    d.arrow(47.9, 42.6, 57.1, 47.6)
    d.arrow(47.9, 38.4, 57.1, 35.2)
    d.arrow(65.6, 43, 65.6, 40.2, style="<|-|>")
    d.box(81, 43.6, 16, 9, P["bg"])
    d.text(89, 48.1, "PostgreSQL\n(예비 한 대)", size=10.2)
    d.arrow(74.1, 48.1, 80.5, 48.1, style="<|-|>")
    d.arrow(74.1, 37.4, 80.5, 44.8, style="<|-|>")
    d.box(81, 30.6, 16, 9, P["bg"])
    d.text(89, 35.1, "백업\n(다른 계정)", size=10.2)
    d.arrow(89, 43, 89, 40.2)
    for x, name, color in ((52.6, "회사\nLDAP", "brown"), (64, "옛 회원 DB", "brown"), (75.4, "메일 서버", "bg"), (86.8, "로그, 지표,\n알림", "bg")):
        d.box(x, 18.4, 10.2, 7.4, P[color])
        d.text(x + 5.1, 22.1, name, size=9.8)
    d.arrow(61, 30, 58.6, 26.4)
    d.arrow(66.4, 30, 68.4, 26.4)
    d.arrow(71.4, 30, 78.4, 26.4)
    d.arrow(74.1, 32.6, 88.4, 26.4)
    d.box(52.6, 3, 15.4, 10.6, P["gray"])
    d.text(60.3, 8.3, "소라의 콘솔,\nTerraform", size=9.8)
    d.arrow(52.1, 8.3, 47.9, 8.3)
    d.box(69.6, 3, 27.4, 10.6, P["green"])
    d.text(83.3, 8.3, "새싹농장 웹, API, 배치,\nMCP 서버, 알림, 회계 프로그램", size=9.8)
    d.ax.plot([83.3, 83.3, 50.2], [14, 16, 16], color=P["accent"], lw=1.8, zorder=4)
    d.arrow(50.4, 16, 47.9, 16)


diagram("31-architecture", draw, w=12.4, h=7.1, ymax=58)
