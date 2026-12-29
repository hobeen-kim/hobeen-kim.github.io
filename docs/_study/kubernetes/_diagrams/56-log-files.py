"""56장 2절: 로그가 노드의 파일로 쌓이고 돌려쓰이는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(20, 3, 57, 42, P["chip"])
    d.text(22, 42.4, "노드", size=10, color=P["dim"], ha="left")
    d.box(23, 31, 14, 7, P["blue"])
    d.text(30, 34.5, "앱의\n표준 출력", size=10)
    d.box(23, 8, 14, 7, P["gray"])
    d.text(30, 11.5, "kubelet", size=11)
    d.text(59.5, 40.6, "/var/log/pods/…/chatty", size=10, color=P["dim"])
    rows = [(31, "0.log", "지금 적는 파일", "brown"),
            (21.5, "0.log.20261228-132640", "10Mi를 넘겨 이름을 바꾼 것", "gray"),
            (12, "0.log.20261228-132610.gz", "더 오래된 것은 압축", "gray")]
    for y, name, memo, color in rows:
        d.box(47, y, 27, 7, P[color])
        d.text(60.5, y + 4.7, name, size=9.8)
        d.text(60.5, y + 2, memo, size=8.8, color=P["dim"])
    d.arrow(37.3, 34.5, 46.6, 34.5)
    d.text(42, 36.3, "containerd", size=8.8, color=P["dim"])
    d.path([(37.3, 11.5), (42, 11.5), (42, 32.6), (46.6, 32.6)])
    d.arrow(60.5, 30.8, 60.5, 28.8, color=P["dim"], lw=1.3)
    d.arrow(60.5, 21.3, 60.5, 19.3, color=P["dim"], lw=1.3)
    d.arrow(60.5, 11.8, 60.5, 7.6, color=P["dim"], lw=1.3)
    d.text(60.5, 5.8, "다섯을 넘으면 지운다", size=9, color=P["dim"])
    d.box(1.5, 8, 13.5, 7, P["gray"])
    d.text(8.25, 11.5, "kubectl\nlogs", size=10)
    d.arrow(15.2, 11.5, 22.7, 11.5)


diagram("56-log-files", draw, w=9, h=5.4, xmax=79, ymax=47)
