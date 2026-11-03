"""12장: UPDATE와 COMMIT 뒤 더티 페이지와 리두 로그, 나중의 플러시."""
from _common import diagram


def draw(d):
    P = d.P
    # SQL
    d.box(2, 31, 27, 17, P["purple"])
    d.text(15.5, 44.5, "UPDATE users", size=9.5, weight="bold")
    d.text(15.5, 41.0, "SET name = 'Kim'", size=9.5)
    d.text(15.5, 37.5, "WHERE id = 300;", size=9.5)
    d.text(15.5, 34.0, "COMMIT;", size=9.5, weight="bold")

    # 메모리
    d.box(36, 25, 82, 25, P["blue"], alpha=0.7)
    d.text(77, 46.8, "메모리", size=10.5, weight="bold")
    d.box(42, 28.5, 24, 14, P["chip"], ec=P["orange"], lw=2.4)
    d.text(54, 38.8, "페이지 2", size=10.5, weight="bold")
    d.text(54, 34.6, "더티 페이지", size=9.5, color=P["orange"], weight="bold")
    d.text(54, 31.2, "(디스크와 내용이 다름)", size=8.3, color=P["dim"])
    d.box(84, 30, 26, 11, P["chip"])
    d.text(97, 37.5, "로그 버퍼", size=10, weight="bold")
    d.text(97, 33.6, "id 300의 name을 Kim으로", size=8.3, color=P["dim"])

    # 디스크
    d.box(36, 1.5, 82, 15, P["brown"], alpha=0.7)
    d.text(77, 13.6, "디스크", size=10.5, weight="bold")
    d.box(42, 3.5, 30, 8, P["chip"])
    d.text(57, 7.5, "데이터 파일 (users.ibd)", size=9.2)
    d.box(82, 3.5, 30, 8, P["chip"])
    d.text(97, 7.5, "리두 로그 (끝에 덧붙인다)", size=9.2)

    # ① 메모리의 페이지만 고친다
    d.arrow(29.3, 38, 41.7, 36, color=P["accent"])
    d.text(15.5, 27.5, "① 메모리의 페이지만 고친다", size=9.2, color=P["accent"], weight="bold")
    # ② 커밋할 때 리두 로그를 디스크에 쓴다
    d.arrow(97, 29.7, 97, 11.8, color=P["violet"], lw=2)
    d.text(99, 22.5, "② 커밋할 때 쓴다", size=9.2, color=P["violet"], weight="bold", ha="left")
    # ③ 나중에 플러시
    d.arrow(54, 28.2, 54, 11.8, color=P["orange"], lw=2, ls="--")
    d.text(56, 22.5, "③ 나중에 모아서 쓴다 (플러시)", size=9.2, color=P["orange"],
           weight="bold", ha="left")
    # 로그 버퍼로
    d.arrow(66.3, 35.5, 83.7, 35.5, color=P["violet"], lw=1.4)
    d.text(75, 38, "변경 기록", size=8.5, color=P["violet"])


diagram("12-dirty-flush", draw, w=12, h=5.0, xmax=120, ymax=50)
