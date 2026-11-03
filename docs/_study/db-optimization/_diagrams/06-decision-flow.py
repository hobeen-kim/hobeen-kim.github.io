"""CH6 5절 반정규화 판단 흐름: 실행 계획 분석부터 반정규화 적용까지 (light/dark PNG)."""
from _common import diagram

X, W, H = 4, 24, 6.4


def node(d, x, y, w, h, s, fc, ec=None, color=None, size=9.4):
    d.box(x, y, w, h, fc, ec=ec)
    d.text(x + w / 2, y + h / 2, s, size=size, color=color)


def draw(d):
    P = d.P
    ys = [53, 43, 33, 23, 13, 3]
    labels = ["성능 문제 발생", "쿼리 실행 계획 분석", "읽기/쓰기 비율 확인",
              "데이터 변경 빈도?", "일관성 요구 수준?", "반정규화 적용"]
    fills = [P["blue"], P["purple"], P["purple"], P["purple"], P["purple"], P["green"]]
    for y, s, fc in zip(ys, labels, fills):
        node(d, X, y, W, H, s, fc, size=9.8)
    downs = ["", "해결 안 됨", "읽기 많음", "변경 드묾", "약간의 지연 허용"]
    for i in range(5):
        y_from = ys[i]
        y_to = ys[i + 1] + H
        d.arrow(X + W / 2, y_from - 0.2, X + W / 2, y_to + 0.2, color=P["accent"])
        if downs[i]:
            d.text(X + W / 2 + 1.2, (y_from + y_to) / 2, downs[i], size=8.6, color=P["accent"], ha="left")

    exits = [(43, "인덱스/쿼리 최적화로 해결", "정규화 유지"),
             (33, "쓰기 많음", "캐시 레이어 검토"),
             (23, "자주 변경", "Redis 카운터 캐시 검토"),
             (13, "즉각 일관성 필수", "쓰기 최적화 검토")]
    for y, cond, dest in exits:
        yc = y + H / 2
        d.arrow(X + W + 0.2, yc, 63.8, yc, color=P["orange"])
        d.text(X + W + 3, yc + 1.6, cond, size=8.6, color=P["orange"], ha="left")
        node(d, 64, y, 32, H, dest, P["gray"], size=9.4)

    yc = ys[5] + H / 2
    d.arrow(X + W + 0.2, yc, 63.8, yc, color=P["accent"])
    node(d, 64, ys[5], 32, H, "요약 테이블 / 카운터 캐시 / JSON 컬럼", P["chip"], ec=P["accent"], color=P["accent"])


diagram("06-decision-flow", draw, w=12, h=6.8, xmax=100, ymax=60.5)
