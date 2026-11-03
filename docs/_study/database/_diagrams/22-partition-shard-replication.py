"""22장 4절: 파티셔닝은 서버 한 대 안에서 나누고, 샤딩은 여러 서버에 나누고, 복제는 여러 서버에 같은 데이터를 둔다."""
from _common import diagram


def group(d, x, y, w, h, title):
    P = d.P
    d.box(x, y, w, h, P["gray"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(x + 1.5, y + h - 2.6, title, size=10.5, weight="bold", ha="left")


def server(d, x, y, w, h, name, chips, chip_fc):
    P = d.P
    d.box(x, y, w, h, P["blue"])
    d.text(x + w / 2, y + h - 2.4, name, size=8.8, weight="bold")
    n = len(chips)
    ch = 3.6
    gap = 1.0
    total = n * ch + (n - 1) * gap
    cy = y + (h - 4.6 - total) / 2 + total - ch
    for label in chips:
        d.box(x + 1.0, cy, w - 2.0, ch, chip_fc, ec=P["orange"], lw=1.1)
        d.text(x + w / 2, cy + ch / 2, label, size=7.8)
        cy -= ch + gap


def draw(d):
    P = d.P
    # 파티셔닝
    group(d, 1, 1, 30, 40, "파티셔닝")
    d.text(16, 34.4, "서버 1대 안에서 나눈다", size=8.2, color=P["dim"])
    server(d, 4, 4, 24, 27, "DB 서버", ["파티션 1: 회원 1~100", "파티션 2: 회원 101~200",
                                        "파티션 3: 회원 201~300"], P["chip"])
    d.text(16, 24.6, "회원 테이블\n(애플리케이션에는 테이블 하나)", size=7.8, color=P["dim"])

    # 샤딩
    group(d, 34, 1, 32, 40, "샤딩")
    d.text(50, 34.4, "여러 서버에 나눠 담는다", size=8.2, color=P["dim"])
    d.box(41, 25, 18, 5.5, P["purple"], ec=P["violet"], lw=1.3)
    d.text(50, 27.75, "샤드 라우팅", size=8.6)
    xs = (35.5, 46, 56.5)
    labels = ("회원 1~100", "회원 101~200", "회원 201~300")
    for i, (x, lab) in enumerate(zip(xs, labels)):
        server(d, x, 4, 9, 16, f"샤드 {i + 1}", [lab], P["chip"])
        d.arrow(50, 24.8, x + 4.5, 20.3, color=P["violet"], lw=1.3)

    # 복제
    group(d, 69, 1, 30, 40, "복제")
    d.text(84, 34.4, "여러 서버에 같은 데이터를 둔다", size=8.2, color=P["dim"])
    server(d, 76, 23, 16, 9, "프라이머리", ["회원 1~300 전체"], P["green"])
    for x, name in ((70.5, "레플리카 1"), (85.0, "레플리카 2")):
        server(d, x, 4, 13.5, 11, name, ["회원 1~300 전체"], P["green"])
        d.arrow(84, 22.8, x + 6.75, 15.3, color=P["accent"], lw=1.4)
    d.text(84, 18.8, "복사", size=8.2, color=P["accent"])


diagram("22-partition-shard-replication", draw, w=12, h=4.8, xmax=100, ymax=42)
