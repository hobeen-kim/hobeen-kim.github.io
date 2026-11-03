"""9장: 컬럼 이름을 무중단으로 바꾸는 5단계 (name → full_name). 단계마다 바뀐 칸을 강조한다."""
from matplotlib.patches import Patch

from _common import diagram

COLS = [("단계", 2, 25), ("name 컬럼", 28, 17), ("full_name 컬럼", 46, 18),
        ("앱이 읽는 곳", 65, 15), ("앱이 쓰는 곳", 81, 17)]

# 각 행: (단계, name, full_name, 읽기, 쓰기, 바뀐 칸 번호 집합, 주황 칸 번호 집합)
ROWS = [
    ("1 새 컬럼 추가 (DDL)", "값 있음", "새로 생김 (NULL)", "name", "name", {2}, set()),
    ("2 이중 쓰기 배포", "값 있음", "새 행만 채워짐", "name", "name + full_name", {4}, set()),
    ("3 백필 (청크 UPDATE)", "값 있음", "옛 행도 채워짐", "name", "name + full_name", {2}, set()),
    ("4 읽기 전환 배포", "값 있음", "모든 행 채워짐", "full_name", "name + full_name", {3}, set()),
    ("5 옛 컬럼 정리", "쓰기 중단 후 DROP", "모든 행 채워짐", "full_name", "full_name", {4}, {1}),
]


def draw(d):
    P = d.P
    top = 41
    rh = 6.6
    # 머리줄
    for title, x, w in COLS:
        d.box(x, top, w, 5, P["gray"])
        d.text(x + w / 2, top + 2.5, title, size=10.5, weight="bold")
    for r, row in enumerate(ROWS):
        y = top - (r + 1) * (rh + 0.6)
        label, *cells, changed, warn = row
        values = [label] + cells
        for c, ((_, x, w), v) in enumerate(zip(COLS, values)):
            if c == 0:
                fc, ec = P["blue"], None
            elif c in warn:
                fc, ec = P["brown"], P["orange"]
            elif c in changed:
                fc, ec = P["green"], P["accent"]
            else:
                fc, ec = P["chip"], None
            d.box(x, y, w, rh, fc, ec=ec, lw=1.8 if ec else 1.2)
            d.text(x + w / 2, y + rh / 2, v, size=9.8,
                   weight="bold" if c == 0 else "normal")

    d.legend([Patch(facecolor=P["green"], edgecolor=P["accent"], label="이 단계에서 바뀐 곳"),
              Patch(facecolor=P["brown"], edgecolor=P["orange"], label="옛 컬럼 삭제")],
             loc="lower right", anchor=(0.995, 0.0), fontsize=9.5)


diagram("09-rename-column", draw, w=12, h=5.6, xmax=100, ymax=46.67)
