"""CH75 1절 DHCP의 네 메시지와 임대 갱신 (light/dark PNG)."""
from _common import msg, phase, ret, sequence

sequence("75-dhcp-steps", [
    ("p", "새 노트북\n(아직 주소가 없다)", "gray"),
    ("s", "DHCP 서버\n(192.168.30.1)", "blue"),
], [
    msg("p", "s", "DISCOVER: DHCP 서버가 있는가 (브로드캐스트)"),
    ret("s", "p", "OFFER: 192.168.30.42를 쓰겠는가 (브로드캐스트)"),
    msg("p", "s", "REQUEST: 이 서버의 그 주소를 쓰겠다 (브로드캐스트)"),
    ret("s", "p", "ACK: 여덟 시간 동안 빌려준다 (브로드캐스트)"),
    phase("네 시간 뒤 (임대 시간의 절반)"),
    msg("p", "s", "REQUEST: 더 쓰겠다 (이 서버에만)"),
    ret("s", "p", "ACK: 다시 여덟 시간"),
], w=9)
