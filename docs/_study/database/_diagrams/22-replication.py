"""22장 3절: 프라이머리-레플리카 구조. 쓰기는 프라이머리, 읽기는 레플리카, 변경은 바이너리 로그로 복제."""
from _common import diagram


def group(d, x, y, w, h, title):
    P = d.P
    d.box(x, y, w, h, P["gray"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(x + 1.5, y + h - 2.4, title, size=10, weight="bold", ha="left")


def draw(d):
    P = d.P
    # 애플리케이션
    d.box(2, 20, 15, 10, P["blue"])
    d.text(9.5, 25, "애플리케이션", size=10)
    d.text(9.5, 15.2, "쓰기: INSERT, UPDATE, DELETE\n읽기: SELECT", size=7.8, color=P["dim"])

    # 프라이머리
    group(d, 34, 34, 40, 15, "프라이머리")
    d.box(37, 35.5, 15, 6.5, P["green"], ec=P["accent"], lw=1.2)
    d.text(44.5, 38.75, "데이터", size=9)
    d.box(57, 35.5, 15, 6.5, P["brown"], ec=P["orange"], lw=1.2)
    d.text(64.5, 38.75, "바이너리 로그", size=9)
    d.arrow(52.3, 38.75, 56.7, 38.75, color=P["dim"], lw=1.3)
    d.text(54.5, 43.6, "커밋 때 기록", size=7.6, color=P["dim"])

    # 레플리카 1, 2
    for idx, gy in ((1, 18), (2, 2)):
        group(d, 34, gy, 40, 14, f"레플리카 {idx}")
        d.box(37, gy + 1.5, 15, 6.5, P["green"], ec=P["accent"], lw=1.2)
        d.text(44.5, gy + 4.75, "데이터", size=9)
        d.box(57, gy + 1.5, 15, 6.5, P["brown"], ec=P["orange"], lw=1.2)
        d.text(64.5, gy + 4.75, "릴레이 로그", size=9)
        d.arrow(56.7, gy + 4.75, 52.3, gy + 4.75, color=P["violet"], lw=1.5)
        d.text(54.5, gy + 9.6, "적용 스레드", size=7.6, color=P["violet"])
        # 바이너리 로그 전송 (오른쪽으로 돌아 내려감)
        start_y = 37.3 if idx == 1 else 40.2
        d.arrow(72.3, start_y, 72.3, gy + 4.75, color=P["orange"], lw=1.6,
                rad=-0.5 if idx == 1 else -0.42)

    d.text(89.5, 30.5, "바이너리 로그 전송\n(레플리카의\n수신 스레드가 받아 옴)", size=8.2, color=P["orange"])

    # 애플리케이션 → 각 서버
    d.arrow(17.2, 28.0, 33.8, 41.0)
    d.text(23.0, 36.5, "쓰기", size=9, color=P["accent"])
    d.arrow(17.2, 25.0, 33.8, 25.0, color=P["violet"])
    d.text(25.5, 26.6, "읽기", size=9, color=P["violet"])
    d.arrow(17.2, 22.0, 33.8, 9.0, color=P["violet"])
    d.text(22.0, 15.2, "읽기", size=9, color=P["violet"])


diagram("22-replication", draw, w=12, h=5.4, xmax=100, ymax=50)
