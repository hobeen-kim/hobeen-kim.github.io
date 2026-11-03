"""23장 2절: 계정마다 허용하는 작업과 거부하는 작업 (최소 권한 원칙)."""
from _common import diagram


def draw(d):
    P = d.P
    cols = ["SELECT", "INSERT·UPDATE\n·DELETE", "CREATE·ALTER\n·DROP", "GRANT", "다른 DB"]
    rows = [
        ("애플리케이션 계정", "웹·API 서버", (1, 1, 0, 0, 0)),
        ("읽기 전용 계정", "통계·분석·운영 조회", (1, 0, 0, 0, 0)),
        ("마이그레이션 계정", "배포 때 스키마 변경", (1, 1, 1, 0, 0)),
        ("관리자 계정", "DBA, 원격 접속 막음", (1, 1, 1, 1, 1)),
    ]
    x0, cw = 27.0, 14.4
    top = 33.0
    # 열 머리
    for j, c in enumerate(cols):
        d.box(x0 + j * cw, top - 0.5, cw - 0.8, 6.0, P["gray"], lw=1.0)
        d.text(x0 + j * cw + (cw - 0.8) / 2, top + 2.5, c, size=8.2, weight="bold")
    # 행
    rh = 7.4
    for i, (name, use, allow) in enumerate(rows):
        y = top - 2.2 - (i + 1) * rh
        d.box(1, y, 24.5, rh - 1.0, P["blue"])
        d.text(13.25, y + (rh - 1.0) / 2 + 1.1, name, size=8.8, weight="bold")
        d.text(13.25, y + (rh - 1.0) / 2 - 1.5, use, size=7.6, color=P["dim"])
        for j, ok in enumerate(allow):
            fc = P["green"] if ok else P["chip"]
            ec = P["accent"] if ok else P["edge"]
            d.box(x0 + j * cw, y, cw - 0.8, rh - 1.0, fc, ec=ec, lw=1.6 if ok else 1.0)
            if not ok:
                d.ax.patches[-1].set_linestyle((0, (4, 3)))
            d.text(x0 + j * cw + (cw - 0.8) / 2, y + (rh - 1.0) / 2, "허용" if ok else "거부",
                   size=8.8, color=P["accent"] if ok else P["dim"])


diagram("23-least-privilege", draw, w=12, h=4.0, xmax=100, ymax=39.5)
