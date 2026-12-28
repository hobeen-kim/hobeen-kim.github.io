"""60장 2절: 준비된 문장이 오가는 두 길. 드라이버가 값을 감싸 보내거나, 문장과 값을 따로 보낸다 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("60-prepare-execute", [
    ("d", "앱과 드라이버", "gray"),
    ("m", "MySQL", "purple"),
], [
    phase("기본값: 드라이버가 문장을 완성한다"),
    act("d", "값 속의 따옴표를\n둘로 겹쳐 감싼다"),
    msg("d", "m", "… m.email = ''' OR ''1''=''1'"),
    ret("m", "d", "0행"),
    phase("useServerPrepStmts=true: 문장과 값을 따로 보낸다"),
    msg("d", "m", "문장: … o.id = ? AND m.email = ?"),
    act("m", "읽고 할 일을 정한다", "purple"),
    ret("m", "d", "준비됨"),
    msg("d", "m", "값 둘: 20418,  ' OR '1'='1"),
    ret("m", "d", "0행"),
], w=9.0)
