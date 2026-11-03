"""3장: INSERT한 행이 DEFAULT 채우기와 제약 조건 검사를 거쳐 저장되거나 거부되는 흐름."""
from _common import diagram


def draw(d):
    P = d.P
    # 1. INSERT
    d.box(2, 20, 15, 10, P["blue"])
    d.text(9.5, 25, "INSERT\n한 행", size=11, weight="bold")
    d.arrow(17.4, 25, 21.6, 25)
    # 2. DEFAULT
    d.box(22, 20, 17, 10, P["gray"])
    d.text(30.5, 25, "DEFAULT\n빠진 컬럼에 기본값", size=10)
    d.arrow(39.4, 25, 43.6, 25)
    # 3. 제약 조건 검사
    d.box(44, 4, 25, 42, P["purple"])
    d.text(56.5, 42, "제약 조건 검사", size=11.5, weight="bold")
    checks = ["NOT NULL", "UNIQUE, PRIMARY KEY", "FOREIGN KEY", "CHECK"]
    for i, c in enumerate(checks):
        y = 32 - i * 7.5
        d.box(46.5, y, 20, 5, P["chip"], lw=1.0)
        d.text(56.5, y + 2.5, c, size=10)
    # 4. 결과
    d.box(77, 30, 21, 10, P["green"])
    d.text(87.5, 35, "테이블에 저장", size=11, weight="bold")
    d.box(77, 7, 21, 13, P["brown"])
    d.text(87.5, 15.2, "오류 반환", size=11, weight="bold")
    d.text(87.5, 10.6, "저장되지 않음", size=9.5, color=P["dim"])
    d.arrow(69.4, 33, 76.6, 35)
    d.text(73, 37.6, "모두 통과", size=9, color=P["accent"])
    d.arrow(69.4, 17, 76.6, 14, color=P["orange"])
    d.text(73, 19.6, "하나라도 위반", size=9, color=P["orange"])


diagram("03-constraint-check", draw, w=12, h=6, xmax=100, ymax=50)
