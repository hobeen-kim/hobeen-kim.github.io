"""2장: OR 양쪽에 인덱스가 있으면 결과를 합치고(index merge, BitmapOr), 한쪽이라도 없으면 전체를 읽는다."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽 패널: 양쪽 다 인덱스
    d.box(1.0, 2.0, 48.0, 46.0, P["blue"], ec=P["edge"], lw=0.8, r=0.02, alpha=0.45)
    d.text(2.5, 45.0, "user_id = 100 OR status = 'DELETED'", size=10.2, weight="bold", ha="left")

    d.box(4.0, 31.0, 18.0, 7.5, P["chip"])
    d.text(13.0, 36.0, "idx_user", size=10, weight="bold")
    d.text(13.0, 33.0, "user_id = 100", size=8.8, color=P["dim"])
    d.box(27.0, 31.0, 19.0, 7.5, P["chip"])
    d.text(36.5, 36.0, "idx_status", size=10, weight="bold")
    d.text(36.5, 33.0, "status = 'DELETED'", size=8.8, color=P["dim"])

    d.box(4.0, 20.5, 18.0, 5.5, P["green"])
    d.text(13.0, 23.25, "행 위치 10개", size=9.5)
    d.box(27.0, 20.5, 19.0, 5.5, P["green"])
    d.text(36.5, 23.25, "행 위치 2,000개", size=9.5)
    d.arrow(13.0, 30.6, 13.0, 26.4, color=P["accent"])
    d.arrow(36.5, 30.6, 36.5, 26.4, color=P["accent"])

    d.box(12.0, 10.0, 26.0, 6.0, P["purple"])
    d.text(25.0, 13.0, "합집합 (중복 제거)", size=9.8, weight="bold")
    d.arrow(13.0, 20.1, 20.0, 16.4, color=P["accent"])
    d.arrow(36.5, 20.1, 30.0, 16.4, color=P["accent"])
    d.text(25.0, 5.6, "테이블에서 2,010행만 읽는다", size=9.5, color=P["accent"], weight="bold")
    d.arrow(25.0, 9.6, 25.0, 7.2, color=P["accent"])

    # 오른쪽 패널: 한쪽 인덱스 없음
    d.box(51.0, 2.0, 48.0, 46.0, P["gray"], ec=P["edge"], lw=0.8, r=0.02, alpha=0.6)
    d.text(52.5, 45.0, "user_id = 100 OR amount = 5000", size=10.2, weight="bold", ha="left")

    d.box(54.0, 31.0, 18.0, 7.5, P["chip"])
    d.text(63.0, 36.0, "idx_user", size=10, weight="bold")
    d.text(63.0, 33.0, "user_id = 100", size=8.8, color=P["dim"])
    d.box(77.0, 31.0, 19.0, 7.5, P["chip"], ec=P["orange"], lw=1.6)
    d.text(86.5, 36.0, "인덱스 없음", size=10, weight="bold", color=P["orange"])
    d.text(86.5, 33.0, "amount = 5000", size=8.8, color=P["dim"])
    d.arrow(86.5, 30.6, 86.5, 22.0, color=P["orange"])
    d.text(88.0, 26.5, "찾으려면\n전부 읽어야 함", size=8.8, color=P["orange"], ha="left")

    # 테이블 전체 (작은 칸 여러 개)
    for i in range(14):
        d.box(55.0 + i * 3.0, 14.0, 2.6, 6.0, P["brown"], lw=0.7)
    d.text(76.0, 11.4, "테이블 전체 200,000행", size=9.2, color=P["dim"])
    d.text(76.0, 5.6, "결국 풀 테이블 스캔 (idx_user도 소용없다)", size=9.5, color=P["orange"], weight="bold")


diagram("02-or-index", draw, w=13, h=6.0, xmax=100, ymax=50)
