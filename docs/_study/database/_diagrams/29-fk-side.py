"""29장 1절: advisor의 두 외래 키가 직원(1:1)과 작물(1:N)의 행을 가리키는 모습 (light/dark PNG)."""
from _common import diagram, table

STAFF = [("1", "유진"), ("2", "소라"), ("3", "준호"), ("4", "하은"), ("5", "도윤"), ("6", "서연"), ("7", "지우"), ("8", "민서")]
CROP = [("1", "토마토"), ("2", "고추"), ("3", "상추"), ("4", "딸기")]
ADVISOR = [("3", "1"), ("5", "2"), ("8", "4")]


def draw(d):
    P = d.P
    used = {s for s, _ in ADVISOR}, {c for _, c in ADVISOR}
    sy = table(d, 1, 33, "staff", ("id", "name"), STAFF, (7, 12), dim=[i for i, (n, _) in enumerate(STAFF) if n not in used[0]])
    ay = table(d, 39, 24.2, "advisor", ("staff_id", "crop_id"), ADVISOR, (11, 11))
    cy = table(d, 80, 26, "crop", ("id", "name"), CROP, (7, 12), dim=[i for i, (n, _) in enumerate(CROP) if n not in used[1]])
    for y, (s, c) in zip(ay, ADVISOR):
        d.arrow(38.8, y, 20.3, sy[int(s) - 1], lw=1.7)
        d.arrow(61.2, y, 79.7, cy[int(c) - 1], lw=1.7)
    for x, s in ((29.5, "1:1"), (70.5, "N:1")):
        d.text(x, 31.8, s, size=11, color=P["accent"])


diagram("29-fk-side", draw, w=10, h=3.65, xmax=100, ymax=36.5)
