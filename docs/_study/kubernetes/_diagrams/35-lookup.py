"""35장 1절: 같은 짧은 이름이라도 방마다 다른 전체 이름을 묻는다 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("35-lookup", [
    ("a", "farm의\nfarm-api 파드", "blue"),
    ("c", "CoreDNS", "green"),
    ("b", "farm-dev의\nfarm-api 파드", "blue"),
], [
    act("a", "farm-db-0.farm-db를 부른다"),
    msg("a", "c", "farm-db-0.farm-db\n.farm.svc.cluster.local"),
    ret("c", "a", "10.244.1.169"),
    phase("farm-dev에서 부르면"),
    act("b", "farm-db-0.farm-db를 부른다"),
    msg("b", "c", "farm-db-0.farm-db\n.farm-dev.svc.cluster.local", "orange"),
    ret("c", "b", "없는 이름 (NXDOMAIN)", "orange"),
], w=9.5)
