"""18장: ACID 네 성질. 약속, 깨지면 생기는 사고, 지키는 장치."""
from _common import diagram

CARDS = [
    ("원자성", "Atomicity", "blue", "전부 되거나\n전혀 안 되거나",
     "출금만 되고\n입금은 안 된다", "언두 로그\n(롤백)"),
    ("일관성", "Consistency", "green", "정해 둔 규칙을\n지킨 상태 유지",
     "잔액이 음수,\n없는 회원의 주문", "제약 조건\n+ 애플리케이션"),
    ("격리성", "Isolation", "brown", "동시에 돌아도\n서로 끼어들지 않음",
     "마지막 재고 1개를\n두 사람이 산다", "락, MVCC,\n격리 수준"),
    ("지속성", "Durability", "purple", "커밋한 결과는\n장애 뒤에도 남음",
     "결제 완료 뒤 재시작,\n결제 기록이 없다", "WAL\n(리두 로그)"),
]


def draw(d):
    P = d.P
    cw, gap, x0 = 22.6, 2.0, 2.8
    for i, (ko, en, color, promise, broken, guard) in enumerate(CARDS):
        x = x0 + i * (cw + gap)
        d.box(x, 1.2, cw, 45.8, P["chip"], lw=1.4)
        d.box(x, 38.5, cw, 8.5, P[color], lw=1.4)
        d.text(x + cw / 2, 44.0, ko, size=13, weight="bold")
        d.text(x + cw / 2, 40.6, en, size=10, color=P["dim"])
        d.text(x + cw / 2, 32.2, promise, size=10.5)
        d.ax.plot([x + 2, x + cw - 2], [26.6, 26.6], color=P["edge"], lw=0.8, zorder=3)
        d.text(x + 2.0, 23.6, "깨지면", size=9.5, color=P["orange"], weight="bold", ha="left")
        d.text(x + cw / 2, 18.4, broken, size=10, color=P["orange"])
        d.ax.plot([x + 2, x + cw - 2], [13.4, 13.4], color=P["edge"], lw=0.8, zorder=3)
        d.text(x + 2.0, 10.4, "지키는 장치", size=9.5, color=P["accent"], weight="bold", ha="left")
        d.text(x + cw / 2, 5.4, guard, size=10.5, color=P["accent"], weight="bold")


diagram("18-acid", draw, w=12, h=4.5, xmax=100, ymax=48.5)
