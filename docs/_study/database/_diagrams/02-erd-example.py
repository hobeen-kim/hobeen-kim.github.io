"""2장 7절: ERD 예시 (Crow's Foot). 옛 글 mermaid erDiagram을 그대로 옮겼다.
DEPARTMENT ||--o{ EMPLOYEE : 소속 / EMPLOYEE }o--o{ COURSE : 수강 / EMPLOYEE ||--o{ ENROLLMENT : 등록 /
COURSE ||--o{ ENROLLMENT : 등록."""
from matplotlib.patches import Circle, Rectangle

from _common import diagram


def cell(d, x, y, w, h, fc, ec=None, lw=1.0, z=1.0):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec or d.P["edge"], lw=lw, zorder=z))


def entity(d, x, ytop, name, attrs, w=22, hh=4.6, rh=3.8):
    P = d.P
    cell(d, x, ytop - hh, w, hh, P["purple"], lw=1.3)
    d.text(x + w / 2, ytop - hh / 2, name, size=10, weight="bold")
    for i, (typ, col, key) in enumerate(attrs):
        y = ytop - hh - rh * (i + 1)
        cell(d, x, y, w, rh, P["chip"])
        d.text(x + 1.2, y + rh / 2, typ, size=8.4, ha="left", color=P["dim"])
        d.text(x + 6.6, y + rh / 2, col, size=8.8, ha="left")
        if key:
            d.text(x + w - 1.2, y + rh / 2, key, size=8.4, ha="right", color=P["accent"], weight="bold")
    return ytop - hh - rh * len(attrs)


def mark(d, x, y, ux, uy, kind):
    """(x, y)는 엔터티 경계 위 점, (ux, uy)는 엔터티에서 바깥으로 향하는 선 방향."""
    P, ax = d.P, d.ax
    color = P["text"]
    px, py = -uy, ux
    s = 1.4

    def bar(t):
        cx, cy = x + ux * t, y + uy * t
        ax.plot([cx - px * s, cx + px * s], [cy - py * s, cy + py * s], color=color, lw=1.6, zorder=4)

    def circ(t):
        ax.add_patch(Circle((x + ux * t, y + uy * t), 0.85, facecolor=P["bg"], edgecolor=color,
                            lw=1.4, zorder=5))

    def crow(t):
        apex = (x + ux * t, y + uy * t)
        for k in (-1, 0, 1):
            ax.plot([apex[0], x + px * s * k * 1.1], [apex[1], y + py * s * k * 1.1], color=color,
                    lw=1.6, zorder=4)

    if kind == "||":
        bar(1.1)
        bar(2.2)
    elif kind == "o|":
        bar(1.1)
        circ(3.0)
    elif kind == "|{":
        crow(2.4)
        bar(3.2)
    elif kind == "o{":
        crow(2.4)
        circ(3.8)


def line(d, pts, ls="-"):
    xs, ys = zip(*pts)
    d.ax.plot(xs, ys, color=d.P["text"], lw=1.4, ls=ls, zorder=3)


def draw(d):
    P = d.P
    entity(d, 2, 50, "DEPARTMENT", [("int", "dept_id", "PK"), ("string", "dept_name", "")])
    entity(d, 39, 50, "EMPLOYEE", [("int", "emp_id", "PK"), ("string", "name", ""),
                                   ("int", "dept_id", "FK")])
    entity(d, 76, 50, "COURSE", [("int", "course_id", "PK"), ("string", "title", ""),
                                 ("int", "credits", "")])
    entity(d, 57.5, 22, "ENROLLMENT", [("int", "emp_id", "FK"), ("int", "course_id", "FK"),
                                       ("string", "grade", "")])

    # DEPARTMENT ||--o{ EMPLOYEE : 소속
    line(d, [(24, 41.5), (39, 41.5)])
    mark(d, 24, 41.5, 1, 0, "||")
    mark(d, 39, 41.5, -1, 0, "o{")
    d.text(31.5, 43.6, "소속", size=9.2)
    # EMPLOYEE }o--o{ COURSE : 수강 (개념상의 N:M)
    line(d, [(61, 41.5), (76, 41.5)], ls="--")
    mark(d, 61, 41.5, 1, 0, "o{")
    mark(d, 76, 41.5, -1, 0, "o{")
    d.text(68.5, 43.6, "수강 (N:M)", size=9.2)
    # EMPLOYEE ||--o{ ENROLLMENT : 등록
    line(d, [(50, 34.0), (50, 14.0), (57.5, 14.0)])
    mark(d, 50, 34.0, 0, -1, "||")
    mark(d, 57.5, 14.0, -1, 0, "o{")
    d.text(47.4, 24, "등록", size=9.2)
    # COURSE ||--o{ ENROLLMENT : 등록
    line(d, [(87, 34.0), (87, 14.0), (79.5, 14.0)])
    mark(d, 87, 34.0, 0, -1, "||")
    mark(d, 79.5, 14.0, 1, 0, "o{")
    d.text(89.6, 24, "등록", size=9.2)


diagram("02-erd-example", draw, w=13, h=7.28, xmax=100, ymax=56)
