"""41장 2절: PVC를 낸 다음 컨테이너가 시작되기까지. API 서버는 뺐다 (light/dark PNG)."""
from _common import act, msg, sequence

sequence("41-attach-order", [
    ("k", "노드의\nkubelet", "chip"),
    ("d", "CSI\n드라이버", "brown"),
    ("s", "사이드카", "blue"),
    ("c", "컨트롤러\n매니저", "purple"),
    ("h", "스케줄러", "purple"),
], [
    act("s", "PVC를 본다", "blue"),
    msg("s", "d", "만들어라"),
    act("s", "PV를 적는다", "blue"),
    act("h", "노드를 정한다", "purple"),
    msg("c", "s", "이 노드에\n붙여 달라"),
    msg("s", "d", "붙여라"),
    msg("k", "d", "마운트해라"),
    act("k", "컨테이너 시작", "chip"),
], w=11)
