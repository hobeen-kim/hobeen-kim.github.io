"""소개 페이지의 학습 로드맵: 29장을 일곱 부로 (light/dark PNG)."""
from _common import diagram

TITLE_H, PITCH, PAD, BW = 4.6, 2.8, 1.4, 29.6
XS = [1.2, 35.2, 69.2]

PARTS = {
    "why": ("왜 필요한가", "blue", [(1, "비밀번호를 빌려주던 시절"), (2, "세션과 토큰"), (3, "인증과 인가"), (4, "권한을 빌려준다는 것")]),
    "flow": ("OAuth 2.0의 흐름", "blue", [(5, "네 역할과 두 엔드포인트"), (6, "인가 코드 흐름"), (7, "PKCE"), (8, "배치와 기기의 흐름"), (9, "토큰의 한살이"), (10, "OAuth 2.1")]),
    "oidc": ("OpenID Connect", "green", [(11, "OIDC가 필요한 까닭"), (12, "JWT와 서명"), (13, "ID 토큰 검증"), (14, "Discovery와 UserInfo")]),
    "sec": ("보안", "brown", [(15, "OAuth를 노리는 공격"), (16, "토큰 지키기"), (17, "브라우저 앱과 BFF"), (18, "휴대폰 앱의 로그인")]),
    "spring": ("Spring으로 구현하기", "purple", [(19, "로그인 붙이기"), (20, "API 지키기"), (21, "카카오와 네이버"), (22, "Keycloak 세우기")]),
    "ops": ("여러 서비스와 운영", "gray", [(23, "SSO와 로그아웃"), (24, "SAML과 계정 연동"), (25, "기록과 이상 징후")]),
}

LAST = ("새로운 길과 종합", "chip", [(26, "Passkey"), (27, "더 단단한 요청"), (28, "AI 에이전트의 권한"), (29, "종합 설계")])


def box_h(key):
    return TITLE_H + len(PARTS[key][2]) * PITCH + PAD


ROW1 = max(box_h(k) for k in ("why", "flow", "oidc"))
ROW2 = max(box_h(k) for k in ("sec", "spring", "ops"))
GAP = 6.6
ROW3 = TITLE_H + PITCH + PAD
YMAX = 1.2 + ROW1 + GAP + ROW2 + GAP + ROW3 + 1.2


def group(d, key, x, mid):
    title, color, chapters = PARTS[key]
    P, h = d.P, box_h(key)
    top = mid + h / 2
    d.box(x, top - h, BW, h, P[color])
    d.text(x + BW / 2, top - 2.45, title, size=12.5, weight="bold")
    for i, (no, name) in enumerate(chapters):
        cy = top - TITLE_H - PITCH * (i + 0.5)
        d.text(x + 5.4, cy, str(no), size=11, color=P["accent"], weight="bold", ha="right")
        d.text(x + 6.8, cy, name, size=11, ha="left")
    return top - h, top


def draw(d):
    m1, m2 = YMAX - 1.2 - ROW1 / 2, 1.2 + ROW3 + GAP + ROW2 / 2
    group(d, "why", XS[0], m1)
    flow_bottom, _ = group(d, "flow", XS[1], m1)
    oidc_bottom, _ = group(d, "oidc", XS[2], m1)
    _, sec_top = group(d, "sec", XS[2], m2)
    _, spring_top = group(d, "spring", XS[1], m2)
    ops_bottom, _ = group(d, "ops", XS[0], m2)
    d.arrow(XS[0] + BW + 0.3, m1, XS[1] - 0.3, m1)
    d.arrow(XS[1] + BW + 0.3, m1, XS[2] - 0.3, m1)
    d.arrow(XS[2] + BW / 2, oidc_bottom - 0.5, XS[2] + BW / 2, sec_top + 0.5)
    d.arrow(XS[2] - 0.3, m2, XS[1] + BW + 0.3, m2)
    d.arrow(XS[1] - 0.3, m2, XS[0] + BW + 0.3, m2)
    # 마지막 부는 아래에 넓게 깐다
    title, color, chapters = LAST
    P, w = d.P, XS[2] + BW - XS[0]
    d.box(XS[0], 1.2, w, ROW3, P[color])
    d.text(XS[0] + w / 2, 1.2 + ROW3 - 2.45, title, size=12.5, weight="bold")
    for i, (no, name) in enumerate(chapters):
        x = XS[0] + 1.6 + i * (w - 1.6) / 4
        d.text(x + 3.4, 1.2 + PAD + PITCH / 2, str(no), size=11, color=P["accent"], weight="bold", ha="right")
        d.text(x + 4.6, 1.2 + PAD + PITCH / 2, name, size=11, ha="left")
    d.arrow(XS[0] + BW / 2, ops_bottom - 0.5, XS[0] + BW / 2, 1.2 + ROW3 + 0.5)


diagram("readme-roadmap", draw, w=9.6, h=YMAX * 0.128, ymax=YMAX)
