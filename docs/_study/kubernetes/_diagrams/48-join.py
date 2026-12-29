"""48장 4절: 워커 노드가 토큰으로 들어가 제 인증서를 받고 노드로 등록되는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("48-join", [
    ("w", "새 서버\n(kubeadm join, kubelet)", "blue"),
    ("a", "API 서버", "purple"),
    ("c", "컨트롤러 매니저", "purple"),
], [
    msg("w", "a", "클러스터의 CA 인증서를 달라"),
    act("w", "받은 것의 해시를 명령에 적힌 값과 견준다"),
    msg("w", "a", "토큰을 내밀고 인증서를 신청한다(CSR)"),
    msg("c", "a", "신청을 승인하고 서명한다"),
    ret("a", "w", "이 노드의 인증서"),
    msg("w", "a", "새 인증서로 접속해 노드를 등록한다"),
], w=10)
