"""CH26 4절 패킹: 디스크의 모습과 메모리의 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.ax.set_ylim(6.5, 47)

    def original(x, title, foot, ec=None, stub=False):
        d.text(x + 11, 44.6, title, size=11.5)
        y = 41.5
        if stub:
            y -= 5.4
            d.box(x, y + 0.4, 22, 4.4, P["gray"])
            d.text(x + 11, y + 2.6, "푸는 코드", size=10.5)
        for name, color, h in ((".text", "purple", 7.4), (".rdata", "green", 6.4), (".data", "green", 6.4), (".rsrc", "green", 6.4)):
            h = h - (1.35 if stub else 0)
            y -= h
            d.box(x, y + 0.3, 22, h - 0.6, P[color], ec=ec, lw=2.0 if ec else 1.4)
            d.text(x + 11, y + h / 2, name, size=11)
        d.text(x + 11, 10.4, foot, size=10, color=P["dim"])

    original(3, "원래 파일", "글자와 구조가\n그대로 보인다")
    # 패킹한 파일
    d.text(50, 44.6, "디스크의 패킹된 파일", size=11.5)
    d.box(39, 36.5, 22, 4.4, P["gray"])
    d.text(50, 38.7, "푸는 코드", size=10.5)
    d.box(39, 20.5, 22, 15.2, P["brown"])
    d.text(50, 28.1, "압축하거나 암호화해\n뒤섞인 덩어리", size=10.5)
    d.text(50, 10.4, "푸는 코드 말고는\n읽을 것이 없다", size=10, color=P["dim"])
    original(75, "실행한 뒤의 메모리", "풀린 코드를\n여기서 본다", ec=P["accent"], stub=True)

    d.arrow(26, 28, 38, 28, color=P["orange"])
    d.text(32, 31, "패킹", size=10.5)
    d.arrow(62, 28, 74, 28)
    d.text(68, 31, "실행", size=10.5)


diagram("26-packing", draw, w=10.5, h=4.3, ymax=47)
