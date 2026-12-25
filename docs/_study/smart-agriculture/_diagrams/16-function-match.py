"""16장 4절: 트랙터 쪽과 살포기 쪽 사양서의 기능 이름을 맞춰 보기(지어낸 두 기계)."""
from _common import diagram

ROWS = [("UT", "UT", "화면이 뜬다"), ("TECU", "TECU", "속도를 듣는다"), ("TC-BAS", "TC-BAS", "넓이와 양을 적는다"),
        ("", "TC-GEO", "처방 지도를 못 쓴다"), ("TC-SC", "", "겹친 자리에서 못 끈다"), ("AUX-N", "AUX-O", "조이스틱으로 못 다룬다")]


def draw(d):
    P, ax = d.P, d.ax
    d.text(14, 47.4, "트랙터 쪽", size=12.5)
    d.text(86, 47.4, "살포기 쪽", size=12.5)
    for i, (left, right, result) in enumerate(ROWS):
        y = 38.2 - i * 7.3
        ok = left == right
        for x, name in ((5, left), (77, right)):
            if name:
                d.box(x, y, 18, 5.4, P["brown"])
                d.text(x + 9, y + 2.7, name, size=11.5)
            else:
                d.box(x, y, 18, 5.4, P["bg"])
                ax.patches[-1].set_linestyle((0, (3, 3)))
                d.text(x + 9, y + 2.7, "없음", size=11, color=P["dim"])
        color = P["accent"] if ok else P["orange"]
        if ok:
            ax.plot([23.6, 76.4], [y + 2.7] * 2, color=color, lw=2.4, zorder=1)
        else:                                    # 두 끝이 만나지 못한다
            ax.plot([23.6, 30], [y + 2.7] * 2, color=color, lw=2.4, ls=(0, (2, 1.6)), zorder=1)
            ax.plot([70, 76.4], [y + 2.7] * 2, color=color, lw=2.4, ls=(0, (2, 1.6)), zorder=1)
        ax.text(50, y + 2.7, result, fontsize=12, color=color, ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="square,pad=0.35", fc=P["bg"], ec="none"))


diagram("16-function-match", draw, w=9.4, h=4.7)
