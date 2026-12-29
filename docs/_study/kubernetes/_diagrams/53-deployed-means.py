"""CH53 4절 성공이라고 말하는 때 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("53-deployed-means", [
    ("c", "CI", "gray"),
    ("h", "헬름", "green"),
    ("a", "API 서버", "purple"),
    ("p", "노드의 kubelet", "chip"),
], [
    phase("옵션 없이"),
    msg("c", "h", "helm upgrade"),
    msg("h", "a", "매니페스트를 넣는다"),
    ret("h", "c", "성공, 종료 코드 0"),
    msg("p", "a", "파드가 뜨지 못했다", "orange"),
    phase("--rollback-on-failure --timeout 20s"),
    msg("c", "h", "helm upgrade"),
    msg("h", "a", "매니페스트를 넣는다"),
    msg("p", "a", "파드가 뜨지 못했다", "orange"),
    act("h", "20초 동안 지켜본다", "green"),
    msg("h", "a", "앞의 매니페스트로 되돌린다"),
    ret("h", "c", "실패, 종료 코드 1"),
])
