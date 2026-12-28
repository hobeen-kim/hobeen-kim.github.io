"""18장 3절: staff를 직원과 관리자로 두 번 읽어, manager_id가 가리키는 같은 테이블의 행과 짝짓는 모습 (light/dark PNG)."""
from _common import badge, diagram, table

STAFF = [("1", "유진", None), ("2", "소라", "1"), ("3", "준호", "1"), ("4", "하은", "2"),
         ("5", "도윤", "3"), ("6", "서연", "1"), ("7", "지우", "6"), ("8", "민서", "3")]
NAME = {no: name for no, name, _ in STAFF}


def draw(d):
    top = 33.0
    bosses = {m for _, _, m in STAFF if m}
    sy = table(d, 1, top, "staff s (직원)", ("name", "manager_id"),
               [(name, m or "NULL") for _, name, m in STAFF], (8, 12), marks={(0, 1): "bg"})
    my = table(d, 46, top, "staff mgr (관리자)", ("id", "name"), [(no, name) for no, name, _ in STAFF], (6, 9),
               dim=[i for i, (no, _, _) in enumerate(STAFF) if no not in bosses])
    ry = table(d, 80, top, "결과", ("staff", "manager"),
               [(name, NAME[m] if m else "NULL") for _, name, m in STAFF], (9, 10), marks={(0, 1): "bg"})
    at = {no: my[i] for i, (no, _, _) in enumerate(STAFF)}
    for i, (_, _, m) in enumerate(STAFF):
        if m:
            d.arrow(22.4, sy[i], 45.7, at[m], lw=1.6)
        badge(d, 22.8, sy[i], i + 1)
        badge(d, 77.6, ry[i], i + 1)


diagram("18-self-join", draw, w=10, h=3.65, xmax=100, ymax=36.5)
