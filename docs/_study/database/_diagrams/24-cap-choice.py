"""24장: CAP 선택 가이드. 분할은 일어나는 일이고, 분할 중 C와 A 중 하나를 고른다."""
from matplotlib.patches import Polygon

from _common import diagram


def diamond(d, cx, cy, hw, hh, label, fc):
    P = d.P
    d.ax.add_patch(Polygon([(cx - hw, cy), (cx, cy + hh), (cx + hw, cy), (cx, cy - hh)],
                           closed=True, facecolor=fc, edgecolor=P["edge"], lw=1.4, zorder=2))
    d.text(cx, cy, label, size=10)


def draw(d):
    P = d.P
    # 시작
    d.box(1, 19, 13, 9, P["gray"])
    d.text(7.5, 23.5, "분산 시스템\n설계", size=10.5)
    d.arrow(14.2, 23.5, 17.8, 23.5)

    # 노드가 여러 대인가?
    diamond(d, 25, 23.5, 7, 6.5, "노드가\n여러 대인가?", P["chip"])

    # 아니요 → 단일 노드
    d.arrow(25, 16.9, 25, 13.2)
    d.text(26, 15.1, "아니요", size=9.5, color=P["dim"], ha="left")
    d.box(8, 1.5, 34, 11.5, P["gray"])
    d.text(25, 9.6, "단일 노드 (예: 서버 한 대의 RDBMS)", size=10)
    d.text(25, 5.0, "갈라질 네트워크가 없어 CAP 선택 밖이다\n흔히 'CA'라 부르지만 분산 시스템이 아니다",
           size=9, color=P["dim"])

    # 예 → 분할은 일어난다
    d.arrow(32.2, 23.5, 36.8, 23.5)
    d.text(34.5, 25.4, "예", size=9.5, color=P["dim"])
    d.box(37, 18.5, 18, 10, P["brown"])
    d.text(46, 23.5, "네트워크 분할(P)은\n언젠가 반드시\n일어난다", size=10)
    d.arrow(55.2, 23.5, 58.8, 23.5)

    # 분할 중 무엇을 지키나?
    diamond(d, 66.5, 23.5, 7.5, 7, "분할 중\n무엇을\n지키나?", P["chip"])

    # CP
    d.arrow(66.5, 30.6, 72.6, 36.2, rad=-0.15)
    d.text(64.5, 34.6, "일관성 우선", size=9.5, color=P["dim"], ha="right")
    d.box(73, 27.5, 26, 17, P["blue"])
    d.text(86, 41.5, "CP 시스템", size=11, weight="bold")
    d.text(86, 38.1, "예: 은행, 결제, 재고", size=9.5)
    d.text(86, 33.6, "분할 때 쓰기 차단 또는 오류 반환", size=9, color=P["dim"])
    d.text(86, 30.2, "HBase, ZooKeeper, etcd", size=9.5)

    # AP
    d.arrow(66.5, 16.4, 72.6, 10.8, rad=0.15)
    d.text(64.5, 12.4, "가용성 우선", size=9.5, color=P["dim"], ha="right")
    d.box(73, 2.5, 26, 17, P["green"])
    d.text(86, 16.5, "AP 시스템", size=11, weight="bold")
    d.text(86, 13.1, "예: SNS 피드, 장바구니, DNS", size=9.5)
    d.text(86, 8.6, "분할 때 오래된 데이터 허용", size=9, color=P["dim"])
    d.text(86, 5.2, "Cassandra, DynamoDB, CouchDB", size=9.5)


diagram("24-cap-choice", draw, w=13, h=6.2, ymax=47.69)
