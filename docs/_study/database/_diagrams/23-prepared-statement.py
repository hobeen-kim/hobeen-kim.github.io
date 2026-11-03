"""23장 3절: SQL 틀을 먼저 파싱해 구조를 확정하고, 값은 나중에 값 자리에만 들어가는 PreparedStatement."""
from _common import diagram

MONO = ["Menlo", "Apple SD Gothic Neo"]  # 한글은 고딕으로 대체


def mono(d, x, y, s, size=8.4, color=None, ha="left"):
    d.ax.text(x, y, s, fontsize=size, family=MONO, color=color or d.P["text"],
              ha=ha, va="center", zorder=5)


def draw(d):
    P = d.P
    # 애플리케이션
    d.box(1, 2, 20, 44, P["gray"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(2.5, 43.4, "애플리케이션", size=10, weight="bold", ha="left")
    d.box(3, 33, 16, 6, P["blue"])
    mono(d, 11, 36, "prepareStatement\n(sql)", size=7.8, ha="center")
    d.box(3, 13, 16, 8, P["blue"])
    mono(d, 11, 17, "setString(1, id)\nsetString(2, pw)\nexecuteQuery()", size=7.4, ha="center")

    # DB 서버
    d.box(46, 1, 53, 46, P["gray"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(47.5, 44.4, "DB 서버", size=10, weight="bold", ha="left")

    # ① 틀 전송
    d.arrow(19.3, 36, 47.7, 39.2)
    d.text(33, 41.6, "① SQL 틀만 먼저 보낸다", size=8.6, color=P["accent"])
    d.box(48, 35.8, 49, 6.8, P["chip"], ec=P["edge"], lw=1.0)
    mono(d, 50, 39.2, "SELECT ... FROM users\nWHERE username = ? AND password = ?", size=8.0)

    # ② 구조 확정
    d.arrow(72.5, 35.6, 72.5, 31.6, lw=1.4)
    d.text(74, 33.6, "② 파싱해서 구조를 먼저 확정한다", size=8.2, color=P["accent"], ha="left")
    d.box(48, 25, 21, 6.2, P["green"], ec=P["accent"], lw=1.2)
    mono(d, 58.5, 28.1, "username = [값1]", size=8.0, ha="center")
    d.text(72.5, 28.1, "AND", size=8.6, weight="bold")
    d.box(76, 25, 21, 6.2, P["green"], ec=P["accent"], lw=1.2)
    mono(d, 86.5, 28.1, "password = [값2]", size=8.0, ha="center")

    # ③ 값 전송
    d.arrow(19.3, 17, 47.7, 17)
    d.text(33, 23.0, "③ 값만 따로 보낸다", size=8.6, color=P["accent"])
    mono(d, 22.5, 19.6, "값1: admin", size=7.8)
    mono(d, 22.5, 14.4, "값2: ' OR '1'='1", size=7.8, color=P["orange"])

    # ④ 값 자리에 글자 그대로
    d.box(48, 13.6, 49, 6.8, P["chip"], ec=P["orange"], lw=1.2)
    mono(d, 50, 18.6, "[값1] ← admin", size=7.8)
    mono(d, 50, 15.4, "[값2] ← ' OR '1'='1   (글자 한 덩어리)", size=7.8, color=P["orange"])
    d.text(72.5, 22.2, "④ 값은 값 자리에만 들어간다. 따옴표도 OR도 그냥 글자다", size=8.0,
           color=P["dim"])
    d.arrow(72.5, 13.4, 72.5, 10.4, lw=1.4)
    d.box(48, 3.4, 49, 6.8, P["green"], ec=P["accent"], lw=1.8)
    d.text(72.5, 6.8, "비밀번호가 정확히 그 글자인 admin을 찾는다  →  0행, 로그인 실패", size=8.4)


diagram("23-prepared-statement", draw, w=12, h=5.0, xmax=100, ymax=48)
