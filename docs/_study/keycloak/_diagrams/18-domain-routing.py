"""CH18 5절 이메일 도메인을 보고 고객사의 로그인 서버로 보내는 구조 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def node(x, y, w, h, s, color, size=10.4):
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, s, size=size)

    d.box(27.5, 1.5, 50.5, 36.5, P["chip"], ec=P["accent"])
    d.text(52.7, 35.4, "새싹농장의 Keycloak", size=10.4, color=P["dim"])
    node(1, 22, 21.5, 9.6, "조합 직원\n…@green-coop.example", "gray", 9.8)
    node(1, 5, 21.5, 9.6, "준호\n…@saessak.example", "gray", 9.8)
    node(30.5, 13.6, 18, 9.6, "이메일을 먼저\n묻는 화면", "purple")
    node(57.5, 22, 18, 9.6, "초록영농조합\n(조직과 도메인)", "purple")
    node(57.5, 5, 18, 9.6, "비밀번호를\n묻는 화면", "purple")
    node(83, 22, 16, 9.6, "초록영농조합의\n로그인 서버", "brown")

    d.arrow(22.8, 26.0, 30.2, 20.6)
    d.arrow(22.8, 10.4, 30.2, 16.2)
    d.arrow(48.8, 20.6, 57.2, 26.0)
    d.arrow(48.8, 16.2, 57.2, 10.4)
    d.arrow(75.8, 26.8, 82.7, 26.8)
    d.text(50.6, 25.6, "맞는 도메인", size=9.6, color=P["dim"])
    d.text(50.8, 11.0, "그 밖", size=9.6, color=P["dim"])


diagram("18-domain-routing", draw, w=10, h=3.95, ymax=39.5)
