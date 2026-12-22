---
title: "사용자와 자격 증명"
description: "사용자에게 새 속성을 더하고, 비밀번호가 저장되는 모습을 들여다보고, 옛 회원을 옮겨 오고, 사용자가 직접 할 일을 맡기는 법을 익힌다."
date: 2026-12-22
tags: [Keycloak, 사용자프로필, 비밀번호해시, 필수작업]
prev: /study/keycloak/06-service-account
next: /study/keycloak/08-roles-groups
---

# 사용자와 자격 증명

::: info 학습 목표
- 사용자 프로필에 속성을 선언하고, 누가 보고 누가 고칠지 정할 수 있다.
- Admin API로 사용자를 고칠 때 이메일과 이름이 지워지는 조건을 설명할 수 있다.
- 비밀번호 해시에 소금과 느린 계산이 왜 필요한지 설명할 수 있다.
- 옛 시스템의 비밀번호 해시를 그대로 옮겨 올 수 있는지 판단할 수 있다.
- 상황에 맞는 방법을 골라 필수 작업을 걸고, 실제로 걸렸는지 확인할 수 있다.
:::

::: tip 시작하기 전에
[2장](/study/keycloak/02-quickstart)에서 만든 실습 Realm을 쓴다. 명령에 나오는 `$TOKEN`은 `python3 realm.py --token`으로 받은 관리자 토큰이고, 1분이면 만료되므로 401이 나오면 다시 받는다.
:::

민지가 로그인하면 Keycloak은 두 가지를 꺼내 본다. 민지가 누구인지 적어 둔 정보와, 본인인지 확인할 자격 증명이다. 정보는 서비스가 자라면서 늘어난다. 이름과 이메일로 시작했다가 어느 날 지역이 필요해지고, 그다음에는 전화번호가 필요해진다. 자격 증명은 반대로 되도록 적게 알고 있어야 한다. DB가 통째로 새는 날에도 민지의 비밀번호만은 드러나지 않아야 하기 때문이다.

어느 쪽이든 관리자가 끝까지 대신해 줄 수는 없다. 새 비밀번호를 정하고 이메일이 자기 것임을 확인하는 일은 민지가 직접 해야 한다. 정보, 비밀번호, 민지에게 맡기는 일의 순서로 살펴보자.

## 1. 사용자 프로필: 무엇을 적고 누가 고치나

새싹농장 웹은 농장주에게 그 지역의 지원 사업을 골라 보여 주려고 한다. 그러려면 민지의 밭이 어느 지역에 있는지 알아야 한다. 여러 앱과 API가 함께 볼 값이라 앱마다 따로 적어 두면 금세 서로 달라진다. 그래서 Keycloak의 사용자에 `region`이라는 속성을 하나 더하기로 했다. 값은 [국제 표준의 지역 코드](https://ko.wikipedia.org/wiki/ISO_3166-2:KR)로 적는다. 민지의 밭이 있는 경상북도는 `KR-47`이다.

### 선언하지 않은 속성은 버려진다

급한 마음에 Admin API로 속성부터 넣어 보면 이상한 일이 생긴다. `"attributes": {"region": ["KR-47"]}`을 담아 사용자를 만들자 201이 왔다. 그런데 방금 만든 사용자를 다시 읽어 보니 `attributes`가 아예 없었다. 오류도 경고도 없이 버려진 것이다.

Keycloak은 Realm마다 **사용자 프로필**(User Profile)이라는 목록을 두고, 여기에 선언한 속성만 저장한다. 처음에 들어 있는 것은 `username`, `email`, `firstName`, `lastName` 넷이다. 목록에 없는 이름은 말없이 버리므로, `region`을 선언해 두고 `regoin`이라고 잘못 적어 보내도 결과는 같다. 속성이 저장되지 않는다면 이 목록부터 본다.

선언하지 않은 속성까지 받아 주는 `Unmanaged Attributes`라는 설정도 있기는 하다. 다만 [27에서 없어진다고 예고](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes)됐으므로 지금부터 선언해서 쓰는 편이 낫다.

### 속성 선언하기

`Realm settings`의 `User profile` 탭에서 `Create attribute`를 누른다. 이름에 `region`, `Display name`에 "지역"을 적은 다음, `Permission`에서 이 속성을 누가 고치고 누가 볼지 고른다.

![region 속성을 고치는 것은 Admin만, 보는 것은 User와 Admin 모두에게 허락한 Permission 화면](/images/study-keycloak/07-attribute-permission-light.png)
![region 속성을 고치는 것은 Admin만, 보는 것은 User와 Admin 모두에게 허락한 Permission 화면](/images/study-keycloak/07-attribute-permission-dark.png)

어떤 지원 사업이 보일지가 지역에 달려 있으니 민지가 마음대로 바꾸면 곤란하다. 그래서 고치는 것은 관리자에게만 열고, 민지는 보기만 하게 했다. 전화번호처럼 본인이 가장 잘 아는 값이라면 `Who can edit?`에도 `User`를 체크한다.

그 아래의 `Validations`에서는 값의 꼴을 정한다. `pattern` 검사에 `^KR-[0-9]{2}$`를 넣어 두면 누가 "경북"이라고 적었을 때 400으로 막아 준다. 앱마다 값을 다시 의심하지 않아도 되도록 들어오는 문에서 거르는 것이다.

이제 `Users`에서 민지를 열면 `Details` 탭에 "지역" 칸이 생겨 있다. `KR-47`을 넣고 저장한다. 이 값이 토큰에 실려 앱까지 가는 길은 [9장](/study/keycloak/09-client-scope-mapper)에서 이어서 놓는다.

::: details 같은 선언을 Admin API로 하기
프로필은 Realm에 하나뿐이고 통째로 바꾸므로, 읽어서 `region`을 더한 다음 되돌려 보낸다.

```bash
KC=http://localhost:8180/admin/realms/saessak
curl -s $KC/users/profile -H "Authorization: Bearer $TOKEN" > profile.json
python3 - <<'PY'
import json
profile = json.load(open("profile.json"))
profile["attributes"].append({
    "name": "region",
    "displayName": "지역",
    "permissions": {"view": ["admin", "user"], "edit": ["admin"]},
    "validations": {"pattern": {"pattern": "^KR-[0-9]{2}$",
                                "error-message": "KR-47처럼 적는다"}},
})
json.dump(profile, open("profile.json", "w"))
PY
curl -i -X PUT $KC/users/profile -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d @profile.json
```
:::

### 속성 하나를 바꿨는데 이메일이 사라진다

사용자가 수백 명이면 콘솔 대신 Admin API로 값을 넣게 되는데, 여기서 큰 사고가 나기 쉽다. 준호의 지역만 바꾸려고 다음과 같이 보냈다고 하자.

```http
PUT /admin/realms/saessak/users/4d39bd55-9f43-40ba-ac75-0fb0404da364 HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/json

{"attributes": {"region": ["KR-44"]}}

HTTP/1.1 204 No Content
```

성공했다는 답이 왔고, 지역도 제대로 바뀌었다. 그런데 준호를 다시 읽어 보면 `email`, `firstName`, `lastName`이 모두 사라졌다.

::: warning attributes를 보낼 때는 사용자 전체를 보낸다
`PUT /admin/realms/{realm}/users/{id}`의 본문에 `attributes`가 있으면 Keycloak은 그것을 이 사용자의 속성 전부로 받아들인다. 이메일과 이름도 사용자 프로필에 든 속성이라, 함께 보내지 않으면 지우라는 뜻이 된다. 응답은 204이므로 알아채기도 어렵다. 24.0.4부터 [이렇게 정해져 있다](https://www.keycloak.org/docs/latest/upgrading/index.html#partial-update-to-user-attributes-when-updating-users-through-the-admin-user-api-is-no-longer-supported).

그러니 먼저 `GET`으로 읽고, 고칠 값만 바꾼 다음, 전체를 `PUT`으로 되돌려 보낸다. `{"enabled": false}`처럼 `attributes`가 없는 본문에서는 나머지가 그대로 남는다. 5장에서 클라이언트에 `attributes`만 보냈을 때는 빠진 값이 남았지만, 사용자는 이렇게 다르다.
:::

관리 콘솔에서는 이런 일이 없다. 화면에 채워진 값을 언제나 모두 담아 보내기 때문이다. Keycloak에 들어 있는 관리 명령 `kcadm.sh`도 `-s`로 준 값만 바꾼 뒤 전체를 되돌려 보내는 일을 대신해 준다. 컨테이너 안에서 돌리므로 주소는 8080으로 적는다.

```bash
kc() { docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }
kc config credentials --server http://localhost:8080 --realm master \
  --user admin --password admin

ID=$(kc get users -r saessak -q username=junho -q exact=true \
  --fields id --format csv --noquotes)
kc update users/$ID -r saessak -s 'attributes.region=["KR-44"]'
```

이메일과 이름을 잃은 준호는 다음에 로그인할 때 앱으로 가지 못하고 이런 화면을 만난다.

![이메일, 이름, 성이 비어 있으니 채우라고 하는 계정 정보 업데이트 화면](/images/study-keycloak/07-profile-missing-light.png)
![이메일, 이름, 성이 비어 있으니 채우라고 하는 계정 정보 업데이트 화면](/images/study-keycloak/07-profile-missing-dark.png)

세 칸은 사용자 프로필에서 꼭 있어야 하는 값으로 정해져 있다. 그래서 비어 있으면 Keycloak이 로그인을 마치기 전에 먼저 채우게 한다. 아이디만 넣어 급히 만든 사용자도 첫 로그인에서 같은 화면을 본다. 맨 아래의 지역은 준호에게 보이기만 하고 고쳐지지 않는다. 앞에서 고칠 권한을 관리자에게만 주었기 때문이다. 직접 지워 보았다면 이 화면에서 다시 채워 둔다. 뒤의 장에서도 준호로 로그인한다.

## 2. 비밀번호는 어떻게 저장되나

`Users`에서 민지를 열어 아무리 뒤져도 비밀번호는 나오지 않는다. 관리자의 권한이 모자라서가 아니다. Keycloak도 민지의 비밀번호를 모른다. 그런데 어떻게 맞는지 확인할 수 있을까?

비밀번호를 그대로 적어 두면 DB의 백업 하나가 새는 순간 모든 회원의 비밀번호가 드러난다. 같은 비밀번호를 쓰는 다른 서비스까지 위험해진다. 그래서 비밀번호로 계산해 낸 값만 적어 둔다. 이 계산은 한 방향으로만 된다. 같은 비밀번호를 넣으면 언제나 같은 값이 나오지만, 나온 값을 보고 비밀번호를 거꾸로 알아낼 수는 없다. 이렇게 얻은 값을 **해시**(hash)라고 한다. 로그인할 때는 입력한 비밀번호로 같은 계산을 해서 저장된 값과 같은지만 본다.

해시를 훔친 사람에게도 길은 하나 남는다. 거꾸로 풀 수 없다면 앞에서부터 짐작하는 것이다. 흔히 쓰는 비밀번호를 하나씩 넣어 계산해 보고, 훔친 값과 같은 것이 나오면 맞힌 것이다. Keycloak은 이 짐작을 두 가지로 어렵게 만든다.

### 소금: 한 사람씩 따로 짐작하게

실습 Realm에서 민지와 준호의 비밀번호는 둘 다 `1234`다. 비밀번호만 넣고 계산한다면 두 사람의 해시도 똑같을 것이다. 그러면 한 사람의 것을 알아낸 순간 같은 값을 가진 모두의 비밀번호를 알게 된다. 흔한 비밀번호의 해시를 미리 계산해 둔 표가 있으면 짐작할 필요도 없이 찾아보기만 하면 된다.

그래서 비밀번호를 정할 때마다 무작위 값을 하나 새로 만들어 함께 넣고 계산한다. 이 값을 **소금**(salt)이라고 부른다. 실제로 어떻게 저장되는지 DB를 들여다보자. 소금과 해시는 앞 여덟 글자만 꺼냈다.

```bash
docker compose exec db psql -U keycloak keycloak -c "
  select u.username,
         c.credential_data::json->>'algorithm'  as algorithm,
         left(c.secret_data::json->>'salt', 8)  as salt,
         left(c.secret_data::json->>'value', 8) as hash
    from credential c join user_entity u on u.id = c.user_id
   where c.type = 'password' and u.username in ('minji', 'junho')"
```

```text
 username | algorithm |   salt   |   hash
----------+-----------+----------+----------
 junho    | argon2    | RYYLFRre | /uLPqTfE
 minji    | argon2    | sn6knMe3 | wKAHnSgJ
```

비밀번호는 같은데 소금이 달라서 해시가 전혀 닮지 않았다. 소금은 비밀이 아니다. 로그인할 때 같은 계산을 다시 해야 하므로 해시 곁에 그대로 적어 둔다. 그래도 미리 만들어 둔 표는 쓸모가 없어지고, 훔친 사람은 회원 한 명 한 명을 처음부터 다시 짐작해야 한다.

### 느린 계산: 한 번 짐작하는 값을 비싸게

한 사람만 노린다면 소금이 있어도 짐작은 계속할 수 있다. 남은 방법은 계산 한 번에 드는 값을 올리는 것이다. 파일이 깨졌는지 확인할 때 쓰는 SHA-256 같은 해시는 빠를수록 좋지만, 비밀번호에 쓰는 해시는 일부러 느리게 만든다.

얼마나 다를까? 글을 쓰는 컴퓨터의 코어 하나로 재 보니 SHA-256은 1초에 870만 번쯤, Keycloak이 쓰는 Argon2는 40번쯤 계산했다. 흔한 비밀번호 100만 개를 넣어 보는 데 SHA-256이면 0.1초, Argon2면 7시간이 걸리는 셈이다. 정작 민지는 로그인할 때 한 번만 계산하면 되니 0.03초 늦어진 것을 느끼지 못한다.

Argon2는 시간과 함께 메모리도 쓰게 한다. 짐작하는 쪽은 그래픽 카드로 수천 개를 한꺼번에 계산하려 한다. 그래픽 카드에는 작은 계산 장치가 아주 많지만, 그 수만큼 나눠 쓰기에는 메모리가 모자란다. 기본 설정의 Argon2는 계산 하나에 [메모리 7MB](https://www.keycloak.org/docs/latest/release_notes/index.html#argon2-password-hashing)를 차지하므로 한꺼번에 돌릴 수 있는 수가 크게 줄어든다.

![비밀번호를 정할 때 소금과 함께 느린 계산을 거쳐 저장하고, 로그인할 때 같은 계산을 해서 견주는 모습](/images/study-keycloak/07-password-hash-light.png)
![비밀번호를 정할 때 소금과 함께 느린 계산을 거쳐 저장하고, 로그인할 때 같은 계산을 해서 견주는 모습](/images/study-keycloak/07-password-hash-dark.png)

얼마나 느리게 계산했는지도 해시와 함께 적혀 있다. `GET /admin/realms/saessak/users/{id}/credentials`로 민지의 것을 꺼내면 이렇게 나온다. `credentialData`는 문자열로 오는데 읽기 쉽게 풀었다.

```json
{
  "type": "password",
  "credentialData": {
    "algorithm": "argon2",
    "hashIterations": 5,
    "additionalParameters": {
      "memory": ["7168"], "parallelism": ["1"],
      "type": ["id"], "version": ["1.3"], "hashLength": ["32"]
    }
  }
}
```

메모리 7,168KiB를 다섯 번 훑으며 계산했다는 뜻이다. 25.0부터 이것이 기본값이고, 그 전에는 PBKDF2라는 방식을 썼다. 소금과 해시는 관리자에게도 돌려주지 않아서 이 응답에는 없다.

느린 계산은 서버에게도 짐이다. 공식 문서는 비밀번호로 로그인하는 사람이 초당 15명 늘 때마다 [vCPU를 하나씩](https://www.keycloak.org/high-availability/single-cluster/concepts-memory-and-cpu-sizing) 잡으라고 한다. 앞에서 잰 40번보다 적은 것은 잰 기계가 다르고, 로그인에는 해시 말고도 할 일이 있기 때문이다. 이 셈은 [26장](/study/keycloak/26-database-performance)에서 다시 한다. 그리고 아무리 느린 계산도 `1234`를 지켜 주지는 못한다. 훔친 사람이 맨 먼저 넣어 볼 값이기 때문이다. 약한 비밀번호를 처음부터 받지 않는 일은 [15장](/study/keycloak/15-password-policy)의 몫이다.

## 3. 해시를 바꾸거나 옛 회원을 옮겨 올 때

### 다음 로그인 때 다시 계산한다

컴퓨터는 해마다 빨라지므로 해시를 만드는 방식도 언젠가는 바꿔야 한다. 그런데 저장된 해시를 한꺼번에 새 방식으로 바꿀 수는 없다. 다시 계산하려면 원래 비밀번호가 있어야 하는데 Keycloak은 그것을 모른다. 비밀번호를 손에 쥐는 순간은 사용자가 로그인하려고 직접 입력할 때뿐이다.

Keycloak은 그 순간을 쓴다. 우선 자격 증명에 적힌 옛 방식으로 비밀번호를 확인한다. 맞으면 방금 입력받은 비밀번호를 지금의 방식으로 다시 계산해 바꿔 저장한다. 관리자가 할 일은 `Authentication`의 `Policies` 탭에 있는 `Password policy`에서 `Hashing Algorithm`을 정하는 것뿐이다. 실습에서 이 값을 `pbkdf2-sha512`로 바꾸자 세 사람의 해시는 그대로였고, 민지가 한 번 로그인하자 민지의 것만 바뀌었다. 정책을 지우고 다시 로그인하자 Argon2로 돌아왔다.

Argon2를 정책에 적을 때의 이름은 `argon2`다. 알고리즘의 정식 이름인 `argon2id`를 넣으면 `Password hashing provider not found`라며 거절된다.

이 방식에는 끝이 없다는 것도 알아 두어야 한다. 몇 년째 로그인하지 않은 사람은 몇 년째 옛 해시로 남는다. 비밀번호를 바꾸라고 시켜 두는 것으로는 풀리지 않는다. 그 일도 로그인해야 시작되기 때문이다. 기한을 두고 끝내야 한다면 남은 사람의 비밀번호를 사용자 상세의 `Credentials` 탭에서 지운다. 돌아온 사람은 5절의 비밀번호 찾기로 새 비밀번호를 정하면 된다.

### 해시째로 옮겨 오기

같은 원리로 다른 시스템의 회원도 데려올 수 있다. 새싹농장이 Keycloak을 쓰기 전에 직접 만든 회원 DB가 있었고, 비밀번호는 PBKDF2-SHA256으로 저장해 두었다고 하자. Keycloak도 아는 방식이므로 해시와 소금을 그대로 담아 사용자를 만들면 된다.

```http
POST /admin/realms/saessak/users HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/json

{
  "username": "member-1001",
  "enabled": true,
  "email": "member-1001@saessak.example",
  "firstName": "회원",
  "lastName": "옛",
  "credentials": [{
    "type": "password",
    "credentialData": "{\"algorithm\": \"pbkdf2-sha256\", \"hashIterations\": 27500}",
    "secretData": "{\"value\": \"BwJXS1fE…\", \"salt\": \"CQENM1lH…\"}"
  }]
}
```

`hashIterations`에는 옛 시스템이 쓰던 반복 횟수를, `value`와 `salt`에는 해시와 소금을 Base64로 적는다. 201이 온 뒤 이 회원으로 쓰던 비밀번호를 넣자 그대로 로그인됐고, 직후에 다시 보니 해시는 Argon2로 바뀌어 있었다. 회원은 무엇이 달라졌는지 눈치채지 못한다.

![옛 해시로 비밀번호를 확인한 다음, 같은 비밀번호를 Argon2로 다시 계산해 바꿔 저장하는 순서](/images/study-keycloak/07-rehash-light.png)
![옛 해시로 비밀번호를 확인한 다음, 같은 비밀번호를 Argon2로 다시 계산해 바꿔 저장하는 순서](/images/study-keycloak/07-rehash-dark.png)

4번까지가 옛 방식이고 5번부터가 새 방식이다. 이렇게 데려올 수 있는 것은 Keycloak이 계산할 줄 아는 네 가지, `argon2`, `pbkdf2-sha512`, `pbkdf2-sha256`, `pbkdf2`(SHA-1)로 만든 해시뿐이다.

::: warning bcrypt 해시는 들어가지만 통하지 않는다
많이 쓰이는 bcrypt는 이 넷에 없다. 그런데 `algorithm`에 `bcrypt`라고 적어 보내도 Keycloak은 201로 받아 준다. 문제는 회원이 로그인할 때 드러난다. 맞는 비밀번호를 넣어도 "잘못된 사용자 이름 또는 비밀번호입니다."가 나오고, 기본 설정의 서버 로그에도 비밀번호가 틀렸다고만 남는다.

수만 명을 옮긴 뒤에 알게 되면 늦다. 한 명을 먼저 옮겨 로그인까지 해 보고 나머지를 옮긴다.
:::

회원의 비밀번호가 bcrypt로 저장돼 있다면 둘 가운데 하나를 고른다.

첫 번째는 bcrypt를 확인하는 코드를 Keycloak에 끼워 넣는 것이다. 해시를 다루는 자리(`PasswordHashProvider`)에 `bcrypt`라는 이름의 확장을 올리면, 위의 그림에서 4번이 그 코드를 부르고 5번부터는 똑같이 흘러간다. 회원에게는 아무 일도 시키지 않아도 된다. 그 대신 모두가 한 번씩 로그인할 때까지 확장을 빼면 안 된다. 확장을 만들어 올리는 법은 [20장](/study/keycloak/20-spi)에 있다.

두 번째는 해시를 버리는 것이다. 비밀번호 없이 사용자만 만들고, 새 비밀번호를 정하라는 메일을 보낸다. 코드가 필요 없는 대신 모든 회원이 메일을 열어야 한다. 메일을 보내는 법은 5절에 있다.

첫 번째 길을 골랐다면 옮겨지지 않은 회원이 얼마나 남았는지 DB에서 세어 가며 지켜본다.

```sql
select credential_data::json->>'algorithm' as algorithm, count(*)
  from credential
 where type = 'password'
 group by 1;
```

여기까지는 회원을 한 번에 모두 옮기는 이야기다. 옛 회원 DB를 당분간 함께 써야 해서 로그인하는 사람부터 하나씩 옮기고 싶다면 [22장](/study/keycloak/22-custom-user-storage)의 방법을 쓴다.

## 4. 한 사람이 자격 증명을 여럿 가질 때

소라가 OTP를 등록하면 DB의 `credential` 테이블에는 소라의 행이 하나 더 생긴다. 비밀번호를 대신하는 것이 아니라 곁에 하나가 더 붙는 것이다. 비밀번호는 한 사람에 하나지만 OTP와 Passkey는 휴대폰에 하나, 태블릿에 하나처럼 여럿일 수 있다. 등록할 때 "소라 휴대폰"처럼 이름을 붙여 두면 나중에 가려내기 쉽다.

종류마다 저장되는 것이 다르고, 그래서 DB가 새었을 때 벌어지는 일도 다르다.

| 자격 증명 | DB에 저장되는 것 | 새어 나가면 |
|---|---|---|
| 비밀번호 | 소금과 해시 | 하나씩 짐작해야 한다 |
| OTP | 휴대폰과 나눠 가진 비밀 값 | 번호를 만들어 낼 수 있다 |
| Passkey | 공개 키 | 로그인에 쓸 수 없다 |
| 복구 코드 | 해시 | 무작위 12자라 짐작하기 어렵다 |

눈여겨볼 줄은 OTP다. 서버도 휴대폰과 똑같은 번호를 계산해 내야 하므로, 비밀 값을 해시로 바꿀 수 없다. 실습 DB에서 꺼낸 소라의 값으로 번호를 만들어 넣었더니 그대로 로그인됐다. DB의 백업을 비밀번호 목록만큼 엄하게 지켜야 하는 까닭이 여기에 있다([28장](/study/keycloak/28-backup-restore)). Passkey는 반대다. 개인 키는 민지의 기기에 있고 Keycloak은 공개 키만 갖고 있어서, DB를 통째로 가져가도 로그인할 수 없다.

두 번째 확인 수단을 여럿 가진 사람에게는 순서가 앞선 것부터 보여 주고, 본인이 화면에서 다른 것으로 바꿀 수 있게 한다. 순서는 사용자 상세의 `Credentials` 탭에서 줄을 끌어 옮겨 정한다. 등록하는 화면과 로그인할 때 쓰이는 모습은 [16장](/study/keycloak/16-mfa-passkey)에서 다룬다.

## 5. 사용자에게 시키기: 필수 작업과 메일

준호가 비밀번호를 잊었다며 연락해 왔다. 관리자는 `Users`에서 준호를 열고 `Credentials` 탭의 `Reset password`로 새 비밀번호를 정해 줄 수 있다. 그런데 그러면 관리자가 준호의 비밀번호를 알게 된다. 그래서 이 창에는 `Temporary`라는 스위치가 처음부터 켜져 있다. 관리자가 정한 것은 임시 비밀번호가 되고, 준호가 그것으로 로그인하면 앱으로 돌아가기 전에 이 화면이 나온다.

![임시 비밀번호로 로그인한 준호에게 새 비밀번호를 정하라고 하는 화면](/images/study-keycloak/07-temp-password-light.png)
![임시 비밀번호로 로그인한 준호에게 새 비밀번호를 정하라고 하는 화면](/images/study-keycloak/07-temp-password-dark.png)

준호가 새 비밀번호를 정해야 로그인이 끝나고, 이제 그 비밀번호는 준호만 안다. 스위치가 한 일은 준호에게 `UPDATE_PASSWORD`라는 표시를 달아 둔 것이다. 이렇게 로그인을 마치기 전에 사용자가 직접 해야 하는 일이 [3장](/study/keycloak/03-core-concepts)에서 이름만 본 **필수 작업**(Required Action)이다. 1절에서 준호가 만난 계정 정보 화면도 필수 작업의 하나다.

화면이 없는 곳에서는 이 단계를 넘길 수 없다. 필수 작업이 남은 사용자의 비밀번호로 앱이 직접 토큰을 요청하면 400과 함께 `Account is not fully set up`이 돌아온다. [6장](/study/keycloak/06-service-account)에서 소라의 계정을 빌린 배치가 받은 답이 이것이다.

### 거는 네 가지 방법

임시 비밀번호는 필수 작업이 걸리는 여러 길 가운데 하나다. 누가 거느냐에 따라 길은 넷으로 나뉜다.

![필수 작업이 비밀번호 확인과 앱 사이에 끼어들고, 네 가지 길로 걸리는 모습](/images/study-keycloak/07-required-actions-light.png)
![필수 작업이 비밀번호 확인과 앱 사이에 끼어들고, 네 가지 길로 걸리는 모습](/images/study-keycloak/07-required-actions-dark.png)

관리자가 한 사람에게만 시킬 일이라면 그 사용자의 `Details` 탭에 있는 `Required user actions`에서 고른다. 다음 로그인에서 묻고, 마치면 표시가 지워진다.

앞으로 만들 사용자 모두에게 시키려면 `Authentication`의 `Required actions` 탭에서 그 작업의 `Set as default action`을 켠다. 이름 그대로 새 사용자에게 기본으로 다는 것이라, 이미 있던 사용자에게는 아무 일도 생기지 않는다. 실습에서 OTP 등록을 기본으로 켜자 새로 만든 사용자에게만 달리고 준호는 그대로였다. 모두에게 OTP를 강제하는 자리는 여기가 아니라 [14장](/study/keycloak/14-auth-flow)의 인증 흐름이다.

앱이 부를 수도 있다. 새싹농장 웹에 "비밀번호 바꾸기" 메뉴를 만든다면, 입력 화면을 직접 만들지 말고 로그인 주소에 `kc_action=UPDATE_PASSWORD`를 붙여 Keycloak으로 보낸다. 민지가 일을 마치거나 취소하면 `kc_action_status=success`나 `cancelled`가 붙은 주소로 돌아온다. 주소창에 실려 오는 값이라 [사용자가 고칠 수 있으므로](https://www.keycloak.org/docs/latest/server_admin/index.html#con-aia_server_administration_guide), 화면에 안내를 띄우는 데까지만 쓴다.

마지막은 Keycloak이 스스로 거는 경우다. 1절처럼 꼭 있어야 할 정보가 비어 있으면 아무도 시키지 않아도 채우라는 화면이 끼어든다.

### 로그인을 기다리지 않고 메일로

임시 비밀번호를 전화로 불러 주는 것보다 나은 방법이 있다. 같은 `Credentials` 탭에서 `Credential Reset`을 누르고 시킬 작업을 골라 메일을 보내는 것이다. 준호는 메일의 링크를 열어 곧바로 새 비밀번호를 정하고, 관리자는 끝까지 아무 비밀번호도 모른다. 새로 온 작업자를 맞이할 때나 3절처럼 해시를 버리고 옮긴 회원에게도 이 메일을 쓴다. 링크는 12시간 동안, 한 번만 통한다.

API로는 작업의 이름을 담아 보낸다.

```bash
curl -i -X PUT "http://localhost:8180/admin/realms/saessak/users/$ID/execute-actions-email" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '["UPDATE_PASSWORD"]'
```

### 고를 수 있는 작업

새 Realm에는 열네 가지가 들어 있다. 여럿이 걸리면 표의 위에서부터 차례로 묻는다.

| 이름 | 시키는 일 |
|---|---|
| `TERMS_AND_CONDITIONS` | 약관에 동의한다 (꺼져 있다) |
| `UPDATE_PROFILE` | 이름, 이메일 같은 정보를 다시 적는다 |
| `VERIFY_EMAIL` | 메일의 링크를 열어 주소를 확인한다 |
| `CONFIGURE_TOTP` | OTP를 등록한다 |
| `UPDATE_PASSWORD` | 새 비밀번호를 정한다 |
| `delete_account` | 자기 계정을 지운다 (꺼져 있다) |
| `UPDATE_EMAIL` | 이메일 주소를 바꾼다 (꺼져 있다) |
| `webauthn-register` | 두 번째 확인용 보안 키를 등록한다 |
| `webauthn-register-passwordless` | 비밀번호를 대신할 Passkey를 등록한다 |
| `VERIFY_PROFILE` | 빠진 정보가 있으면 채운다 |
| `delete_credential` | 등록한 OTP나 Passkey를 지운다 |
| `idp_link` | 바깥 계정을 내 계정에 잇는다 |
| `CONFIGURE_RECOVERY_AUTHN_CODES` | 복구 코드를 만든다 |
| `update_user_locale` | 고른 언어를 저장한다 (화면은 없다) |

콘솔에는 `Update Password`처럼 풀어 쓴 이름으로 나오고, API와 `kc_action`에는 표의 이름을 쓴다. OTP와 비밀번호가 메일 확인보다 뒤에 있는 것은 [26.7부터](https://www.keycloak.org/docs/latest/upgrading/index.html#verify-email-required-before-credentials-setup-during-user-self-registration)다. 메일 주소가 본인 것인지 먼저 확인한 다음 자격 증명을 만들게 하려는 순서다.

::: warning 이름을 틀리면 조용히 버려진다
사용자를 고치는 API로 필수 작업을 걸 때는 이름을 한 글자도 틀리면 안 된다. `requiredActions`에 `CONFIGURE_WEBAUTHN`이라고 적어 보내자 204가 왔지만, 다시 읽어 보니 목록은 비어 있었다. 그런 작업은 없기 때문이다. 관리자는 보안 키를 강제했다고 믿고, 사용자는 비밀번호만으로 계속 로그인한다.

표에서 꺼져 있는 작업을 걸어도 비슷하다. 이번에는 목록에 남기까지 하지만 로그인할 때 묻지 않는다. 그러니 걸고 나면 사용자를 다시 읽어 보고, 한 번은 직접 로그인해 본다. 메일로 시키는 API는 없는 이름에 400으로 답해 준다.
:::

### 스스로 가입하고 스스로 되찾기

지금까지는 관리자가 계정을 만들고 고쳤다. 회원을 받는 서비스라면 가입과 비밀번호 찾기를 사용자에게 맡겨야 한다. 둘 다 `Realm settings`의 `Login` 탭에 있고 처음에는 꺼져 있다.

`User registration`을 켜면 로그인 화면 아래에 가입 링크가 생긴다. 이것만 켜면 남의 이메일을 적어도 곧바로 가입된다. 실습에서도 확인하지 않은 이메일로 만든 계정이 그대로 앱까지 들어갔다. 그래서 `Verify email`을 함께 켠다. 그러면 가입 화면에서 비밀번호 칸이 사라진다. 가입한 사람에게 `VERIFY_EMAIL`과 `UPDATE_PASSWORD`가 함께 걸려서, 메일의 링크를 연 사람만 비밀번호를 정할 수 있다. 이렇게 들어온 사람은 모두가 받는 기본 역할만 갖고 시작한다. 농장주인지 작업자인지는 8장의 역할과 그룹으로 정한다.

가입을 열면 계정을 마구 만드는 프로그램도 들어온다. `registration` 흐름을 복사해 [reCAPTCHA](https://www.keycloak.org/docs/latest/server_admin/index.html#proc-enabling-recaptcha_server_administration_guide)를 `Required`로 바꾸면 걸러 낼 수 있다. 흐름을 복사하고 묶는 법은 [14장](/study/keycloak/14-auth-flow) 4절에 있다. 구글에서 받은 키가 있어야 해서 여기서는 돌려 보지 않았다.

`Forgot password`를 켜면 로그인 화면에 "비밀번호를 잊으셨나요?"가 나온다. 민지가 아이디를 넣고 기다리면 메일이 온다. 실습 환경에서는 `http://localhost:8025`에서 열어 볼 수 있다.

```text
보낸 사람: 새싹농장 <no-reply@saessak.example>
제목: 비밀번호 재설정

누군가 귀하의 새싹농장 계정 자격 증명 변경을 요청했습니다. 본인이 맞다면 아래 링크를 클릭하여 재설정하세요.

자격 증명 재설정 링크

이 링크는 5 분 이내에 만료됩니다.

자격 증명을 재설정하고 싶지 않다면 이 메시지를 무시하세요. 아무것도 변경되지 않습니다.
```

링크를 열면 앞에서 본 것과 같은 새 비밀번호 화면이 나온다. 관리자가 보낸 링크와 달리 5분이면 만료되고, 한 번 쓴 링크를 다시 열면 만료됐다는 안내만 나온다. 링크가 살아 있는 시간은 `Realm settings`의 `Tokens` 탭에 있는 `Action tokens`에서 바꾼다.

OTP를 등록한 사람에게는 한 가지를 더 시킨다. 소라의 링크를 열자 쓰던 번호는 묻지 않고 새 OTP와 새 비밀번호를 차례로 정하게 했다. 휴대폰까지 잃어버린 사람에게는 고마운 일이지만, 소라의 메일함에 들어온 사람도 똑같이 할 수 있다. OTP가 메일함보다 단단한 벽이어야 한다면, 메일의 링크로는 비밀번호만 바꾸게 하고 로그인할 때 쓰던 번호를 그대로 물어야 한다. 그렇게 고치는 법은 14장 3절에 있다.

"메일이 안 온다"는 문의가 들어왔을 때 로그인 화면은 도움이 되지 않는다. Keycloak은 없는 아이디를 넣어도, 메일 서버가 죽어 있어도 "이메일을 통해 추가 지침을 곧 받게 됩니다."라고만 답한다. 화면에서 답이 갈리면 남이 아이디를 하나씩 넣어 보며 누가 회원인지 알아낼 수 있으므로 [일부러 같은 답을 주는 것](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/authentication/authenticators/resetcred/ResetCredentialEmail.java)이다. 그 대신 서버 로그에는 까닭이 남는다. `RESET_PASSWORD_ERROR`가 든 줄을 찾아 `error`의 값을 본다.

| 로그의 `error` | 무슨 일인가 |
|---|---|
| `user_not_found` | 없는 아이디를 넣었다 |
| `email_send_failed` | 메일을 보내지 못했다 |
| `slow_down` | 30초가 지나기 전에 또 눌렀다 |

`email_send_failed`라면 `Realm settings`의 `Email` 탭에 적은 메일 서버부터 확인한다. `slow_down`은 26.8.3부터 같은 사람에게 [30초에 한 통만](https://www.keycloak.org/docs/latest/upgrading/index.html#reset-password-emails-have-a-cooldown) 보내기 때문에 생긴다. 먼저 간 메일의 링크는 그대로 살아 있다.

## 6. 계정 콘솔: 사용자가 스스로 하는 일

비밀번호를 잊었을 때가 아니라도 사용자가 자기 계정을 돌볼 일은 많다. Keycloak은 이런 일을 하는 화면을 Realm마다 하나씩 준비해 둔다. `http://localhost:8180/realms/saessak/account`를 열고 민지로 로그인하면 계정 콘솔이 나온다.

![이름과 이메일은 고칠 수 있고 사용자 이름과 지역은 회색으로 잠겨 있는 민지의 계정 콘솔](/images/study-keycloak/07-account-console-light.png)
![이름과 이메일은 고칠 수 있고 사용자 이름과 지역은 회색으로 잠겨 있는 민지의 계정 콘솔](/images/study-keycloak/07-account-console-dark.png)

"개인 정보"에서는 1절의 사용자 프로필이 그대로 화면이 된다. 이름과 이메일은 고칠 수 있고, 관리자만 고치게 한 지역은 회색으로 잠겨 있다. 화면에서만 막은 것이 아니다. 민지의 토큰으로 계정 API를 직접 불러 지역을 바꾸려 해도 400과 `error-user-attribute-read-only`가 돌아온다.

"계정 보안"에는 두 가지가 있다. "로그인"에서는 비밀번호를 바꾸고 OTP나 Passkey를 등록하거나 지운다. 비밀번호는 지울 수 없고 바꿀 수만 있다. "기기 활동"에서는 지금 로그인돼 있는 기기를 보고, 모르는 기기가 있으면 끊는다. "애플리케이션"에는 민지가 쓰는 앱과 그 앱에 허락한 것이 나오고, 허락은 여기서 거둘 수 있다.

비밀번호를 바꾸는 단추를 누르면 계정 콘솔 안에서 바로 바뀌지 않고 로그인 화면으로 잠시 다녀온다. 5절에서 본 `kc_action=UPDATE_PASSWORD`를 계정 콘솔도 똑같이 쓰는 것이다. 덕분에 비밀번호를 입력받는 곳은 Keycloak의 로그인 화면 하나로 모인다. 계정 콘솔이 어떤 클라이언트로 도는지는 [5장](/study/keycloak/05-clients)에 있다.

::: tip 핵심 정리
- 사용자 프로필에 선언하지 않은 속성은 성공 응답이 와도 버려진다. 선언할 때 누가 보고 누가 고칠지 함께 정한다.
- Admin API로 `attributes`를 고칠 때는 사용자를 읽어서 전체를 되돌려 보낸다. 일부만 보내면 이메일과 이름이 지워진다.
- 비밀번호는 소금을 섞어 일부러 느리게 계산한 해시로 저장된다. 26.8의 기본은 Argon2다.
- 해시는 사용자가 로그인할 때 지금의 방식으로 바뀐다. PBKDF2로 저장된 옛 회원은 해시째로 옮길 수 있고, bcrypt는 확장을 끼우거나 비밀번호를 다시 정하게 한다.
- 필수 작업은 비밀번호 확인과 앱 사이에 끼어든다. 이름이 틀려도 204가 오므로, 걸고 나면 다시 읽고 직접 로그인해 확인한다.
:::

::: details 확인 문제
1. 회원 500명의 지역을 한꺼번에 넣는 스크립트를 돌렸다. 모든 요청이 204였는데, 다음 날 아침부터 "로그인했더니 이메일을 다시 적으라고 한다"는 문의가 쏟아졌다. 스크립트의 어디를 고쳐야 하는가?
2. 직접 만든 회원 DB에서 3만 명을 옮기려고 한다. 비밀번호는 bcrypt로 저장돼 있다. 시험 삼아 한 명을 해시째로 만들어 보니 201이 왔다. 나머지를 옮겨도 되는가?
3. 보안 담당자가 "모든 직원에게 OTP를 강제하자"며 `Configure OTP`의 `Set as default action`을 켰다. 다음 주에 확인해 보니 등록한 사람이 거의 없다. 왜 그런가?

**답 가이드**
1. 본문에 `attributes`만 담아 `PUT`을 보냈을 가능성이 크다. `attributes`가 있으면 함께 보내지 않은 이메일과 이름은 지워진다. 사용자를 `GET`으로 읽어 지역만 바꾼 다음 전체를 되돌려 보내게 고친다. 지워진 값은 백업이나 앱의 DB에서 찾아 되돌린다.
2. 아직 안 된다. 201은 해시를 받아 두었다는 뜻일 뿐이고, Keycloak은 bcrypt를 계산할 줄 모른다. 그 한 명으로 로그인해 보면 틀린 비밀번호라고 나온다. bcrypt를 확인하는 확장을 올리거나, 해시를 버리고 `UPDATE_PASSWORD` 메일을 보내는 길 가운데 하나를 고른다.
3. 기본 작업은 켠 뒤에 만든 사용자에게만 달린다. 이미 있던 직원에게는 아무 일도 생기지 않았다. 한 사람씩 필수 작업을 달아 등록을 권할 수는 있지만, 빠짐없이 강제하려면 14장과 16장의 인증 흐름을 고쳐야 한다.
:::

## 다음 챕터

[8장](/study/keycloak/08-roles-groups)에서는 이 사용자들에게 권한을 준다. 역할과 그룹을 어떻게 나누고, 한 사람이 실제로 가진 권한을 어떻게 계산하는지 살펴본다.
