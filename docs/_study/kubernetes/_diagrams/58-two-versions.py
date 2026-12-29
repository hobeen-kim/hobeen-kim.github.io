"""58장 4절: 저장은 v1 하나. 변환이 없으면 이름이 다른 칸이 사라지고, 변환 웹훅은 옮겨 준다 (light/dark PNG)."""
from _common import diagram


def row(d, y, title, stored, back, ok):
    P = d.P
    d.text(1, y + 13.6, title, size=10.5, ha="left")
    d.box(1, y, 21, 10, P["blue"])
    d.text(11.5, y + 5, "v2로 넣는다\nperiod: 2w", size=10)
    d.box(39.5, y, 21, 10, P["brown"], ec=P["accent"] if ok else P["orange"], lw=2.2)
    d.text(50, y + 5, "v1 모양으로 저장\n" + stored, size=10)
    d.box(78, y, 21, 10, P["blue"], ec=None if ok else P["orange"], lw=1.4 if ok else 2.2)
    d.text(88.5, y + 5, "v2로 읽는다\n" + back, size=10)
    c = None if ok else P["orange"]
    d.arrow(22.6, y + 5, 39, y + 5, color=c)
    d.arrow(61.1, y + 5, 77.5, y + 5, color=c)


def draw(d):
    P = d.P
    row(d, 25, "변환을 정하지 않으면", "period 버려짐", "period 없음", False)
    d.text(30.8, 32.6, "apiVersion의\n글자만 바꾼다", size=9.2, color=P["dim"], va="bottom")
    d.text(69.3, 32.6, "apiVersion의\n글자만 바꾼다", size=9.2, color=P["dim"], va="bottom")
    row(d, 3, "변환 웹훅을 두면", "days: 14", "period: 2w", True)
    d.text(30.8, 9.6, "웹훅이\n2w를 14로", size=9.2, color=P["dim"], va="bottom")
    d.text(69.3, 9.6, "웹훅이\n14를 2w로", size=9.2, color=P["dim"], va="bottom")


diagram("58-two-versions", draw, w=11, h=4.8, ymax=42)
