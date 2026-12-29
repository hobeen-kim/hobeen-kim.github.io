"""48장 1절: 서버를 마련해 클러스터가 되기까지의 다섯 걸음과, 그 가운데 kubeadm이 맡는 둘 (light/dark PNG)."""
from _common import diagram

STEPS = [
    ("서버 마련하기\n(운영체제, 이름)", False),
    ("노드 준비\n(containerd, kubelet)", False),
    ("컨트롤 플레인 세우기\n(kubeadm init)", True),
    ("CNI 깔기\n(kubectl apply)", False),
    ("노드 붙이기\n(kubeadm join)", True),
]
W, GAP = 17.2, 2.9


def draw(d):
    P = d.P
    for i, (label, mine) in enumerate(STEPS):
        x = 1.2 + i * (W + GAP)
        d.box(x, 6.5, W, 8.5, P["purple"] if mine else P["gray"], ec=P["accent"] if mine else None, lw=2.2 if mine else 1.4)
        d.text(x + W / 2, 10.75, label, size=10)
        d.text(x + W / 2, 3.6, "kubeadm이" if mine else "사람이", size=10, color=P["dim"])
        if i:
            d.arrow(x - GAP + 0.3, 10.75, x - 0.2, 10.75)


diagram("48-five-steps", draw, w=11.5, h=2.1, ymax=17.5)
