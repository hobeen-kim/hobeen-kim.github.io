"""22장 1절: 요청 스레드가 커넥션 풀에서 커넥션을 빌리고 반납하는 구조, 바닥나면 대기."""
from _common import diagram


def group(d, x, y, w, h, title):
    P = d.P
    d.box(x, y, w, h, P["gray"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(x + 1.5, y + h - 2.6, title, size=10.5, weight="bold", ha="left")


def draw(d):
    P = d.P
    group(d, 1, 1, 31, 47, "애플리케이션 서버")
    group(d, 37, 1, 24, 47, "커넥션 풀 (최대 3개)")
    group(d, 72, 1, 27, 47, "DB 서버")

    rows = (36, 26, 16)          # 각 줄의 아래쪽 y
    # 요청 스레드 T1~T3
    for i, y in enumerate(rows):
        d.box(4, y, 11, 6, P["blue"])
        d.text(9.5, y + 3, f"요청 스레드\nT{i + 1}", size=8.6)
    # 대기 줄 T4, T5
    d.box(3, 3.2, 27, 9.6, P["chip"], ec=P["orange"], lw=1.2)
    d.ax.patches[-1].set_linestyle((0, (4, 3)))
    d.box(4.5, 4.6, 7.5, 5.2, P["blue"])
    d.text(8.25, 7.2, "T4", size=8.6)
    d.box(13.0, 4.6, 7.5, 5.2, P["blue"])
    d.text(16.75, 7.2, "T5", size=8.6)
    d.text(25.4, 9.6, "대기 줄", size=8.6, color=P["orange"])
    d.text(25.4, 6.4, "반납되면\n받는다", size=7.6, color=P["orange"])

    # 풀 안의 커넥션
    states = ("사용 중: T1", "사용 중: T2", "반납되면 T4에게")
    for i, y in enumerate(rows):
        d.box(39, y, 19.5, 6, P["green"], ec=P["accent"], lw=1.3)
        d.text(48.75, y + 3, f"커넥션 {i + 1}\n({states[i]})", size=8.4)
    # DB 세션
    for i, y in enumerate(rows):
        d.box(77, y, 19, 6, P["purple"], ec=P["violet"], lw=1.2)
        d.text(86.5, y + 3, f"세션 {i + 1}\n(스레드/프로세스)", size=8.4)
        # 미리 맺어 둔 연결(굵은 선)
        d.ax.plot([58.5, 77], [y + 3, y + 3], color=P["accent"], lw=3.0, zorder=3,
                  solid_capstyle="butt")
    d.text(66.5, 44.2, "① 시작할 때\n미리 연결", size=8.4, color=P["accent"])

    # ② 빌리기 (T1 → 커넥션 1)
    d.arrow(15.2, rows[0] + 3, 38.8, rows[0] + 3)
    d.text(27.0, rows[0] + 4.6, "② 빌리기", size=8.6, color=P["accent"])
    # ③ SQL 실행 (T2가 커넥션 2를 통해)
    d.arrow(15.2, rows[1] + 3, 38.8, rows[1] + 3)
    d.text(27.0, rows[1] + 4.6, "③ SQL 실행", size=8.6, color=P["accent"])
    # ④ 반납 (커넥션 3 → T3 쪽에서 풀로, 점선)
    d.arrow(15.2, rows[2] + 3, 38.8, rows[2] + 3, color=P["violet"], ls="--")
    d.text(27.0, rows[2] + 4.6, "④ 반납(닫지 않음)", size=8.4, color=P["violet"])

    # 대기 줄이 풀을 기다림
    d.arrow(30.2, 8, 38.8, 15.5, color=P["orange"], lw=1.4, ls="--")
    d.text(49.0, 8.8, "모두 사용 중이면\n빈 커넥션이 날 때까지 기다리고,\nconnection-timeout을\n넘기면 예외", size=7.8, color=P["orange"])


diagram("22-connection-pool", draw, w=12, h=5.4, xmax=100, ymax=50)
