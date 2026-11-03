"""9장: gh-ost 동작 (트리거 없이 binlog를 레플리카처럼 받아 고스트 테이블에 적용) + 단계 흐름."""
from _common import diagram


def draw(d):
    P = d.P
    # 애플리케이션
    d.box(2, 48, 18, 8, P["purple"])
    d.text(11, 53.6, "애플리케이션", size=10.5, weight="bold")
    d.text(11, 50.3, "평소처럼 쓰기", size=9.3)

    # 프라이머리
    d.box(25, 24, 37, 33, P["blue"])
    d.text(43.5, 54.3, "프라이머리", size=11.5, weight="bold")
    d.box(28, 45, 31, 5.4, P["chip"])
    d.text(43.5, 47.7, "orders (원본)", size=10)
    d.box(28, 35.5, 31, 5.4, P["green"], ec=P["accent"], lw=1.8)
    d.text(43.5, 38.2, "_orders_gho (고스트, 새 구조)", size=10, weight="bold")
    d.box(28, 26.5, 31, 5.4, P["chip"])
    d.text(43.5, 29.2, "_orders_ghc (진행 기록, 하트비트)", size=9.3, color=P["dim"])

    # 레플리카와 gh-ost
    d.box(70, 45, 28, 11, P["gray"])
    d.text(84, 52.6, "레플리카", size=11, weight="bold")
    d.text(84, 48.4, "binlog (ROW 형식)", size=9.5, color=P["dim"])
    d.box(70, 25, 28, 13, P["brown"], ec=P["orange"], lw=1.8)
    d.text(84, 34.6, "gh-ost", size=11.5, weight="bold")
    d.text(84, 29.4, "레플리카인 척 binlog를 받아\norders 변경만 골라 적용", size=9.3)

    # 화살표
    d.arrow(20, 52, 27.8, 48.4, color=P["violet"])
    d.arrow(62, 51, 69.8, 51, color=P["dim"])
    d.text(66, 53, "복제", size=9.3, color=P["dim"])
    d.arrow(84, 45, 84, 38.3, color=P["orange"])
    d.text(85.2, 41.6, "binlog 이벤트", size=9.3, color=P["orange"], ha="left")
    d.arrow(70, 33.5, 59.3, 38.2, color=P["orange"])
    d.text(64.5, 39.5, "적용", size=9.3, color=P["orange"])
    d.arrow(43.5, 45, 43.5, 41.1, color=P["accent"])
    d.text(45, 43, "청크 복사 (기본 1000행)", size=9, color=P["accent"], ha="left")
    d.arrow(70, 28, 59.3, 29.2, color=P["dim"], ls="--", lw=1.2)

    # 아래: 단계 흐름
    steps = ["1 고스트·기록\n테이블 생성", "2 binlog\n스트리밍 시작", "3 기존 데이터\n청크 복사",
             "4 남은 binlog\n이벤트 소진", "5 RENAME으로\n테이블 교체", "6 완료\n(옛 테이블 _orders_del)"]
    w, gap, x0, y0, h = 14, 2.4, 2, 4, 9
    for i, s in enumerate(steps):
        x = x0 + i * (w + gap)
        fc = P["green"] if i == 4 else P["chip"]
        d.box(x, y0, w, h, fc)
        d.text(x + w / 2, y0 + h / 2, s, size=9.5)
        if i < len(steps) - 1:
            d.arrow(x + w + 0.1, y0 + h / 2, x + w + gap - 0.1, y0 + h / 2, color=P["dim"], lw=1.4)
    # 3단계 반복 고리
    x3 = x0 + 2 * (w + gap)
    d.arrow(x3 + w - 2.5, y0 + h, x3 + 2.5, y0 + h, color=P["accent"], rad=0.9, lw=1.4)
    d.text(x3 + w / 2, 18.9, "복사가 끝날 때까지 반복", size=9, color=P["accent"])


diagram("09-gh-ost", draw, w=12, h=7.2, xmax=100, ymax=60)
