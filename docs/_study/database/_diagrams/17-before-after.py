"""17장: 실습 튜닝 전후 비교 (MySQL 8.4.13, 10만 행, 5회 측정 중앙값) (원본 mermaid 대체)."""
from _common import diagram

STAGES = [
    ("튜닝 전", ["WHERE YEAR(order_date) = 2024", "type ALL, 읽은 행 100,000"], 21.1, "brown"),
    ("인덱스 + 범위 조건", ["옵티마이저는 ALL 선택 (21.9ms)", "강제하면 range, 23,270행"], 20.5, "blue"),
    ("커버링 인덱스", ["range + Using index", "인덱스만 23,270행"], 10.5, "green"),
]


def draw(d):
    P = d.P
    A = P["accent"]
    xs = [2, 42, 82]
    bw = 36
    for (title, lines, ms, color), x in zip(STAGES, xs):
        d.box(x, 22, bw, 22, P[color])
        d.text(x + bw / 2, 39.6, title, size=11, weight="bold")
        d.text(x + bw / 2, 33.4, lines[0], size=8.8)
        d.text(x + bw / 2, 28.6, lines[1], size=8.8)
        # 시간 막대 (21.1ms = 막대 전체 폭)
        full = bw - 4
        d.box(x + 2, 8, full, 6, P["chip"], lw=0.8)
        d.box(x + 2, 8, full * ms / 21.1, 6, P["accent"] if ms < 15 else P["orange"],
              ec=P["edge"], lw=0.8, alpha=0.9)
        d.text(x + bw / 2, 4.2, f"{ms}ms", size=10.5, weight="bold")
    d.arrow(38.3, 33, 41.7, 33, color=A, lw=2)
    d.arrow(78.3, 33, 81.7, 33, color=A, lw=2)


diagram("17-before-after", draw, w=11.5, h=4.4, xmax=120, ymax=46)
