"""토큰 하나에서 관리자까지: 걸음마다 다음 걸음을 열어 준 권한과 끊을 자리 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for x, t in ((15.5, "공격자가 쥔 것"), (50, "다음 걸음을 열어 준 권한"), (84.5, "여기서 끊는다")):
        d.text(x, 55.6, t, size=11, weight="bold")
    steps = ("개발자의\nGitHub 토큰", "GitHub의\n서비스 계정", "배포 역할의\n임시 자격 증명", "새로 만든\n관리자 역할", "S3의 자료,\n운영 서버와 DB")
    opens = (
        ("조직의 저장소에서\n빌드를 돌릴 수 있다", "토큰을 짧고 좁게\n만든다"),
        ("배포 역할이 이 계정의\n작업을 믿는다", "저장소와 브랜치로\n좁힌다"),
        ("새 역할을 만들고\n권한을 붙일 수 있다", "배포 역할에서\n이 권한을 뺀다"),
        ("무엇이든 할 수 있다", "역할이 생기면\n바로 알린다"),
    )
    h, step = 6.6, 11.6
    ys = [46.6 - i * step for i in range(5)]
    for i, (y, t) in enumerate(zip(ys, steps)):
        hot = i == 3
        d.box(3, y, 25, h, P["brown"], ec=P["orange"] if hot else None, lw=2.2 if hot else 1.4)
        d.text(15.5, y + h / 2, t, size=10.4)
    for y, (opened, cut) in zip(ys, opens):
        mid = y - (step - h) / 2
        d.arrow(15.5, y - 0.3, 15.5, y - step + h + 0.3, color=P["orange"])
        d.ax.plot([17.0, 36.4], [mid, mid], color=P["orange"], lw=1.2, ls=(0, (3, 3)), zorder=1)
        d.box(36.5, mid - 3.2, 27, 6.4, P["purple"])
        d.text(50, mid, opened, size=10.2)
        d.ax.plot([63.8, 73.2], [mid, mid], color=P["accent"], lw=1.6, zorder=1)
        d.box(73.3, mid - 3.2, 22.5, 6.4, P["bg"], ec=P["accent"], lw=1.7)
        d.text(84.5, mid, cut, size=10.2)


diagram("14-token-to-admin", draw, w=10.2, h=5.8, ymax=58)
