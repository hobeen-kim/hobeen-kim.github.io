# 9, 10장 검증 보고

오케스트레이터가 독자 시험(reader-09-10.md)을 보고 직접 고쳤다. 막힘 4곳과 걸림 16곳 가운데 하나(9장 5절, 새 컨테이너가 같은 주소를 받는지)만 돌려 본 뒤에 정한다.

- 9장: 서버로 옮길 때 이미지를 레지스트리에 올리는 것과 `ports`를 여는 것을 5절에 넣었다. 이름과 DNS, `CMD`, `--wait`, `000`의 뜻을 풀었다
- 10장: shim이 하는 일(출력과 종료 코드)과 runc를 부르는 것이 shim이라는 것을 적었다. 근거는 https://github.com/containerd/containerd/blob/main/docs/runtime-v2.md
- 받아들이지 않은 것: 없음
