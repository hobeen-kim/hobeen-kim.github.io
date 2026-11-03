"""14장: 인덱스 룩업. 세컨더리 인덱스에서 PK를 찾고 클러스터드 인덱스에서 행을 읽는다 (light/dark PNG)."""
from _common import diagram


def node(d, x, y, w, h, s, hot=False, size=9.5):
    P = d.P
    d.box(x, y, w, h, P["chip"] if not hot else P["purple"],
          ec=P["accent"] if hot else None, lw=2.0 if hot else 1.0)
    d.text(x + w / 2, y + h / 2, s, size=size, color=P["text"] if hot else P["dim"])


def edge(d, x1, y1, x2, y2):
    d.ax.plot([x1, x2], [y1, y2], color=d.P["edge"], lw=1.0, zorder=1)


def draw(d):
    P = d.P
    # 왼쪽: 세컨더리 인덱스
    d.text(23, 48, "세컨더리 인덱스 (customer_id)", size=10.5, color=P["dim"])
    d.box(1, 36, 19, 5, P["gray"])
    d.text(10.5, 38.5, "WHERE customer_id = 100", size=9)
    d.arrow(20.4, 38.5, 23.6, 38.5)
    node(d, 24, 36, 12, 5, "루트", hot=True)
    node(d, 10, 25, 12, 5, "내부 노드")
    node(d, 34, 25, 12, 5, "내부 노드", hot=True)
    node(d, 2, 12, 12, 6, "리프")
    node(d, 15.5, 12, 12, 6, "리프")
    node(d, 30, 12, 15, 6, "customer_id = 100\n→ PK 52", hot=True, size=9)
    edge(d, 30, 36, 16, 30)
    edge(d, 16, 25, 8, 18)
    edge(d, 16, 25, 21.5, 18)
    d.arrow(30.5, 36, 39.5, 30.2)
    d.arrow(40, 25, 37.5, 18.2)
    d.text(45.5, 33.6, "내부 노드 탐색\nO(log N)", size=8.8, color=P["accent"])

    # PK로 재탐색 (꺾인 화살표)
    d.ax.plot([45.2, 50.5, 50.5], [15, 15, 38.5], color=P["orange"], lw=1.8, zorder=4)
    d.arrow(50.5, 38.5, 69.6, 38.5, color=P["orange"])
    d.text(60, 41, "PK로 재탐색 (InnoDB)", size=9.5, color=P["orange"])

    # 오른쪽: 클러스터드 인덱스
    d.text(77, 48, "클러스터드 인덱스 (PK)", size=10.5, color=P["dim"])
    node(d, 70, 36, 12, 5, "루트", hot=True)
    node(d, 58, 25, 12, 5, "내부 노드")
    node(d, 84, 25, 12, 5, "내부 노드", hot=True)
    node(d, 53, 12, 11, 6, "리프")
    node(d, 66, 12, 11, 6, "리프")
    node(d, 80, 12, 18, 6, "id = 52\n행 전체 (status, amount ...)", hot=True, size=8.6)
    edge(d, 76, 36, 64, 30)
    edge(d, 64, 25, 58.5, 18)
    edge(d, 64, 25, 71.5, 18)
    d.arrow(76.5, 36, 89.5, 30.2)
    d.arrow(90, 25, 89, 18.2)

    d.box(80, 1.5, 18, 6.5, P["green"])
    d.text(89, 4.75, "실제 데이터 행 반환", size=9.5)
    d.arrow(89, 11.8, 89, 8.3)


diagram("14-index-lookup", draw, w=12, h=6, xmax=100, ymax=50)
