"""CH43 4절 소라의 PC가 다른 망의 file에 보내기까지: ARP로 방화벽의 MAC 주소를 알아낸다 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("43-arp-flow", [
    ("p", "소라의 PC\n192.168.30.11", "gray"),
    ("o", "직원 PC\n192.168.30.12", "gray"),
    ("f", "방화벽\n192.168.30.1", "bg"),
    ("s", "file\n192.168.20.20", "green"),
], [
    act("p", "표에 방화벽의\nMAC 주소가 없다"),
    msg("p", "f", "모두에게: 192.168.30.1을 쓰는 기기는?"),
    act("o", "내 주소가 아니니 버린다"),
    ret("f", "p", "소라의 PC에게만: 나다. MAC 주소는 ...:01"),
    act("p", "표에 적어 둔다"),
    msg("p", "f", "목적지 IP는 file, 목적지 MAC은 ...:01"),
    msg("f", "s", "새 프레임에 담아\n넘긴다"),
], w=11)
