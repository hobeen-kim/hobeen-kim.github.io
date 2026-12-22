"""16장 5절: 필수 작업은 등록을 한 번 시키고, 인증 흐름은 로그인할 때마다 요구한다."""
from _common import diagram


def draw(d):
    P = d.P
    d.ax.set_ylim(3.5, 39.5)
    xs = [22, 42, 62, 82]
    heads = ["첫 로그인", "다음 로그인", "OTP를 스스로 지운다", "그다음 로그인"]
    for x, h in zip(xs, heads):
        d.text(x + 7.5, 36.5, h, size=10.5, color=P["dim"])
    rows = [
        (22.5, "필수 작업만 단\n준호", ["비밀번호\nOTP 등록", "비밀번호\n번호", "등록한 것이\n없어진다", "비밀번호만으로\n들어온다"]),
        (6.5, "흐름으로 강제한\n소라", ["비밀번호\nOTP 등록", "비밀번호\n번호", "등록한 것이\n없어진다", "비밀번호\nOTP 다시 등록"]),
    ]
    for y, who, cells in rows:
        d.box(1.5, y, 16, 9.5, P["gray"])
        d.text(9.5, y + 4.75, who, size=10.5)
        for i, (x, c) in enumerate(zip(xs, cells)):
            hole = y > 20 and i == 3
            d.box(x, y, 15, 9.5, P["chip"] if i == 2 else P["purple"], ec=P["orange"] if hole else None, lw=2.4 if hole else 1.4)
            d.text(x + 7.5, y + 4.75, c, size=10, color=P["orange"] if hole else None)
            if i:
                d.arrow(xs[i - 1] + 15.4, y + 4.75, x - 0.4, y + 4.75, color=P["orange"] if hole else None)
        d.arrow(17.9, y + 4.75, xs[0] - 0.4, y + 4.75)


diagram("16-ask-or-require", draw, w=10.5, h=3.8, ymax=40)
