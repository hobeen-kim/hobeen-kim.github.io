"""CH63 5절 흩어진 로그가 관제 시스템을 지나 대응이 되기까지 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 44
SOURCES = [("메일 서버", "blue"), ("도메인 서버", "blue"), ("방화벽", "bg"), ("EDR", "bg")]


def draw(d):
    P, ax = d.P, d.ax
    # 장비마다 붙은 에이전트
    d.text(10, 41.6, "에이전트가 모아 보냄", size=SIZE, color=P["dim"])
    for i, (name, color) in enumerate(SOURCES):
        y = 31.6 - i * 7.6
        guard = color == "bg"
        d.box(2, y, 16, 5.8, P[color], ec=P["accent"] if guard else None, lw=2.0 if guard else 1.4)
        d.text(10, y + 2.9, name, size=SIZE)
        d.arrow(18.2, y + 2.9, 25.6, 24.0 - (i - 1.5) * 1.6, color=P["edge"], lw=1.4)

    # 정보 수집 서버
    d.box(26, 9.4, 21, 28.6, P["chip"])
    d.text(36.5, 41.6, "정보 수집 서버", size=SIZE, color=P["dim"])
    for i, label in enumerate(("수집", "분류", "변환")):
        y = 30.0 - i * 8.8
        d.box(29.5, y, 14, 5.8, P["green"])
        d.text(36.5, y + 2.9, label, size=SIZE)
        if i < 2:
            d.arrow(36.5, y - 0.1, 36.5, y - 2.8)

    # 통합 관제용 시스템
    d.box(54, 9.4, 18, 28.6, P["chip"])
    d.text(63, 41.6, "통합 관제용 시스템", size=SIZE, color=P["dim"])
    d.box(56.5, 25.6, 13, 7.6, P["purple"])
    d.text(63, 29.4, "분석\n(상관 분석)", size=SIZE)
    d.box(56.5, 12.4, 13, 7.0, P["brown"])
    d.text(63, 15.9, "경보", size=SIZE)
    d.arrow(63, 25.4, 63, 19.6, color=P["orange"], lw=2.0)
    d.path([(43.7, 15.3), (50.5, 15.3), (50.5, 29.4), (56.3, 29.4)])

    # SOAR
    d.box(79, 9.4, 20, 28.6, P["bg"], ec=P["accent"], lw=2.0)
    d.text(89, 41.6, "SOAR의 플레이북", size=SIZE, color=P["dim"])
    for i, label in enumerate(("자동: 주소 막기", "자동: PC 격리", "승인: 계정 잠금")):
        y = 30.0 - i * 8.8
        d.box(80.5, y, 17, 5.8, P["purple"] if i == 2 else P["gray"])
        d.text(89, y + 2.9, label, size=SIZE)
        if i < 2:
            d.arrow(89, y - 0.1, 89, y - 2.8)
    d.path([(69.7, 15.9), (75.2, 15.9), (75.2, 32.9), (80.3, 32.9)], color=P["orange"], lw=2.0)

    # 사람
    d.box(54, 1.0, 45, 5.2, P["gray"])
    d.text(76.5, 3.6, "관제 담당자: 정말 공격인지 판단하고, 큰 조치를 승인한다", size=SIZE)
    d.arrow(63, 9.2, 63, 6.4, color=P["accent"])
    d.arrow(89, 6.4, 89, 9.2, color=P["accent"])


diagram("63-soc-flow", draw, w=11.4, h=YMAX * 0.108, ymax=YMAX)
