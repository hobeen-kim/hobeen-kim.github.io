"""CH8 1절 커넥션 하나를 만들 때 오가는 단계: TCP, TLS, 인증, 세션 준비, 그다음 SQL (light/dark PNG)."""
from _common import diagram

XA, XD = 40, 82
TOP = 64

PHASES = [
    # (위 y, 아래 y, 이름, 보조)
    (60, 50.5, "① TCP 연결", "왕복 1번"),
    (47.5, 38, "② TLS 핸드셰이크", "암호화할 때, 왕복 1~2번"),
    (35, 21.5, "③ 인증", "방식에 따라 왕복 1~3번"),
    (19.5, 12.5, "④ 세션 준비", "서버 안 작업 + 응답"),
    (9.5, 3, "⑤ 이제야 SQL", "하려던 일"),
]


def msg(d, x1, x2, y, label, reply=False, color=None):
    P = d.P
    if reply:
        d.arrow(x1, y, x2, y, color=color or P["dim"], lw=1.4, ls="--")
    else:
        d.arrow(x1, y, x2, y, color=color or P["accent"])
    d.text((x1 + x2) / 2, y + 1.3, label, size=8.6, color=color)


def draw(d):
    P = d.P
    ax = d.ax
    for x, title, sub, fc in ((XA, "애플리케이션", "JDBC 드라이버", "blue"),
                              (XD, "DB 서버", "MySQL, PostgreSQL", "green")):
        d.box(x - 10, TOP, 20, 6.5, P[fc])
        d.text(x, TOP + 4.3, title, size=10.3, weight="bold")
        d.text(x, TOP + 1.8, sub, size=8.2, color=P["dim"])
        ax.plot([x, x], [TOP - 0.5, 1.5], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)

    for i, (y1, y2, name, sub) in enumerate(PHASES):
        last = i == len(PHASES) - 1
        col = P["accent"] if last else P["orange"]
        ax.plot([25.5, 25.5], [y1, y2], color=col, lw=2.2, zorder=3)
        d.text(1.5, (y1 + y2) / 2 + 1.4, name, size=9.6, weight="bold", ha="left", color=col)
        d.text(1.5, (y1 + y2) / 2 - 1.6, sub, size=8.2, ha="left", color=P["dim"])

    msg(d, XA, XD, 58.5, "SYN")
    msg(d, XD, XA, 55, "SYN-ACK", reply=True)
    msg(d, XA, XD, 51.5, "ACK")
    msg(d, XA, XD, 46, "ClientHello")
    msg(d, XD, XA, 42.5, "ServerHello, 인증서, Finished", reply=True)
    msg(d, XA, XD, 39, "Finished")
    msg(d, XA, XD, 33.5, "시작 요청 (사용자, DB 이름)")
    msg(d, XD, XA, 30, "인증 요청 (난수 챌린지)", reply=True)
    msg(d, XA, XD, 26.5, "증명 (비밀번호로 계산한 값)")
    msg(d, XD, XA, 23, "인증 성공", reply=True)
    d.box(XD - 12, 16.4, 24, 3.4, P["chip"], ec=P["edge"], lw=1.0)
    d.text(XD, 18.1, "프로세스·스레드, 메모리 준비", size=8.3)
    msg(d, XD, XA, 13.5, "세션 설정값, 준비 완료", reply=True)
    msg(d, XA, XD, 8, "SELECT ...", color=P["accent"])
    msg(d, XD, XA, 4.5, "결과", reply=True)

    d.text(1.5, 68.5, "①~④ 커넥션을 만들 때마다 반복", size=9.2, ha="left", color=P["orange"])
    d.text(1.5, 65.5, "⑤ 실제로 하려던 일", size=9.2, ha="left", color=P["accent"])


diagram("08-connection-setup", draw, w=11, h=7.7, xmax=100, ymax=72)
