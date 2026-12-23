"""소개 페이지의 학습 로드맵: 99장을 여덟 부로 (light/dark PNG)."""
from _common import diagram

BW, BH, GAP_Y = 29.6, 17.5, 6.5
XS = [1.2, 35.2, 69.2]
YMAX = 1.2 + BH * 3 + GAP_Y * 2 + 1.2
TOPS = [YMAX - 1.2 - i * (BH + GAP_Y) for i in range(3)]

# 칸: (줄, 자리, 제목, 장, 배우는 것 두 줄, 필기 과목, 색)
PARTS = [
    (0, 0, "1부 정보보호 개요", "1~2장", ["지키는 것, 공격의 갈래", "새싹농장 전산망"], "필기 과목: 정보보안 관리 및 법규", "blue"),
    (0, 1, "2부 암호학", "3~16장", ["대칭키와 공개키, 해시", "전자서명, 인증서"], "필기 과목: 정보보안 일반", "purple"),
    (0, 2, "3부 접근통제", "17~22장", ["사용자 인증, 커버로스", "보안 모델"], "필기 과목: 정보보안 일반", "purple"),
    (1, 2, "4부 시스템 보안", "23~41장", ["윈도우, 유닉스, 로그", "악성코드, 클라우드"], "필기 과목: 시스템 보안", "green"),
    (1, 1, "5부 네트워크 보안", "42~65장", ["TCP/IP, 서비스 거부 공격", "스노트, 방화벽, VPN"], "필기 과목: 네트워크 보안", "green"),
    (1, 0, "6부 애플리케이션 보안", "66~82장", ["메일, 웹, DNS, 데이터베이스", "침해사고 대응, 포렌식"], "필기 과목: 어플리케이션 보안", "green"),
    (2, 0, "7부 관리 및 법규", "83~96장", ["위험 관리, 업무 연속성", "인증 제도, 개인정보 보호법"], "필기 과목: 정보보안 관리 및 법규", "blue"),
    (2, 1, "8부 실전", "97~99장", ["전산망 점검 한 바퀴", "필기와 실기 모의고사"], "필기와 실기 전 범위", "brown"),
]


def draw(d):
    P = d.P
    for row, col, title, chapters, words, subject, color in PARTS:
        x, top = XS[col], TOPS[row]
        d.box(x, top - BH, BW, BH, P[color])
        cx = x + BW / 2
        d.text(cx, top - 2.7, title, size=12.5, weight="bold")
        d.text(cx, top - 5.7, chapters, size=11.5, color=P["accent"], weight="bold")
        for i, s in enumerate(words):
            d.text(cx, top - 9.0 - i * 2.7, s, size=11)
        d.text(cx, top - 15.4, subject, size=10, color=P["dim"])
    mid = [t - BH / 2 for t in TOPS]
    d.arrow(XS[0] + BW + 0.3, mid[0], XS[1] - 0.3, mid[0])
    d.arrow(XS[1] + BW + 0.3, mid[0], XS[2] - 0.3, mid[0])
    d.arrow(XS[2] + BW / 2, TOPS[0] - BH - 0.4, XS[2] + BW / 2, TOPS[1] + 0.4)
    d.arrow(XS[2] - 0.3, mid[1], XS[1] + BW + 0.3, mid[1])
    d.arrow(XS[1] - 0.3, mid[1], XS[0] + BW + 0.3, mid[1])
    d.arrow(XS[0] + BW / 2, TOPS[1] - BH - 0.4, XS[0] + BW / 2, TOPS[2] + 0.4)
    d.arrow(XS[0] + BW + 0.3, mid[2], XS[1] - 0.3, mid[2])


diagram("readme-roadmap", draw, w=9.6, h=YMAX * 0.128, ymax=YMAX)
