"""12장: CPU, 메모리(책상), 디스크(서고)와 디스크 I/O."""
from _common import diagram


def draw(d):
    P = d.P
    # CPU
    d.box(2, 19, 15, 14, P["purple"])
    d.text(9.5, 28, "CPU", size=13, weight="bold")
    d.text(9.5, 23.5, "계산한다", size=9.5, color=P["dim"])

    # 메모리
    d.box(29, 5, 36, 40, P["blue"])
    d.text(47, 41, "메모리 (RAM)", size=13, weight="bold")
    d.text(47, 37, "책상: 가깝고 빠르지만 작다", size=9.5, color=P["dim"])
    d.box(32, 15, 30, 17, P["chip"])
    d.text(47, 28.5, "버퍼 풀", size=10.5, weight="bold")
    for i, label in enumerate(["3", "7", "12", "20"]):
        x = 34 + i * 6.8
        d.box(x, 17.5, 5.6, 7, P["blue"], ec=P["edge"], lw=1.0)
        d.text(x + 2.8, 21, label, size=9)
    d.text(47, 10.5, "~100 ns", size=10.5, weight="bold")
    d.text(47, 7.3, "전원이 꺼지면 내용이 사라진다", size=8.8, color=P["dim"])

    # 디스크
    d.box(79, 5, 39, 40, P["brown"])
    d.text(98.5, 41, "디스크 (SSD, HDD)", size=13, weight="bold")
    d.text(98.5, 37, "서고: 멀고 느리지만 크다", size=9.5, color=P["dim"])
    d.box(82, 15, 33, 17, P["chip"])
    d.text(98.5, 28.5, "데이터 파일", size=10.5, weight="bold")
    n = 0
    for r in range(2):
        for c in range(6):
            n += 1
            x = 83.6 + c * 5.15
            y = 21.2 - r * 4.6
            hl = n in (3, 7, 12)
            d.box(x, y, 4.2, 3.6, P["brown"], ec=P["accent"] if hl else P["edge"],
                  lw=1.6 if hl else 0.9)
            d.text(x + 2.1, y + 1.8, str(n), size=7.5)
    d.text(98.5, 10.5, "SSD ~100 μs · HDD ~10 ms", size=10.5, weight="bold")
    d.text(98.5, 7.3, "전원이 꺼져도 남는다", size=8.8, color=P["dim"])

    # 화살표
    d.arrow(17.3, 28, 28.7, 28, color=P["accent"], style="<|-|>")
    d.text(23, 31, "바로 읽고 쓴다", size=8.8, color=P["dim"])
    d.arrow(78.7, 27, 65.3, 27, color=P["orange"])
    d.text(72, 30, "읽기", size=9, color=P["orange"], weight="bold")
    d.arrow(65.3, 21, 78.7, 21, color=P["violet"])
    d.text(72, 18, "쓰기", size=9, color=P["violet"], weight="bold")
    d.text(72, 13.5, "디스크 I/O", size=9.5, weight="bold")
    d.text(72, 10.8, "페이지 단위", size=8.5, color=P["dim"])


diagram("12-memory-disk", draw, w=12, h=4.8, xmax=120, ymax=48)
