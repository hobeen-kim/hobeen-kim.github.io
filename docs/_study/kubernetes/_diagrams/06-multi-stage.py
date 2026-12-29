"""06장 2절: 짓는 방에서 결과물만 쓰는 방으로 옮긴다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 짓는 방
    d.box(2, 5, 36, 34, P["chip"])
    d.text(20, 36.2, "짓는 방 (build)", size=11.5)
    for y, h, name, fc in ((26.2, 6.6, "psycopg2 (/install)", "green"),
                           (12.6, 12, "컴파일러와 헤더 파일\n260MB", "brown"),
                           (6.4, 5, "python:3.14-alpine", "gray")):
        d.box(5, y, 30, h, P[fc])
        d.text(20, y + h / 2, name, size=10)
    d.text(20, 2.2, "이미지에 남지 않는다", size=10, color=P["dim"])

    # 쓰는 방
    d.box(62, 5, 36, 34, P["chip"], ec=P["accent"], lw=2.2)
    d.text(80, 36.2, "쓰는 방 (이미지가 되는 곳)", size=11.5)
    for y, h, name, fc in ((26.2, 6.6, "psycopg2", "green"), (19.4, 5.2, "app.py", "brown"),
                           (12.8, 5.2, "libpq 0.5MB", "brown"), (6.4, 5, "python:3.14-alpine", "gray")):
        d.box(65, y, 30, h, P[fc])
        d.text(80, y + h / 2, name, size=10)
    d.text(80, 2.2, "80.2MB (한 방에서 지으면 448MB)", size=10, color=P["accent"])

    d.arrow(35.8, 29.5, 64.2, 29.5)
    d.text(50, 32.2, "COPY --from=build", size=10, color=P["accent"])


diagram("06-multi-stage", draw, w=11, h=4.6, ymax=41)
