"""35장 5절: 이름이 안 풀릴 때 볼 순서 (light/dark PNG)."""
from _common import diagram

LEFT = ["이름의 오타", "빠뜨린 네임스페이스", "헤드리스라면 준비된 파드"]
RIGHT = ["파드의 /etc/resolv.conf", "CoreDNS 파드", "CoreDNS의 로그", "kube-dns 서비스 뒤의 주소", "네트워크 폴리시와 방화벽"]


def column(d, x, w, items, color, top):
    P = d.P
    for i, s in enumerate(items):
        y = top - i * 8.4
        d.box(x, y, w, 6, P[color])
        d.text(x + w / 2, y + 3, f"{i + 1}. {s}", size=10.3)
        if i:
            d.arrow(x + w / 2, y + 8.3, x + w / 2, y + 6.1, lw=1.4)


def draw(d):
    P = d.P
    d.box(34, 55, 32, 7, P["gray"])
    d.text(50, 58.5, "얼마 만에 실패했나", size=11.5)
    d.path([(33.6, 58.5), (21, 58.5), (21, 47.4)])
    d.text(20, 61, "바로", size=10.5, color=P["accent"])
    d.path([(66.4, 58.5), (78, 58.5), (78, 47.4)])
    d.text(79, 61, "몇 초 뒤", size=10.5, color=P["accent"])
    for x, s in ((21, "없는 이름이라는 답을 받았다"), (78, "아무 답도 받지 못했다")):
        d.text(x, 45, s, size=10.5)
    column(d, 5, 32, LEFT, "blue", 36)
    column(d, 61, 34, RIGHT, "green", 36)


diagram("35-checklist", draw, w=9.5, h=6, ymax=64)
