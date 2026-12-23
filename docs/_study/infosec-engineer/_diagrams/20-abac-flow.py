"""CH20 5절 속성 기반 접근통제: 요청 하나가 PEP, PDP, PIP를 지나는 순서 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("20-abac-flow", [
    ("u", "준호", "gray"),
    ("pep", "PEP\n(집행)", "blue"),
    ("pdp", "PDP\n(결정)", "purple"),
    ("pip", "PIP\n(정보)", "green"),
], [
    note("pdp", "pip", "PDP가 볼 정책은 PAP에서 미리 써 둔다"),
    msg("u", "pep", "21046번 주문을 보여 달라"),
    msg("pep", "pdp", "준호가 이 주문을\n읽어도 되나?"),
    msg("pdp", "pip", "판단에 쓸\n속성을 달라"),
    ret("pip", "pdp", "창고 담당, 출고 대기,\n회사 안, 10시 20분"),
    act("pdp", "정책과 견준다", "purple"),
    ret("pdp", "pep", "허용"),
    ret("pep", "u", "주문을 보여 준다"),
])
