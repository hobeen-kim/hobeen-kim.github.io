"""1장 6절: 데이터 모양으로 본 데이터베이스 종류 다섯 가지 (관계형, 키-값, 문서, 컬럼 패밀리, 그래프)."""
from matplotlib.patches import Circle, Rectangle

from _common import diagram

PW, GAP, X0 = 18.4, 1.5, 1.0


def cell(d, x, y, w, h, fc):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=d.P["edge"], lw=0.9, zorder=1))


def mini_table(d, x, ytop, widths, header, rows, rh=3.0, size=7.6):
    P = d.P
    cx = [x]
    for w in widths:
        cx.append(cx[-1] + w)
    for j, h in enumerate(header):
        cell(d, cx[j], ytop - rh, widths[j], rh, P["blue"])
        d.text(cx[j] + widths[j] / 2, ytop - rh / 2, h, size=size, weight="bold")
    for i, row in enumerate(rows):
        y = ytop - rh * (i + 2)
        for j, v in enumerate(row):
            cell(d, cx[j], y, widths[j], rh, P["chip"])
            d.text(cx[j] + widths[j] / 2, y + rh / 2, v, size=size)
    return cx


def draw(d):
    P = d.P
    titles = ["관계형", "키-값", "문서", "컬럼 패밀리", "그래프"]
    prods = ["MySQL, PostgreSQL,\nOracle", "Redis, DynamoDB", "MongoDB,\nCouchbase",
             "Cassandra, HBase", "Neo4j,\nAmazon Neptune"]
    xs = [X0 + i * (PW + GAP) for i in range(5)]
    for x, t, pr in zip(xs, titles, prods):
        d.box(x, 1.5, PW, 46.5, P["gray"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)
        d.text(x + PW / 2, 45, t, size=11.5, weight="bold")
        d.text(x + PW / 2, 5.0, pr, size=8.4, color=P["dim"])

    # 1. 관계형: 테이블 두 개 + 외래 키
    x = xs[0] + 1.2
    mini_table(d, x, 40, [3.6, 6.4, 6.0], ["id", "name", "city"],
               [["1", "김하늘", "서울"], ["2", "박바다", "부산"]])
    cx = mini_table(d, x, 25, [4.4, 6.0, 5.6], ["id", "cust_id", "item"],
                    [["101", "1", "키보드"], ["102", "2", "모니터"]])
    d.arrow(cx[1] + 3.0, 25, x + 1.8, 31, color=P["orange"], lw=1.4, rad=-0.35)
    d.text(xs[0] + PW / 2, 9.6, "테이블 + 조인", size=8.4)

    # 2. 키-값
    x = xs[1]
    for i, (k, v) in enumerate([("session:42", "user=7"), ("cart:7", "[3, 9]"),
                                ("views:p1", "1024")]):
        y = 34 - i * 8
        d.box(x + 1.0, y, 7.6, 4.6, P["purple"], lw=1.0)
        d.text(x + 4.8, y + 2.3, k, size=7.6)
        d.arrow(x + 8.7, y + 2.3, x + 10.2, y + 2.3, lw=1.2)
        d.box(x + 10.3, y, 7.1, 4.6, P["chip"], lw=1.0)
        d.text(x + 13.85, y + 2.3, v, size=7.6)
    d.text(x + PW / 2, 9.6, "키로 값을 바로 찾는다", size=8.4)

    # 3. 문서
    x = xs[2]
    d.box(x + 1.2, 24.5, 16, 16.5, P["green"], lw=1.0)
    doc1 = '{\n  "_id": 7,\n  "name": "김하늘",\n  "tags": ["vip"],\n  "addr": {\n    "city": "서울" }\n}'
    d.text(x + 2.4, 32.75, doc1, size=8.0, ha="left")
    d.box(x + 1.2, 13.5, 16, 9.0, P["green"], lw=1.0)
    d.text(x + 2.4, 18.0, '{\n  "_id": 8,\n  "name": "박바다",\n  "phone": "010-…" }', size=8.0, ha="left")
    d.text(x + PW / 2, 9.6, "문서마다 필드가 달라도 된다", size=8.0)

    # 4. 컬럼 패밀리: 행 키마다 다른 컬럼
    x = xs[3]
    groups = [("user#7", ["name = 김하늘", "email = h@…", "login = 09:12"]),
              ("user#8", ["name = 박바다", "phone = 010-…"])]
    y = 41.5
    for key, cols in groups:
        d.box(x + 1.2, y - 4.0, 16, 3.8, P["brown"], ec=P["orange"], lw=1.3)
        d.text(x + 9.2, y - 2.1, "행 키: " + key, size=7.8, weight="bold")
        y -= 4.4
        for c in cols:
            d.box(x + 3.0, y - 3.1, 14.2, 2.9, P["chip"], lw=0.9)
            d.text(x + 10.1, y - 1.65, c, size=7.4)
            y -= 3.4
        y -= 1.6
    d.text(x + PW / 2, 9.6, "행마다 컬럼이 달라도 된다", size=8.0)

    # 5. 그래프: 노드와 관계
    x = xs[4]
    nodes = {"민준": (x + 4.6, 35), "서연": (x + 13.8, 35), "지우": (x + 4.6, 20),
             "카페 A": (x + 13.8, 20)}
    edges = [("민준", "서연", "친구"), ("민준", "지우", "친구"),
             ("서연", "카페 A", "방문"), ("지우", "카페 A", "방문")]
    for a, b, lab in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        d.ax.plot([x1, x2], [y1, y2], color=P["accent"], lw=1.5, zorder=1)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        d.text(mx + (0.0 if y1 == y2 else 1.9), my + (1.3 if y1 == y2 else 0.0), lab,
               size=7.2, color=P["dim"])
    for name, (cx_, cy_) in nodes.items():
        d.ax.add_patch(Circle((cx_, cy_), 3.4, facecolor=P["blue"], edgecolor=P["edge"],
                              lw=1.2, zorder=2))
        d.text(cx_, cy_, name, size=7.8)
    d.text(x + PW / 2, 9.6, "관계를 따라 이동한다", size=8.4)


diagram("01-db-types", draw, w=14, h=7, xmax=100, ymax=50)
