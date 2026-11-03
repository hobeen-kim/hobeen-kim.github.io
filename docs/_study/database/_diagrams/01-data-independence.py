"""1장 8절: 물리적 독립성(내부 스키마 변경을 개념/내부 사상이 흡수)과 논리적 독립성(개념 스키마 변경을 외부/개념 사상이 흡수)."""
from _common import diagram

LEVELS = [("응용 프로그램", 38), ("외부 스키마 (뷰)", 28), ("개념 스키마 (테이블)", 17),
          ("내부 스키마 (저장 구조)", 5)]
H = 6


def column(d, x0, changed, change_text, band_y, band_text, band_color, neutral=()):
    P = d.P
    for name, y in LEVELS:
        is_changed = name.startswith(changed)
        if name.startswith(neutral) if neutral else False:
            d.box(x0, y, 44, H, P["chip"], lw=1.2)
            d.text(x0 + 2, y + H / 2, name, size=9.6, ha="left", color=P["dim"])
            d.text(x0 + 42, y + H / 2, "필요하면 함께 바뀐다", size=8.6, ha="right", color=P["dim"])
            continue
        d.box(x0, y, 44, H, P["chip"] if not is_changed else P["brown"],
              ec=P["orange"] if is_changed else P["edge"], lw=2.0 if is_changed else 1.2)
        if is_changed:
            d.text(x0 + 2, y + H / 2, name, size=9.6, ha="left", weight="bold")
            d.text(x0 + 42, y + H / 2, change_text, size=8.8, ha="right", color=P["orange"])
        else:
            d.text(x0 + 2, y + H / 2, name, size=9.6, ha="left")
            d.box(x0 + 34, y + 1.2, 8.6, H - 2.4, P["green"], lw=1.0)
            d.text(x0 + 38.3, y + H / 2, "그대로", size=8.6)
    d.ax.plot([x0, x0 + 44], [band_y, band_y], color=band_color, lw=2.0, ls="--", zorder=2)
    d.text(x0 + 22, band_y + 1.6, band_text, size=8.8, color=band_color, weight="bold")


def draw(d):
    P = d.P
    d.text(25, 47.5, "물리적 독립성", size=11.5, weight="bold")
    d.text(75, 47.5, "논리적 독립성", size=11.5, weight="bold")
    column(d, 3, "내부 스키마", "인덱스 추가, 저장 장치 교체", 13.0,
           "개념/내부 사상이 흡수", P["violet"])
    column(d, 53, "개념 스키마", "컬럼 추가, 테이블 분리", 25.0,
           "외부/개념 사상(뷰 정의)이 흡수", P["orange"], neutral=("내부 스키마",))


diagram("01-data-independence", draw, w=12, h=6.2, xmax=100, ymax=51.6)
