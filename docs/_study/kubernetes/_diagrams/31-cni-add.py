"""31장 4절: 파드가 뜰 때 containerd가 CNI 프로그램을 불러 주소를 받는 순서 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("31-cni-add", [
    ("k", "kubelet", "chip"),
    ("c", "containerd", "chip"),
    ("n", "CNI 프로그램\n(ptp)", "green"),
    ("i", "주소 장부\n(host-local)", "green"),
], [
    msg("k", "c", "파드의 자리를 만들어라"),
    act("c", "pause가 붙잡을 리눅스\n네트워크 네임스페이스를 만든다"),
    msg("c", "n", "ADD: 이 파드를\n네트워크에 이어라"),
    msg("n", "i", "빈 주소를 하나 다오"),
    ret("i", "n", "10.244.1.247"),
    act("n", "가상 랜선을 잇고\n길을 한 줄 적는다", "green"),
    ret("n", "c", "주소는\n10.244.1.247"),
    ret("c", "k", "자리와 주소가 생겼다"),
    msg("k", "c", "앱 컨테이너를 띄워라"),
])
