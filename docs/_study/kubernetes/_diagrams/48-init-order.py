"""48장 3절: kubeadm init이 파일을 쓰고, kubelet이 정적 파드를 띄우고, 그다음 API 서버에 적는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("48-init-order", [
    ("k", "kubeadm init", "gray"),
    ("f", "/etc/kubernetes\n(노드의 폴더)", "brown"),
    ("l", "kubelet", "blue"),
    ("a", "API 서버\n(etcd와 함께)", "purple"),
], [
    act("k", "사전 점검"),
    msg("k", "f", "인증서와 열쇠"),
    msg("k", "f", "kubeconfig 다섯"),
    msg("k", "f", "정적 파드의\n매니페스트 넷"),
    phase("여기까지는 파일만 있다"),
    msg("k", "l", "설정을 주고 시작시킨다"),
    msg("l", "f", "폴더를 읽는다"),
    msg("l", "a", "정적 파드로 띄운다"),
    ret("a", "k", "답하기 시작한다"),
    phase("여기부터는 API 서버에 적는다"),
    msg("k", "a", "설정, 라벨과 테인트, 토큰"),
    msg("k", "a", "CoreDNS와 kube-proxy"),
], w=10)
