"""3장 1절 지연 로딩과 프록시: 글 조회 직후 프록시, getName() 때 SELECT, 채워진 회원 (light/dark PNG)."""
from _common import diagram


def field_rows(d, x, y_top, w, rows, fc, ec=None, dashed=False, row_h=4.2):
    for i, (txt, col) in enumerate(rows):
        yy = y_top - row_h * (i + 1)
        d.box(x, yy, w, row_h, fc, ec=ec, lw=1.0)
        d.text(x + 1.2, yy + row_h / 2, txt, size=9.4, ha="left", color=col)


def draw(d):
    P = d.P
    # ① 글 조회 직후
    d.text(15, 46.5, "① 글을 조회한 직후", size=10.5, weight="bold")
    d.box(3, 25, 24, 18, P["blue"])
    d.text(15, 40.5, "Post (글1)", size=10, weight="bold")
    field_rows(d, 5, 38, 20, [("id = 1", None), ("title = 글1", None), ("author = ●", P["accent"])],
               P["chip"])
    # 프록시
    d.ax.plot([22.5, 22.5], [27.1, 20.5], color=P["accent"], lw=1.6, zorder=4)
    d.arrow(22.5, 20.6, 22.5, 18.6, color=P["accent"])
    d.box(4, 4, 23, 14.5, P["bg"], ec=P["orange"], lw=1.6)
    d.ax.patches[-1].set_linestyle("--")
    d.text(15.5, 15.6, "Member 프록시", size=10, weight="bold", color=P["orange"])
    d.text(15.5, 10.9, "id = 1 (알고 있음)", size=9.2)
    d.text(15.5, 7.0, "name = ? (아직 모름)", size=9.2, color=P["dim"])

    # ② getName() 호출 → SELECT
    d.text(50, 46.5, "② getName()을 부르는 순간", size=10.5, weight="bold")
    d.arrow(28, 11, 37.5, 26, color=P["orange"], rad=-0.15)
    d.box(38, 22, 25, 16, P["brown"])
    d.text(50.5, 30, "SELECT id, name\nFROM members\nWHERE id = 1", size=9.4)
    d.box(41, 4, 19, 11, P["gray"])
    d.text(50.5, 9.5, "DB\nmembers 테이블", size=9.4)
    d.arrow(48, 21.8, 48, 15.4, color=P["accent"])
    d.arrow(53, 15.4, 53, 21.8, color=P["accent"])
    d.text(55, 18.6, "1행", size=8.6, color=P["dim"], ha="left")

    # ③ 채워진 Member
    d.text(84, 46.5, "③ 프록시가 채워진다", size=10.5, weight="bold")
    d.arrow(63.5, 30, 71.5, 30, color=P["accent"])
    d.box(72, 20, 24, 18, P["green"])
    d.text(84, 35.3, "Member", size=10, weight="bold")
    field_rows(d, 74, 32.8, 20, [("id = 1", None), ("name = 회원1", P["accent"])], P["chip"])
    d.text(84, 14.5, "같은 회원은\n다시 조회하지 않는다", size=9, color=P["dim"])


diagram("03-lazy-proxy", draw, w=12, h=6, xmax=100, ymax=50)
