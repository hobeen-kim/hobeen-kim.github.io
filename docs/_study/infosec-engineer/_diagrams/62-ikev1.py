"""CH62 5절 IKEv1의 두 단계: 메인 모드 여섯 메시지와 퀵 모드 세 메시지 (light/dark PNG)."""
from _common import msg, note, phase, ret, sequence

sequence("62-ikev1", [
    ("b", "출하장\nVPN 장비", "blue"),
    ("h", "본사\n방화벽", "blue"),
], [
    phase("1단계: 메인 모드"),
    msg("b", "h", "쓸 수 있는 암호, 해시, DH 그룹의 목록"),
    ret("h", "b", "그 가운데 고른 것"),
    msg("b", "h", "디피-헬먼 공개값, 난수"),
    ret("h", "b", "디피-헬먼 공개값, 난수"),
    note("b", "h", "두 장비가 같은 키를 얻었다. 다음 메시지부터 암호화한다"),
    msg("b", "h", "신원과 인증값"),
    ret("h", "b", "신원과 인증값"),
    phase("2단계: 퀵 모드"),
    msg("b", "h", "ESP에 쓸 암호의 목록, 난수"),
    ret("h", "b", "고른 것, 난수"),
    msg("b", "h", "잘 받았다는 확인"),
], w=8.6)
