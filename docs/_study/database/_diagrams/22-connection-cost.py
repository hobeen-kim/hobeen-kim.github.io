"""22장 1절: 요청마다 커넥션을 새로 열 때와 풀에서 빌려 쓸 때의 시간 비교."""
from _common import diagram


def draw(d):
    P = d.P
    # 레인 제목
    d.text(2, 33, "풀 없이:\n요청마다 새로 연결", size=10, ha="left", weight="bold")
    d.text(2, 13, "커넥션 풀:\n빌리고 반납", size=10, ha="left", weight="bold")

    x0 = 22
    # 위 레인: 연결 준비 단계 + 쿼리 + 닫기, 요청 2개
    seg = [("TCP 연결", 7.5, P["brown"], P["orange"]),
           ("TLS", 5.5, P["brown"], P["orange"]),
           ("인증", 7.5, P["brown"], P["orange"]),
           ("세션 준비", 7.5, P["brown"], P["orange"]),
           ("쿼리", 3.2, P["green"], P["accent"]),
           ("닫기", 4.5, P["gray"], P["edge"])]
    x = x0
    for req in range(2):
        start = x
        for label, w, fc, ec in seg:
            d.box(x, 29, w - 0.3, 8, fc, ec=ec, lw=1.2)
            d.text(x + (w - 0.3) / 2, 33, label, size=8.2)
            x += w
        d.text(start + 18, 39.5, f"요청 {req + 1}", size=8.5, color=P["dim"])
        x += 1.0
    # 연결 준비 구간 묶음 표시
    d.ax.plot([x0, x0 + 27.7], [27.2, 27.2], color=P["orange"], lw=1.4)
    d.ax.plot([x0, x0], [27.2, 28.2], color=P["orange"], lw=1.4)
    d.ax.plot([x0 + 27.7, x0 + 27.7], [27.2, 28.2], color=P["orange"], lw=1.4)
    d.text(x0 + 13.85, 24.8, "커넥션 준비: 쿼리보다 훨씬 길다", size=8.5, color=P["orange"])

    # 아래 레인: 빌리기(짧음) + 쿼리 + 반납(짧음)을 여러 번
    x = x0
    n = 0
    while x + 7.2 <= 97:
        d.box(x, 9, 1.2, 8, P["purple"], ec=P["violet"], lw=1.0)
        d.box(x + 1.4, 9, 3.2, 8, P["green"], ec=P["accent"], lw=1.2)
        d.text(x + 3.0, 13, "쿼리", size=7.6)
        d.box(x + 4.8, 9, 1.2, 8, P["purple"], ec=P["violet"], lw=1.0)
        n += 1
        x += 6.8
    d.text(x0 + 0.6, 6.4, "빌리기", size=7.8, color=P["violet"], ha="left")
    d.text(x0 + 6.4, 4.0, "반납", size=7.8, color=P["violet"], ha="left")
    d.arrow(x0 + 2.5, 7.0, x0 + 0.8, 8.8, color=P["violet"], lw=1.0)
    d.arrow(x0 + 7.4, 4.8, x0 + 5.6, 8.8, color=P["violet"], lw=1.0)
    d.text(x0 + 38, 20.0, "같은 시간에 훨씬 많은 요청을 처리한다", size=8.5, color=P["accent"])

    # 시간 축
    d.arrow(x0, 1.2, 98, 1.2, color=P["dim"], lw=1.2)
    d.text(98, 3.0, "시간", size=8.5, color=P["dim"], ha="right")


diagram("22-connection-cost", draw, w=12, h=4.6, xmax=100, ymax=42)
