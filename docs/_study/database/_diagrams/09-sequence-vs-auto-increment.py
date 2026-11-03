"""9장 6절 시퀀스는 테이블 밖의 독립 번호 발급기, AUTO_INCREMENT는 테이블 하나에 붙은 카운터다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    # 왼쪽: 시퀀스 (PostgreSQL)
    d.text(25, 46.5, "시퀀스 (PostgreSQL)", size=11.5, weight="bold", color=P["accent"])
    d.box(15, 31, 20, 10, P["purple"], lw=2.0)
    d.text(25, 37.6, "seq_doc_no", size=10.5, weight="bold")
    d.text(25, 33.8, "nextval() → 1, 2, 3", size=8.8, color=P["dim"])

    d.box(2, 6, 20, 17, P["blue"])
    d.text(12, 19.8, "invoice_demo", size=10, weight="bold")
    d.text(12, 14.6, "1 청구서1", size=9.5)
    d.text(12, 10.4, "3 청구서2", size=9.5)
    d.box(28, 6, 20, 17, P["blue"])
    d.text(38, 19.8, "receipt_demo", size=10, weight="bold")
    d.text(38, 14.6, "2 영수증1", size=9.5)
    d.arrow(21, 30.7, 13, 23.3, color=P["accent"], lw=1.6)
    d.arrow(29, 30.7, 37, 23.3, color=P["accent"], lw=1.6)
    d.text(25, 2.0, "두 테이블이 한 발급기를 나눠 씀", size=9, color=P["dim"])

    d.ax.plot([53, 53], [1, 48], color=P["edge"], lw=1.0, ls=(0, (4, 4)))

    # 오른쪽: AUTO_INCREMENT (MySQL)
    d.text(77, 46.5, "AUTO_INCREMENT (MySQL)", size=11.5, weight="bold", color=P["accent"])
    d.box(60, 6, 34, 35, P["blue"])
    d.text(77, 37.8, "ai_demo", size=10.5, weight="bold")
    d.box(80, 30.5, 12, 5, P["purple"])
    d.text(86, 33, "다음 값 4", size=9, weight="bold")
    rows = [("1", "a", "INSERT", True), ("2", "b", "ROLLBACK", False), ("3", "c", "INSERT", True)]
    for i, (no, name, how, kept) in enumerate(rows):
        y = 25 - i * 7
        d.box(63, y - 2.6, 28, 5.2, P["chip"] if kept else P["bg"], ec=P["edge"])
        d.text(67.5, y, no, size=10, weight="bold", color=P["text"] if kept else P["dim"])
        d.text(73.5, y, name, size=10, color=P["text"] if kept else P["dim"])
        d.text(84.5, y, how, size=9, color=P["accent"] if kept else P["orange"])
        if not kept:
            d.ax.plot([63, 91], [y, y], color=P["orange"], lw=1.4, zorder=6)
    d.text(77, 2.0, "롤백한 2번은 빈 번호로 남음", size=9, color=P["dim"])


diagram("09-sequence-vs-auto-increment", draw, w=12, h=5.4, xmax=100, ymax=49)
