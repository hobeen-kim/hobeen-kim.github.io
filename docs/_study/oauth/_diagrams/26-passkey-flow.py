"""CH26 2절 Passkey를 등록하고 로그인하는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("26-passkey-flow", [
    ("k", "인증기\n(휴대폰의 열쇠 보관소)", "chip"),
    ("b", "브라우저\n(민지)", "gray"),
    ("a", "인가 서버", "purple"),
], [
    phase("등록"),
    msg("b", "a", "Passkey 만들기"),
    ret("a", "b", "난수와 사이트의 주소"),
    msg("b", "k", "이 주소의 열쇠를 만들어 달라"),
    act("k", "지문을 확인하고\n열쇠 한 쌍을 만든다"),
    ret("k", "b", "공개 키"),
    msg("b", "a", "공개 키 (계정에 저장한다)"),
    phase("로그인"),
    ret("a", "b", "새 난수"),
    msg("b", "k", "난수와 지금 보는 주소에\n서명해 달라"),
    act("k", "지문을 확인하고\n개인 키로 서명한다"),
    ret("k", "b", "서명"),
    msg("b", "a", "서명"),
    act("a", "저장해 둔 공개 키로\n서명을 확인한다", "purple"),
])
