"""CH78 2절 SET에서 카드로 내는 순서와 저마다 열어 보는 것 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("78-set-flow", [
    ("m", "민지\n(카드 소지자)", "gray"),
    ("s", "새싹농장\n(상점)", "blue"),
    ("g", "지불 게이트웨이\n(은행 쪽)", "purple"),
    ("i", "발급사\n(민지의 카드사)", "green"),
], [
    msg("m", "s", "카드로 내겠다"),
    ret("s", "m", "상점과 게이트웨이의\n인증서"),
    msg("m", "s", "주문 정보, 이중서명,\n지불 정보의 해시값,\n봉투(지불 정보)"),
    act("s", "주문 정보만 열린다\n이중서명 확인", "blue"),
    msg("s", "g", "승인 요청,\n주문 정보의 해시값,\n받은 봉투 그대로"),
    act("g", "봉투를 연다\n이중서명 확인", "purple"),
    msg("g", "i", "승인 요청"),
    ret("i", "g", "승인"),
    ret("g", "s", "승인 결과"),
    ret("s", "m", "주문 확인"),
    phase("모종을 보낸 뒤"),
    msg("s", "g", "대금 청구"),
], w=10.4)
