"""소개 페이지의 학습 로드맵: 32장을 여섯 부로 (light/dark PNG)."""
from _common import diagram

TITLE_H, PITCH, PAD, BW = 4.6, 2.8, 1.4, 29.6
XS = [1.2, 35.2, 69.2]

PARTS = {
    "eye": ("사고를 읽는 눈", "blue", [(1, "지킬 것과 위험"), (2, "공격은 사슬이다"), (3, "누가 왜 공격하나"), (4, "해시, 암호화, 서명")]),
    "people": ("사람과 계정", "green", [(5, "속아서 여는 문"), (6, "훔친 비밀번호"), (7, "다중 인증과 Passkey"), (8, "비밀값과 남은 권한")]),
    "code": ("코드와 공급망", "brown", [(9, "남의 데이터가 열릴 때"), (10, "입력이 명령이 될 때"), (11, "패치가 늦을 때"), (12, "가져다 쓰는 코드"), (13, "빌드와 배포")]),
    "cloud": ("클라우드와 서비스", "purple", [(14, "클라우드의 열린 문"), (15, "서버에게 시키는 심부름"), (16, "컨테이너와 쿠버네티스"), (17, "안에서 옮겨 다닐 때"), (18, "연동된 서비스"), (19, "랜섬웨어와 백업")]),
    "ai": ("AI가 표적일 때", "chip", [(20, "LLM 앱의 새 자리"), (21, "프롬프트 인젝션"), (22, "AI에 넘긴 자료"), (23, "도구를 쥔 AI"), (24, "MCP와 저장소의 설정"), (25, "공격자가 없던 사고"), (26, "모델의 공급망")]),
    "respond": ("알아채고 대응하기", "gray", [(27, "알아채기"), (28, "사고가 났을 때"), (29, "국내 대형 사고"), (30, "만들 때부터"), (31, "법과 기준"), (32, "작은 팀의 계획")]),
}


def box_h(key):
    return TITLE_H + len(PARTS[key][2]) * PITCH + PAD


ROW1 = max(box_h(k) for k in ("eye", "people", "code"))
ROW2 = max(box_h(k) for k in ("cloud", "ai", "respond"))
GAP = 6.6
YMAX = 1.2 + ROW1 + GAP + ROW2 + 1.2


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
    m1, m2 = YMAX - 1.2 - ROW1 / 2, 1.2 + ROW2 / 2
    group(d, "eye", XS[0], m1)
    group(d, "people", XS[1], m1)
    code_bottom, _ = group(d, "code", XS[2], m1)
    _, cloud_top = group(d, "cloud", XS[2], m2)
    group(d, "ai", XS[1], m2)
    group(d, "respond", XS[0], m2)
    d.arrow(XS[0] + BW + 0.3, m1, XS[1] - 0.3, m1)
    d.arrow(XS[1] + BW + 0.3, m1, XS[2] - 0.3, m1)
    d.arrow(XS[2] + BW / 2, code_bottom - 0.5, XS[2] + BW / 2, cloud_top + 0.5)
    d.arrow(XS[2] - 0.3, m2, XS[1] + BW + 0.3, m2)
    d.arrow(XS[1] - 0.3, m2, XS[0] + BW + 0.3, m2)


diagram("readme-roadmap", draw, w=9.6, h=YMAX * 0.128, ymax=YMAX)
