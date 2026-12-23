"""CH51 2절 해시 락으로 잠근 태그를 여는 흐름 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("51-hash-lock", [
    ("t", "태그\n(키 대신 metaID 저장)", "gray"),
    ("r", "리더", "blue"),
    ("s", "서버\n(metaID와 키의 짝)", "green"),
], [
    msg("r", "t", "누구인가"),
    ret("t", "r", "metaID"),
    msg("r", "s", "metaID"),
    ret("s", "r", "키와 진짜 번호"),
    msg("r", "t", "키"),
    act("t", "키의 해시가 metaID와 같은가"),
    ret("t", "r", "같으면 진짜 번호를 알려 준다"),
], w=10)
