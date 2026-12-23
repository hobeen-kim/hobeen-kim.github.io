"""CH41 2절 견적서 사건을 사이버 킬체인의 일곱 단계에 놓고 단계마다 끊을 대책을 붙인 그림 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 38
GAP, X0 = 2.3, 1.0
W = (98 - GAP * 6) / 7
STAGES = [
    ("1 정찰", "누리집과\n채용 공고 읽기", "공개하는\n정보 줄이기"),
    ("2 무기화", "견적서에\n코드 담기", None),
    ("3 전달", "거래처를\n사칭한 메일", "메일 검사,\n직원 교육"),
    ("4 악용", "매크로가\n파워셸 실행", "매크로 차단,\n패치"),
    ("5 설치", "예약 작업\n등록", "EDR, 자동\n실행 점검"),
    ("6 명령 제어", "한 시간마다\n바깥에 접속", "나가는 접속\n감시, 차단"),
    ("7 목적 달성", "품종 기록\n3.2GB 유출", "최소 권한,\n유출 방지"),
]


def left(i):
    return X0 + i * (W + GAP)


def draw(d):
    P, ax = d.P, d.ax
    for a, b, label in ((0, 1, "새싹농장 밖에서"), (2, 6, "새싹농장 안에서")):
        x1, x2 = left(a), left(b) + W
        ax.plot([x1, x2], [33.4, 33.4], color=P["edge"], lw=1.4, zorder=2)
        d.text((x1 + x2) / 2, 35.8, label, size=SIZE + 0.5, color=P["dim"])

    for i, (name, scene, cut) in enumerate(STAGES):
        x, cx = left(i), left(i) + W / 2
        d.box(x, 16.6, W, 14.4, P["brown"])
        d.text(cx, 27.6, name, size=SIZE + 1, weight="bold")
        d.text(cx, 21.6, scene, size=SIZE)
        if i < len(STAGES) - 1:
            d.arrow(x + W - 0.2, 23.8, left(i + 1) + 0.3, 23.8, color=P["orange"], lw=2.0)
        if cut:
            ax.plot([cx, cx], [10.8, 16.4], color=P["accent"], lw=2.0, zorder=2)
            d.box(x, 1.2, W, 9.6, P["bg"], ec=P["accent"], lw=2.0)
            d.text(cx, 6.0, cut, size=SIZE)
        else:
            d.text(cx, 6.0, "손이 닿지\n않는다", size=SIZE, color=P["dim"])


diagram("41-kill-chain", draw, w=12.4, h=YMAX * 0.112, ymax=YMAX)
