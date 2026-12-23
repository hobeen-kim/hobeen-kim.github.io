"""CH73 2절 요청이 지나가는 길에 놓은 보안약점의 일곱 유형 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 25.5, 11, 9, P["gray"])
    d.text(6.5, 30, "요청", size=13)
    d.box(16, 1.5, 61, 43, P["chip"])
    d.text(46.5, 41.6, "프로그램", size=13, weight="bold")
    cells = [
        (18.5, 25, 19, "입력데이터\n검증 및 표현", "17"), (40.5, 25, 15, "보안기능", "16"), (58.5, 25, 16, "시간 및 상태", "2"),
        (18.5, 6, 19, "에러처리", "3"), (40.5, 6, 15, "코드오류", "5"), (58.5, 6, 16, "캡슐화", "4"),
    ]
    for x, y, w, name, n in cells:
        d.box(x, y, w, 11, P["blue"], ec=P["accent"] if n == "17" else None, lw=2.2 if n == "17" else 1.4)
        d.text(x + w / 2, y + 6.8, name, size=12)
        d.text(x + w / 2, y + 2.0, n, size=11.5, color=P["accent"], weight="bold")
    d.arrow(12.3, 30, 18.2, 30)
    d.arrow(37.8, 30, 40.2, 30)
    d.arrow(55.8, 30, 58.2, 30)
    d.box(83, 25, 16, 11, P["green"])
    d.text(91, 30.5, "빌려 쓰는 기능\n(라이브러리)", size=11.5)
    d.arrow(74.8, 30, 82.7, 30)
    d.text(89.6, 39.4, "API 오용", size=12)
    d.text(95.6, 39.4, "2", size=11.5, color=P["accent"], weight="bold")
    d.box(83, 6, 16, 11, P["gray"])
    d.text(91, 11.5, "응답", size=13)
    d.arrow(77.3, 11.5, 82.7, 11.5)
    d.path([(28, 24.7), (28, 17.3)], color=P["orange"], ls="--")
    d.text(29.2, 21, "실패하면", size=11, color=P["orange"], ha="left")


diagram("73-seven-types", draw, w=11.5, h=5.2, ymax=46)
