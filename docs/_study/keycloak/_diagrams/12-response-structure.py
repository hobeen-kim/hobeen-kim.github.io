"""CH12 3절 SAML 응답의 짜임새: 봉투(Response) 안에 확인서(Assertion) (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 1.5, 97, 42.5, P["chip"])
    d.text(4, 40.6, "Response (봉투)", size=12, ha="left")
    left = [("Destination", "어디로 보내나", "gray"), ("Status", "로그인에 성공했나", "gray"),
            ("Signature", "누가 보증하나", "purple")]
    for i, (name, question, color) in enumerate(left):
        y = 27.4 - i * 11.6
        d.box(4, y, 23, 9.6, P[color])
        d.text(15.5, y + 6.2, name, size=11)
        d.text(15.5, y + 2.8, question, size=9.8)
    d.box(30.5, 4, 65.5, 34, P["bg"], ec=P["accent"], lw=1.8)
    d.text(33, 34.6, "Assertion (확인서)", size=12, ha="left")
    parts = [("Subject", "누구인가"), ("Conditions", "어느 앱이 언제까지 쓰나"),
             ("AuthnStatement", "언제 로그인했나"), ("AttributeStatement", "이름, 이메일, 역할은 무엇인가")]
    for i, (name, question) in enumerate(parts):
        x, y = 33 + (i % 2) * 31, 19.6 - (i // 2) * 13
        d.box(x, y, 29.4, 11, P["blue"])
        d.text(x + 14.7, y + 7.1, name, size=11)
        d.text(x + 14.7, y + 3.3, question, size=9.8)


diagram("12-response-structure", draw, w=10.5, h=4.8, ymax=45.5)
