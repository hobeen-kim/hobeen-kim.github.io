"""CH65 3절 요청과 응답이 네트워크 ACL과 보안 그룹을 지나는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 5, 14, 24, P["gray"])
    d.text(8, 17, "손님의\n브라우저\n\n임시 포트\n50211", size=11)
    d.box(85, 5, 14, 24, P["blue"])
    d.text(92, 17, "사진 서버\nphoto\n\n443번", size=11)
    d.text(36, 33.2, "네트워크 ACL (서브넷)", size=12, weight="bold")
    d.text(68, 33.2, "보안 그룹 (서버)", size=12, weight="bold")
    # 위: 요청, 아래: 응답
    d.box(25, 19.4, 22, 9.6, P["bg"], ec=P["accent"], lw=2.2)
    d.text(36, 24.2, "인바운드 규칙\n443번 허용", size=11)
    d.box(57, 19.4, 22, 9.6, P["bg"], ec=P["accent"], lw=2.2)
    d.text(68, 24.2, "인바운드 규칙\n443번 허용", size=11)
    d.box(25, 5, 22, 9.6, P["bg"], ec=P["orange"], lw=2.4)
    d.text(36, 9.8, "아웃바운드 규칙\n1024~65535 필요", size=11)
    d.box(57, 5, 22, 9.6, P["chip"])
    d.text(68, 9.8, "기억해 둔 접속의\n응답이라 그냥 통과", size=11)
    for x1, x2 in ((15.4, 24.6), (47.4, 56.6), (79.4, 84.6)):
        d.arrow(x1, 24.2, x2, 24.2)
        d.arrow(x2, 9.8, x1, 9.8, ls="--")
    d.text(20, 26.4, "요청", size=11)
    d.text(20, 12.0, "응답", size=11)


diagram("65-two-gates", draw, w=11, h=3.9, ymax=36)
