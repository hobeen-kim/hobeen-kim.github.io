"""28장 1절: "상담사는 작물 하나를 맡는다"는 말이 설계의 네 단계를 지나며 바뀌는 모양 (light/dark PNG)."""
from importlib import import_module

from _common import badge, diagram

erd = import_module("28-crows-foot")
DDL = """CREATE TABLE advisor (
  staff_id INT PRIMARY KEY,
  crop_id  INT NOT NULL,
  FOREIGN KEY (crop_id)
    REFERENCES crop (id)
);"""
STAGES = [("요구 분석", 1), ("개념적 설계", 25), ("논리적 설계", 45), ("물리적 설계", 71)]


def draw(d):
    P, ax = d.P, d.ax
    mid = 13.4
    for i, (name, x) in enumerate(STAGES):
        badge(d, x + 1.2, 29.6, i + 1)
        d.text(x + 3.2, 29.5, name, size=10.5, ha="left")
        if i:
            d.arrow(x - 4.6, mid, x - 0.9, mid, lw=2.0)

    # 1 말
    d.box(1.2, mid - 6, 18.6, 12, P["chip"], lw=1.2)
    d.text(10.5, mid, "상담사는\n작물 하나를 맡는다", size=10.5)

    # 2 상자와 선
    low = erd.entity(d, 25.5, mid + 9.3, 14, "작물")
    erd.entity(d, 25.5, mid - 5.1, 14, "상담사")
    erd.rel(d, [(32.5, low), (32.5, mid - 5.1)], "one", "zero_many")
    d.text(34.6, mid, "맡는다", size=9.5, color=P["dim"], ha="left")

    # 3 테이블과 외래 키
    erd.entity(d, 45, mid + 12.3, 18, "crop", ("id", "name"))
    erd.entity(d, 45, mid - 1.5, 18, "advisor", ("staff_id", "crop_id"))
    rows = {"crop.id": mid + 6.4, "advisor.staff_id": mid - 7.4, "advisor.crop_id": mid - 10.7}
    for key, s, color in (("crop.id", "기본 키", "accent"), ("advisor.staff_id", "기본 키", "accent"),
                          ("advisor.crop_id", "외래 키", "violet")):
        d.text(62, rows[key], s, size=8.5, color=P[color], ha="right")
    a, b = rows["advisor.crop_id"], rows["crop.id"]
    d.path([(63.2, a), (65.2, a), (65.2, b), (63.2, b)], color=P["violet"], lw=1.5)

    # 4 그대로 돌릴 수 있는 글
    d.box(71.2, mid - 9.1, 27.8, 18.2, P["chip"], lw=1.2)
    ax.text(72.8, mid, DDL, fontsize=9, family="Menlo", color=P["text"], ha="left", va="center", linespacing=1.55,
            zorder=5)


diagram("28-design-stages", draw, w=10, h=3.2, xmax=100, ymax=32)
