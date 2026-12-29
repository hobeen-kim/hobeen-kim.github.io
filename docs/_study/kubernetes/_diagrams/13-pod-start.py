"""13장 4절: kubectl apply부터 파드가 요청을 받기까지. 16장, 26장, 57장이 이 번호를 가리킨다 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("13-pod-start", [
    ("u", "소라\n(kubectl)", "gray"),
    ("c", "컨트롤러\n매니저", "purple"),
    ("a", "API 서버\n(뒤에 etcd)", "purple"),
    ("s", "스케줄러", "purple"),
    ("k", "고른 노드의\nkubelet", "chip"),
], [
    msg("u", "a", "farm-api.yaml을 넣는다"),
    act("a", "확인하고 etcd에 적는다", "brown"),
    ret("a", "c", "디플로이먼트가 생겼다"),
    msg("c", "a", "파드를 적는다\n(노드 칸은 빈칸)"),
    ret("a", "s", "노드가 빈\n파드가 있다"),
    msg("s", "a", "노드 이름을\n적는다"),
    ret("a", "k", "네 노드에 파드가 생겼다"),
    act("k", "containerd에 시켜\n컨테이너를 띄운다"),
    msg("k", "a", "떴다고 알린다 (Running, IP 주소)"),
    ret("a", "c", "파드가 준비됐다"),
    msg("c", "a", "서비스 뒤의 목록에\n주소를 넣는다"),
], w=11)
