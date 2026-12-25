"""소개 페이지의 학습 로드맵: 아홉 부의 흐름 (light/dark PNG)."""
from _common import diagram

BW, TITLE_H, PITCH, PAD = 21.4, 7.4, 3.0, 1.2
XS = [0.8, 26.4, 52.0, 77.6]
GAP = 4.2

PARTS = {
    "why": ("왜, 무엇을", "1~4장", "gray", ["스마트농업의 뜻", "숫자로 본 농촌", "작물이 자라는 이치", "기술의 지도"]),
    "sense": ("땅과 공기를 재기", "5~9장", "blue", ["흙 속의 물", "온도와 빛", "밭에서 서버까지"]),
    "sky": ("하늘에서 보기", "10, 11장", "blue", ["잎이 되돌리는 빛", "위성 사진"]),
    "place": ("위치와 기계", "13~17장", "blue", ["GNSS와 RTK", "자동조향", "CAN과 ISOBUS"]),
    "house": ("온실과 축사", "22~26장", "green", ["온실의 날씨", "제어기와 양액", "식물공장과 축사"]),
    "field": ("자리마다 다르게", "18~21장", "green", ["처방 지도", "물 주는 때와 양"]),
    "robot": ("스스로 움직이는 기계", "27~31장", "green", ["자율주행과 경로", "사람이 없을 때의 안전", "풀 뽑고 열매 따는 로봇"]),
    "data": ("자료로 정하기", "32~34장", "purple", ["병든 잎 알아보기", "수확 어림하기", "농장의 장부"]),
    "plan": ("현실과 종합", "35~37장", "brown", ["비용과 효과", "표준과 생태계", "세 해 계획"]),
}


def box_h(key):
    return TITLE_H + len(PARTS[key][3]) * PITCH + PAD


COL2, COL3 = ("sense", "sky", "place"), ("house", "field", "robot")
H = sum(box_h(k) for k in COL2) + 2 * GAP
YMAX = H + 1.6


def group(d, key, x, mid):
    title, chapters, color, lines = PARTS[key]
    P, h = d.P, box_h(key)
    top = mid + h / 2
    d.box(x, top - h, BW, h, P[color])
    d.text(x + BW / 2, top - 2.3, title, size=12.3, weight="bold")
    d.text(x + BW / 2, top - 5.1, chapters, size=10.5, color=P["accent"])
    for i, s in enumerate(lines):
        d.text(x + BW / 2, top - TITLE_H - PITCH * (i + 0.5), s, size=10.6)


def column(keys):
    """위에서 아래로 쌓은 상자들의 가운데 높이."""
    top, mids = YMAX - 0.8, {}
    for k in keys:
        mids[k] = top - box_h(k) / 2
        top -= box_h(k) + GAP
    return mids


def draw(d):
    m2, m3 = column(COL2), column(COL3)
    mid = YMAX / 2
    group(d, "why", XS[0], mid)
    for k in COL2:
        group(d, k, XS[1], m2[k])
    for k in COL3:
        group(d, k, XS[2], m3[k])
    data_mid, plan_mid = mid + (box_h("data") + 7) / 2, mid - (box_h("plan") + 7) / 2
    group(d, "data", XS[3], data_mid)
    group(d, "plan", XS[3], plan_mid)
    g = 0.25
    for k, off in zip(COL2, (4.5, 0, -4.5)):
        d.arrow(XS[0] + BW + g, mid + off, XS[1] - g, m2[k] - (m2[k] - mid) * 0.12)
    links = [("sense", "house", 0, 0), ("sense", "field", -3.4, 3.2), ("sky", "field", 0, 0), ("place", "field", 3.4, -3.2), ("place", "robot", 0, 0)]
    for a, b, oa, ob in links:
        d.arrow(XS[1] + BW + g, m2[a] + oa, XS[2] - g, m3[b] + ob)
    for k, off in zip(COL3, (4.0, 0, -4.0)):
        d.arrow(XS[2] + BW + g, m3[k] - (m3[k] - data_mid) * 0.1, XS[3] - g, data_mid + off)
    d.arrow(XS[3] + BW / 2, data_mid - box_h("data") / 2 - 0.4, XS[3] + BW / 2, plan_mid + box_h("plan") / 2 + 0.4)


diagram("readme-roadmap", draw, w=9.8, h=YMAX * 0.128, ymax=YMAX)
