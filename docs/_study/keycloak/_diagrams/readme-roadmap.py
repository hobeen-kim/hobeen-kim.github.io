"""소개 페이지의 학습 로드맵: 31장을 일곱 부로 (light/dark PNG)."""
from _common import diagram

TITLE_H, PITCH, PAD, BW = 4.6, 2.8, 1.4, 29.6
XS = [1.2, 35.2, 69.2]

PARTS = {
    "start": ("시작하기", "blue", [(1, "Keycloak이 맡는 일"), (2, "띄우고 첫 로그인까지"), (3, "핵심 개념")]),
    "reg": ("사람과 앱 등록하기", "blue", [(4, "Realm과 Organizations"), (5, "클라이언트"), (6, "서비스 계정"), (7, "사용자와 자격 증명"), (8, "역할과 그룹")]),
    "token": ("토큰과 세션", "green", [(9, "토큰에 담을 값"), (10, "세션과 토큰의 수명"), (11, "자원 단위 권한"), (12, "SAML 앱 연결"), (13, "토큰 교환")]),
    "auth": ("로그인 흐름과 보안", "purple", [(14, "로그인 흐름 바꾸기"), (15, "비밀번호 정책과 잠금"), (16, "OTP와 Passkey")]),
    "ext": ("바깥 계정 잇기", "brown", [(17, "LDAP과 SCIM"), (18, "소셜과 기업 계정")]),
    "spi": ("기능 넓히기", "brown", [(19, "로그인 화면 꾸미기"), (20, "SPI로 확장하기"), (21, "커스텀 Authenticator"), (22, "기존 회원 DB")]),
    "ops": ("운영하기", "gray", [(23, "운영 설정"), (24, "여러 대로 운영하기"), (25, "쿠버네티스"), (26, "DB와 성능"), (27, "Admin API와 자동화"), (28, "백업과 복구"), (29, "이벤트와 지표"), (30, "업그레이드"), (31, "종합 설계")]),
}


def box_h(key):
    return TITLE_H + len(PARTS[key][2]) * PITCH + PAD


ROW1 = max(box_h(k) for k in ("start", "reg", "token"))
STACK = box_h("auth") + 4 + box_h("ext")
ROW2 = max(box_h("ops"), STACK, box_h("spi"))
GAP = 8
YMAX = 1.2 + ROW1 + GAP + ROW2 + 1.2


def group(d, key, x, top):
    title, color, chapters = PARTS[key]
    P, h = d.P, box_h(key)
    d.box(x, top - h, BW, h, P[color])
    d.text(x + BW / 2, top - 2.45, title, size=12.5, weight="bold")
    for i, (no, name) in enumerate(chapters):
        cy = top - TITLE_H - PITCH * (i + 0.5)
        d.text(x + 5.4, cy, str(no), size=11, color=P["accent"], weight="bold", ha="right")
        d.text(x + 6.8, cy, name, size=11, ha="left")
    return top - h


def draw(d):
    m1, m2 = YMAX - 1.2 - ROW1 / 2, 1.2 + ROW2 / 2
    group(d, "start", XS[0], m1 + box_h("start") / 2)
    group(d, "reg", XS[1], m1 + box_h("reg") / 2)
    token_bottom = group(d, "token", XS[2], m1 + box_h("token") / 2)
    top2 = m2 + STACK / 2
    auth_bottom = group(d, "auth", XS[2], top2)
    group(d, "ext", XS[2], auth_bottom - 4)
    group(d, "spi", XS[1], m2 + box_h("spi") / 2)
    group(d, "ops", XS[0], m2 + box_h("ops") / 2)
    d.arrow(XS[0] + BW + 0.3, m1, XS[1] - 0.3, m1)
    d.arrow(XS[1] + BW + 0.3, m1, XS[2] - 0.3, m1)
    d.arrow(XS[2] + BW / 2, token_bottom - 0.5, XS[2] + BW / 2, top2 + 0.5)
    d.arrow(XS[2] + BW / 2, auth_bottom - 0.2, XS[2] + BW / 2, auth_bottom - 3.8)
    d.arrow(XS[2] - 0.3, m2, XS[1] + BW + 0.3, m2)
    d.arrow(XS[1] - 0.3, m2, XS[0] + BW + 0.3, m2)


diagram("readme-roadmap", draw, w=9.6, h=YMAX * 0.128, ymax=YMAX)
