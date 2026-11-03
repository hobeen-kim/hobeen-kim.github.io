"""1장 7절: ANSI/SPARC 3단계 스키마. 사용자 → 외부 스키마(여럿) → 개념 스키마(하나) → 내부 스키마(하나) → 저장 장치.
옛 글 mermaid(사용자 A~C, 외부 스키마 1~3, 개념, 내부, 물리적 저장소)를 그림으로 옮기고 사상 두 개를 표시했다."""
from matplotlib.patches import Ellipse, Rectangle

from _common import diagram


def cylinder(d, x, y, w, h, fc, ec):
    ax = d.ax
    eh = h * 0.2
    ax.add_patch(Ellipse((x + w / 2, y + eh / 2), w, eh, facecolor=fc, edgecolor=ec, lw=1.4, zorder=0.4))
    ax.add_patch(Rectangle((x, y + eh / 2), w, h - eh, facecolor=fc, edgecolor="none", zorder=0.5))
    ax.plot([x, x], [y + eh / 2, y + h - eh / 2], color=ec, lw=1.4, zorder=0.6)
    ax.plot([x + w, x + w], [y + eh / 2, y + h - eh / 2], color=ec, lw=1.4, zorder=0.6)
    ax.add_patch(Ellipse((x + w / 2, y + h - eh / 2), w, eh, facecolor=fc, edgecolor=ec, lw=1.4, zorder=0.7))


def draw(d):
    P = d.P
    # 왼쪽 단계 이름
    for y, lab in ((58, "사용자"), (45, "외부 단계"), (30.5, "개념 단계"), (17.5, "내부 단계"),
                   (5.5, "저장 장치")):
        d.text(9, y, lab, size=10, color=P["dim"], weight="bold")
    for y in (52.2, 38.0, 24.0, 11.2):
        d.ax.plot([2, 98], [y, y], color=P["edge"], lw=0.8, ls=":", zorder=0.2)

    users = [("사용자 A\n배송팀", 24), ("사용자 B\n고객센터", 48), ("사용자 C\n정산팀", 72)]
    exts = ["외부 스키마 1\n주문번호·이름·주소", "외부 스키마 2\n이름·전화번호", "외부 스키마 3\n주문·결제 금액"]
    for (u, x), e in zip(users, exts):
        d.box(x, 54.5, 18, 7.5, P["blue"])
        d.text(x + 9, 58.25, u, size=9.2)
        d.arrow(x + 9, 54.5, x + 9, 49.6)
        d.box(x - 1, 40.5, 20, 9, P["green"])
        d.text(x + 9, 45, e, size=9.0)
        d.arrow(x + 9, 40.5, 55 + (x + 9 - 57) * 0.45, 34.6, color=P["orange"], lw=2.0)

    d.box(22, 27, 70, 7.5, P["purple"], ec=P["violet"], lw=1.6)
    d.text(57, 30.75, "개념 스키마: 조직 전체의 테이블·컬럼·관계·제약 조건 (하나)", size=9.6)
    d.arrow(57, 27, 57, 21.6, color=P["violet"], lw=2.0)
    d.box(22, 14, 70, 7.5, P["brown"])
    d.text(57, 17.75, "내부 스키마: 저장 형식·인덱스·파일 배치 (하나)", size=9.6)
    d.arrow(57, 14, 57, 10.4)
    cylinder(d, 44, 1.2, 26, 9.2, P["gray"], P["edge"])
    d.text(57, 5.2, "디스크의 데이터 파일", size=9.2)

    # 사상 표시
    for x, y, s, c in ((88, 38.0, "외부/개념 사상", P["orange"]), (75, 24.0, "개념/내부 사상", P["violet"])):
        d.ax.text(x, y, s, fontsize=9.2, color=c, fontweight="bold", ha="center", va="center", zorder=6,
                  bbox=dict(facecolor=P["bg"], edgecolor="none", pad=2.0))


diagram("01-three-schema", draw, w=12, h=7.68, xmax=100, ymax=64)
