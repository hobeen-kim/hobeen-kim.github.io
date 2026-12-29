"""56장 5절: 지표와 로그를 모으는 구성 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    src = [(38, "앱의 /metrics", "요청 수, 걸린 시간", "blue"),
           (29, "kube-state-metrics", "오브젝트의 상태", "blue"),
           (20, "kubelet", "파드의 CPU와 메모리", "gray"),
           (11, "node-exporter", "노드의 디스크와 메모리", "blue"),
           (0.8, "/var/log/pods", "모든 파드의 로그", "brown")]
    for y, name, memo, color in src:
        d.box(2, y, 25, 7.2, P[color])
        d.text(14.5, y + 4.9, name, size=10.3)
        d.text(14.5, y + 2, memo, size=8.8, color=P["dim"])
    d.box(43, 23, 16, 9, P["blue"])
    d.text(51, 27.5, "Prometheus\n(지표를 쌓는다)", size=10)
    for y in (41.6, 32.6, 23.6, 14.6):
        d.ax.plot([35, 29.5], [y, y], color=P["accent"], lw=1.6, zorder=3)
        d.arrow(31, y, 27.1, y, lw=1.6)
    d.ax.plot([35, 35], [14.6, 41.6], color=P["accent"], lw=1.6, zorder=3)
    d.ax.plot([35, 42.8], [27.5, 27.5], color=P["accent"], lw=1.6, zorder=3)
    d.text(38.9, 29.4, "때마다\n읽는다", size=8.8, color=P["dim"])
    d.box(33, 0.8, 13, 7.2, P["blue"])
    d.text(39.5, 4.4, "수집기\n(노드마다)", size=9.8)
    d.box(52, 0.8, 16, 7.2, P["brown"])
    d.text(60, 4.4, "로그 저장소\n(Loki 등)", size=9.8)
    d.arrow(32.7, 4.4, 27.4, 4.4)
    d.arrow(46.3, 4.4, 51.7, 4.4)
    d.box(77, 13, 20, 8, P["gray"])
    d.text(87, 17, "Grafana\n(그래프와 검색)", size=10)
    d.box(77, 32, 20, 8, P["gray"])
    d.text(87, 36, "Alertmanager\n(사람을 부른다)", size=10)
    d.path([(59.3, 29.5), (68, 29.5), (68, 36), (76.7, 36)])
    d.path([(82, 12.7), (82, 4.4), (68.4, 4.4)])
    d.path([(76.7, 17), (64, 17), (64, 25), (59.4, 25)])


diagram("56-collect", draw, w=11, h=5.4, ymax=46.5)
