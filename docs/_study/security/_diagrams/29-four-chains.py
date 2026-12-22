"""CH31 1절 네 사고의 사슬을 한 장에: 들어온 문, 그사이 한 일, 가져간 것 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("SK텔레콤", "3년 8개월",
     ("들어온다", "인터넷과 맞닿은\n관리 서버"),
     ("옮겨 다닌다", "서버에 적힌 비밀번호로\n인증 서버까지"),
     ("이득을 얻는다", "유심 정보를\n빼낸다")),
    ("KT", "약 11개월",
     ("들어온다", "잃어버린 기지국에서\n꺼낸 인증서"),
     ("자리 잡는다", "만든 기기를\n통신망에 붙여 둔다"),
     ("이득을 얻는다", "결제 인증 문자를\n가로챈다")),
    ("롯데카드", "2주",
     ("들어온다", "취약점을 고치지 않은\n결제 서버 한 대"),
     ("자리 잡는다", "다시 들어올\n웹셸을 심는다"),
     ("이득을 얻는다", "고객 정보가 적힌\n로그를 빼낸다")),
    ("쿠팡", "약 7개월",
     ("들어온다", "재직 때 얻은\n서명키"),
     ("권한을 키운다", "누구의 토큰이든\n만들어 낸다"),
     ("이득을 얻는다", "회원 페이지를\n차례로 연다")),
]


def draw(d):
    P = d.P
    left, gap, bw = 15.5, 3.0, 25.8
    row_h, pitch, top = 8.4, 10.6, 43.2
    for r, (name, span, *stages) in enumerate(ROWS):
        y = top - row_h - r * pitch
        cy = y + row_h / 2
        d.text(7.2, cy + 1.25, name, size=11.5, weight="bold")
        d.text(7.2, cy - 1.65, span, size=9.6, color=P["dim"])
        for i, (stage, body) in enumerate(stages):
            x = left + i * (bw + gap)
            d.box(x, y, bw, row_h, P["brown"])
            d.text(x + bw / 2, y + row_h - 1.5, stage, size=9.2, weight="bold")
            d.ax.plot([x + 1.4, x + bw - 1.4], [y + row_h - 2.75] * 2, color=P["edge"], lw=0.8, zorder=3)
            d.text(x + bw / 2, y + (row_h - 2.75) / 2, body, size=10.4)
            if i < 2:
                d.arrow(x + bw + 0.3, cy, x + bw + gap - 0.3, cy, color=P["orange"])


diagram("29-four-chains", draw, w=11.4, h=5.1, ymax=44)
