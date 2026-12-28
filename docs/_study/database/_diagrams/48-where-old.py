"""48장 4절: 토마토 모종의 값을 고친 뒤 옛 버전이 있는 자리. InnoDB는 언두 로그, PostgreSQL은 같은 테이블 (light/dark PNG).
PostgreSQL의 ctid는 실습 파일을 갓 넣은 데이터베이스에서 읽은 실제 값이다."""
from _common import diagram, table


def draw(d):
    P = d.P
    top = 34.0
    d.text(1, 40.2, "MySQL(InnoDB)", size=11.5, ha="left", weight="bold")
    d.text(54, 40.2, "PostgreSQL", size=11.5, ha="left", weight="bold")
    ys = table(d, 1, top, "product 테이블", ("id", "name", "price"),
               [("1", "토마토 모종", "1300"), ("2", "고추 모종", "1500"), ("…", "…", "…"), ("8", "물뿌리개", "8500")],
               (6, 18, 11), marks={(0, 0): "green", (0, 1): "green", (0, 2): "green"})
    d.box(1, 3.2, 35, 6.4, P["brown"])
    d.text(1, 11.4, "언두 로그", size=10.5, ha="left")
    d.text(18.5, 6.4, "1번 상품, 고치기 전 값 1200", size=10)
    d.path([(36.4, ys[0]), (42, ys[0]), (42, 6.4), (36.6, 6.4)], lw=2.0)

    yp = table(d, 54, top, "product 테이블", ("ctid", "id", "name", "price"),
               [("(0,1)", "1", "토마토 모종", "1200"), ("(0,2)", "2", "고추 모종", "1500"), ("…", "…", "…", "…"),
                ("(0,8)", "8", "물뿌리개", "8500"), ("(0,9)", "1", "토마토 모종", "1300")],
               (8, 5, 16, 9), marks={(0, c): "brown" for c in range(4)} | {(4, c): "green" for c in range(4)})
    d.path([(92.4, yp[0]), (97.5, yp[0]), (97.5, yp[4]), (92.6, yp[4])], lw=2.0)


diagram("48-where-old", draw, w=10, h=4.2, xmax=100, ymax=42)
