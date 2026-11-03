"""2장: 문자열 컬럼 = 숫자(행마다 컬럼을 변환, 인덱스 못 씀) vs 숫자 컬럼 = 문자열 상수(상수 하나만 변환, 인덱스 사용)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽 패널: VARCHAR phone = 숫자
    d.box(1.0, 2.0, 55.0, 46.0, P["gray"], ec=P["edge"], lw=0.8, r=0.02, alpha=0.6)
    d.text(2.5, 45.2, "phone(VARCHAR) = 01012345678", size=10.5, weight="bold", ha="left")
    d.text(2.5, 41.6, "인덱스는 글자 순서로 정렬", size=9, color=P["dim"], ha="left")
    entries = ["' 1'", "'010-1234-5678'", "'01012345678'", "'1'", "'10'", "'1a'", "'9'"]
    numbers = ["1", "10", "1012345678", "1", "10", "1", "9"]
    same_as_one = {0, 3, 5}
    y = 36.6
    for i, (e, n) in enumerate(zip(entries, numbers)):
        yy = y - i * 4.15
        d.box(4.0, yy - 1.6, 17.0, 3.2, P["chip"], lw=1.0)
        d.text(12.5, yy, e, size=9)
        d.arrow(21.6, yy, 31.4, yy, color=P["orange"], lw=1.2)
        fc = P["brown"] if i in same_as_one else P["chip"]
        d.box(32.0, yy - 1.6, 12.0, 3.2, fc, lw=1.0)
        d.text(38.0, yy, n, size=9)
    d.text(26.5, 39.4, "행마다 숫자로", size=8.5, color=P["orange"])
    d.text(28.5, 7.6, "떨어져 있는 ' 1', '1', '1a' → 모두 1", size=8.8, color=P["dim"])
    d.text(28.5, 4.0, "모든 행을 바꿔 비교 → 인덱스 못 씀 (ALL)", size=9.8, color=P["orange"], weight="bold")

    # 오른쪽 패널: INT id = '1001'
    d.box(58.0, 2.0, 41.0, 46.0, P["blue"], ec=P["edge"], lw=0.8, r=0.02, alpha=0.5)
    d.text(59.5, 45.2, "id(INT) = '1001'", size=10.5, weight="bold", ha="left")
    d.text(59.5, 41.6, "인덱스는 숫자 순서로 정렬", size=9, color=P["dim"], ha="left")
    # 상수 변환 한 번
    d.box(60.0, 33.6, 11.0, 4.2, P["chip"], lw=1.0)
    d.text(65.5, 35.7, "'1001'", size=9.5)
    d.arrow(71.6, 35.7, 77.4, 35.7, color=P["accent"], lw=1.4)
    d.box(78.0, 33.6, 9.0, 4.2, P["green"], lw=1.0)
    d.text(82.5, 35.7, "1001", size=9.5)
    d.text(74.5, 38.6, "상수 한 번만", size=8.5, color=P["accent"])
    ids = ["998", "999", "1000", "1001", "1002", "1003"]
    for i, v in enumerate(ids):
        yy = 28.0 - i * 3.9
        fc = P["green"] if v == "1001" else P["chip"]
        d.box(76.0, yy - 1.5, 13.0, 3.0, fc, lw=1.0)
        d.text(82.5, yy, v, size=9)
    target_y = 28.0 - 3 * 3.9
    d.ax.annotate("", xy=(75.6, target_y), xytext=(82.5 - 6.8, 33.2),
                  arrowprops=dict(arrowstyle="-|>", color=P["accent"], lw=1.6, mutation_scale=14,
                                  connectionstyle="arc3,rad=0.35"))
    d.text(66.0, 22.0, "인덱스에서\n바로 찾기", size=9, color=P["accent"])
    d.text(78.5, 4.0, "인덱스 사용 (const)", size=9.8, color=P["accent"], weight="bold")


diagram("02-implicit-conversion", draw, w=13, h=6.6, xmax=100, ymax=50)
