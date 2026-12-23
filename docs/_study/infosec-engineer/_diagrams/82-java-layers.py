"""CH82 3절 클래스가 실행되기까지 지나는 문과 지금의 격리 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(20, 2, 58, 34, P["chip"], ec=P["accent"], lw=2.2)
    d.text(49, 32.8, "지금은 바깥에서 가둔다: 컨테이너, 운영체제의 격리", size=11.5, color=P["accent"])
    d.box(1, 13, 13, 11, P["gray"])
    d.text(7.5, 18.5, "클래스 파일", size=12)
    steps = [(22, "클래스 로더", "부모에게\n먼저 묻는다"), (40.5, "바이트코드\n검증기", "형과 스택을\n확인한다"), (59, "실행", "배열의 경계를\n지킨다")]
    for x, name, sub in steps:
        d.box(x, 10, 16.5, 17, P["blue"])
        d.text(x + 8.25, 22.0, name, size=12.5, weight="bold")
        d.text(x + 8.25, 14.6, sub, size=11, color=P["text"])
    d.box(82.5, 13, 16.5, 11, P["green"])
    d.text(90.75, 18.5, "파일, 네트워크", size=12)
    d.arrow(14.3, 18.5, 21.7, 18.5)
    d.arrow(38.7, 18.5, 40.3, 18.5)
    d.arrow(57.2, 18.5, 58.8, 18.5)
    d.arrow(75.8, 18.5, 82.2, 18.5)
    d.ax.plot([22, 75.5, 75.5, 22, 22], [3.4, 3.4, 8.0, 8.0, 3.4], color=P["edge"], lw=1.3, ls=(0, (4, 3)))
    d.text(48.75, 5.7, "옛 샌드박스: Security Manager (24부터 동작하지 않는다)", size=11, color=P["dim"])


diagram("82-java-layers", draw, w=11.8, h=4.4, ymax=38)
