---
title: "계정과 인증 설정"
description: "/etc/passwd와 /etc/shadow를 칸마다 읽고 비밀번호 정책, su와 sudo, PAM의 계정 잠금을 설정 파일로 따라간다. UID 0이 둘이거나 비밀번호가 빈 계정을 찾아 고치는 점검까지 한다."
date: 2026-12-22
tags: [정보보안기사, 시스템 보안, 유닉스, 계정, shadow, PAM, sudo]
prev: /study/infosec-engineer/32-unix-permissions
next: /study/infosec-engineer/34-unix-services
---

# 계정과 인증 설정

::: info 학습 목표
- `/etc/passwd`, `/etc/shadow`, `/etc/group`의 한 줄을 칸마다 읽을 수 있다.
- 비밀번호의 사용 기간, 모양, 재사용을 정하는 파일을 구분하고 점검 기준에 맞게 고칠 수 있다.
- su와 sudo의 차이를 설명하고, `/etc/sudoers` 한 줄이 누구에게 무엇을 허락하는지 읽을 수 있다.
- PAM 설정을 위에서 아래로 따라가며 로그인이 될지 거절될지 판단할 수 있다.
- 계정 목록에서 위험한 계정을 찾아 근거와 조치를 쓸 수 있다.
:::

::: tip 시작하기 전에
[32장](/study/infosec-engineer/32-unix-permissions)의 권한과 유효 사용자 ID를 이어서 쓴다. 비밀번호를 해시로 저장하는 까닭과 솔트는 [14장](/study/infosec-engineer/14-keys-and-random)에 있다.
:::

웹 서버 `web`에 로그인해서 일하는 사람은 소라와 준호 둘뿐이다. 그런데 소라가 계정 파일의 끝을 열어 보니 셸을 쓸 수 있는 계정이 여섯이나 됐다.

```text
# tail -6 /etc/passwd
junho:x:1000:1000::/home/junho:/bin/bash
sora:x:1001:1001:Sora:/home/sora:/bin/bash
picker:x:1008:1008::/home/picker:/bin/bash
kiosk:x:1009:1009::/home/kiosk:/bin/bash
sysmon:x:0:0::/root:/bin/bash
cam01:x:1000:1000::/home/cam01:/bin/bash
```

나머지 넷 가운데 하나는 비밀번호 없이 들어올 수 있고, 하나는 이름만 다를 뿐 root다. 지금은 콜론으로 이어진 글자들로 보이겠지만, 칸의 뜻을 알고 나면 어느 줄이 왜 위험한지 바로 짚을 수 있다. 그래서 계정이 어디에 어떻게 적히는지부터 읽는다. 이어서 비밀번호에 조건을 거는 파일, 필요할 때만 root의 권한을 얻는 방법, 로그인할 때마다 차례로 돌아가는 검사를 보고, 마지막 절에서 이 여섯 줄로 돌아와 넷을 정리한다.

실기를 준비한다면 힘을 실을 장이다. 살펴본 실기 서른두 회차에서 이 장의 내용으로 열네 문항이 나왔다. 칸의 이름, 해시의 번호, PAM의 네 종류, 운영체제마다 다른 설정 파일을 되풀이해서 물었다.

출력은 32장과 마찬가지로 록키 리눅스 9에서 돌린 것이고, 지어낸 것은 예시라고 적었다.

## 1. passwd, shadow, group 읽기

계정 하나는 `/etc/passwd`의 한 줄이다. 콜론으로 나눈 일곱 칸에 그 계정을 설명하는 값이 차례로 들어 있다. 소라의 줄을 칸마다 떼어 놓으면 이렇다.

![소라 계정의 passwd 한 줄을 이름, 비밀번호 자리, UID, GID, 설명, 홈, 셸의 일곱 칸으로 나눈 그림](/images/study-infosec-engineer/33-passwd-line-light.png)
![소라 계정의 passwd 한 줄을 이름, 비밀번호 자리, UID, GID, 설명, 홈, 셸의 일곱 칸으로 나눈 그림](/images/study-infosec-engineer/33-passwd-line-dark.png)

이름은 `sora`, UID는 1001, 기본 그룹의 번호(GID)는 1001, 설명은 `Sora`, 홈 디렉터리는 `/home/sora`이고, 로그인하면 `/bin/bash`가 실행된다. 둘째 칸에는 비밀번호가 있을 것 같지만 `x`만 적혀 있다. 진짜 값은 `/etc/shadow`에 따로 있다는 표시다.

굵은 테두리를 두른 셋째 칸이 이 줄의 신분증이다. 리눅스는 사람을 이름이 아니라 UID로 알아본다. 파일의 소유자가 번호로 적혀 있던 것처럼 프로세스의 주인도 번호로 적힌다. 그래서 UID가 0이면 이름이 무엇이든 root와 똑같은 일을 할 수 있다. 레드햇 계열에서는 1부터 999까지를 서비스가 쓰는 시스템 계정에, 1000부터를 사람이 쓰는 계정에 준다.

마지막 칸은 로그인한 사람에게 띄워 줄 셸이다. 웹 서버를 돌리는 `apache` 같은 계정으로는 사람이 로그인할 일이 없다. 그런 계정에는 `/sbin/nologin`을 적는다. 로그인에 성공해도 셸 대신 쓸 수 없는 계정이라는 안내만 나오고 끊긴다. `/bin/false`를 적어도 셸을 얻지 못한다.

### 해시만 떼어 낸 shadow

`/etc/passwd`는 누구나 읽을 수 있어야 한다. `ls -l`이 소유자를 번호 대신 이름으로 보여 주려면 이 파일을 찾아봐야 하기 때문이다. 예전에는 비밀번호의 해시도 이 파일의 둘째 칸에 그대로 있었다. 서버에 계정이 있는 사람이면 누구나 모두의 해시를 가져갈 수 있었던 셈이다. 해시를 손에 넣은 사람은 자기 컴퓨터에서 후보를 마음껏 넣어 보며 맞는 비밀번호를 찾는다([22장](/study/infosec-engineer/22-access-control-attacks)). 서버에는 아무 기록도 남지 않는다.

컴퓨터가 빨라져 이 일이 쉬워지자 해시만 떼어 root만 읽는 파일로 옮겼다. 그것이 `/etc/shadow`다. 해시를 shadow로 옮기는 명령이 `pwconv`, passwd로 되돌리는 명령이 `pwunconv`다.

shadow의 한 줄은 아홉 칸이다. 준호의 줄을 펼쳐 놓고, 둘째 칸의 해시는 가운데를 줄여 적었다.

![준호 계정의 shadow 한 줄을 아홉 칸으로 나누고 둘째 칸을 알고리즘, 반복 횟수, 솔트, 해시값으로 다시 나눈 그림](/images/study-infosec-engineer/33-shadow-line-light.png)
![준호 계정의 shadow 한 줄을 아홉 칸으로 나누고 둘째 칸을 알고리즘, 반복 횟수, 솔트, 해시값으로 다시 나눈 그림](/images/study-infosec-engineer/33-shadow-line-dark.png)

둘째 칸은 `$`로 다시 나뉜다. 맨 앞의 번호가 해시 알고리즘을 가리킨다. `rounds=`는 해시를 몇 번 되풀이했는지인데, 횟수를 따로 정하지 않으면 이 조각은 빠진다. 그 뒤에 솔트와 해시값이 온다. 솔트는 계정마다 다른 값을 섞어 같은 비밀번호라도 해시가 달라지게 한다. 그래서 해시를 미리 계산해 둔 레인보 테이블로는 찾을 수 없다.

번호와 알고리즘의 짝은 실기에서 여러 번 물은 것이라 그대로 외워 둔다.

| 번호 | 알고리즘 | 새 비밀번호에 쓰나 |
|---|---|---|
| `$1$` | MD5 | 쓰지 않는다 |
| `$5$` | SHA-256 | 쓴다 |
| `$6$` | SHA-512 | 쓴다 |
| `$2b$` | bcrypt | 쓴다 |
| `$y$` | yescrypt | 쓴다 |

번호 없이 열세 글자만 있으면 아주 오래된 DES 방식이다. 비밀번호를 앞의 여덟 글자까지만 보므로, 남아 있으면 바꾸게 한다.

::: warning 교재와 지금이 다른 것
리눅스가 비밀번호를 저장하는 알고리즘을 물으면 옛 필기의 답은 DES나 MD5였다(2013년 1회, 2015년 1회). 지금은 `$6$`(SHA-512)이나 `$y$`([yescrypt](https://manpages.debian.org/unstable/libcrypt-dev/crypt.5.en.html))를 쓴다. 록키 리눅스 9의 기본은 `$6$`이고, 데비안은 2021년에 나온 11판부터, 페도라는 [35판부터](https://fedoraproject.org/wiki/Changes/yescrypt_as_default_hashing_method_for_shadow) `$y$`가 기본이다. 시험에서 번호의 짝을 물으면 1은 MD5, 5는 SHA-256, 6은 SHA-512로 답하고, 안전한 것을 고르라고 하면 SHA-2 이상이나 yescrypt를 고른다.
:::

알고리즘 설정을 바꿔도 이미 저장된 해시는 그대로다. 해시에서 원래 비밀번호를 되살릴 수 없으니 새 방식으로 다시 계산할 수도 없다. 사용자가 비밀번호를 새로 정할 때 비로소 새 방식으로 적힌다. 옛 번호가 남은 계정은 비밀번호를 다시 정하게 한다.

둘째 칸에 해시가 아닌 것이 들어 있을 때도 있다.

- 빈칸: 비밀번호가 없다. 설정에 따라 이름만 대면 들어올 수 있다.
- 해시 앞에 붙은 `!`나 `!!`: 비밀번호를 잠근 것이다. 해시가 뒤에 남아 있어서, 풀면 그대로 다시 쓴다.
- 해시 없이 `*`나 `!!`만: 어떤 비밀번호를 넣어도 맞지 않는다. 서비스가 쓰는 계정에 이렇게 적는다.

셋째 칸의 20809는 1970년 1월 1일부터 센 날수다. 날짜로 바꾸면 준호가 언제 비밀번호를 정했는지 나온다.

```text
$ date -d "1970-01-01 + 20809 days" +%F
2026-12-22
```

넷째 칸부터 여덟째 칸까지는 비밀번호와 계정의 유효 기간이다. 서로 맞물려 있어서 2절에서 그림으로 함께 본다. 마지막 칸은 나중에 쓰려고 비워 둔 자리다.

### 그룹 파일과 새 계정의 기본 파일

그룹은 `/etc/group`에 적는다. 이름, 비밀번호 자리, GID, 쉼표로 나눈 구성원의 네 칸이다.

```text
wheel:x:10:sora
farm:x:2000:sora,junho
sora:x:1001:
```

셋째 줄은 구성원 칸이 비어 있지만 아무도 없는 그룹은 아니다. 소라의 기본 그룹이라서, 그 사실이 `/etc/passwd`의 넷째 칸에 이미 적혀 있다. 구성원 칸에는 그 그룹을 보조로 둔 사람만 나온다. 한 사람이 든 그룹을 모두 보려면 `id sora`를 친다.

`useradd`로 계정을 만들면 `/etc/skel`에 든 파일이 새 홈 디렉터리로 복사된다. 누구에게나 처음부터 줄 설정 파일이 있으면 여기에 둔다. 계정을 지울 때는 `userdel -r`로 홈 디렉터리와 메일함까지 함께 지운다. 그 밖의 곳에 만든 파일은 32장에서 본 주인 없는 파일로 남으므로 `find`의 `-nouser`로 한 번 더 찾는다.

## 2. 비밀번호 정책

비밀번호에 거는 조건은 셋이다. 얼마나 오래 쓰게 할지, 어떤 모양이어야 할지, 전에 쓰던 것을 다시 쓰게 할지다. 리눅스는 셋을 서로 다른 파일에서 정한다. 그러니 어느 조건인지부터 가리면 고칠 파일이 따라 나온다.

### 얼마나 오래 쓰나

준호의 줄에는 넷째 칸부터 1, 90, 7, 30이 적혀 있었다. 이 네 숫자가 비밀번호의 일생을 정한다.

![비밀번호를 바꾼 날부터 최소 1일, 만료 7일 전 경고, 최대 90일, 만료 뒤 30일까지를 늘어놓은 시간선](/images/study-infosec-engineer/33-aging-timeline-light.png)
![비밀번호를 바꾼 날부터 최소 1일, 만료 7일 전 경고, 최대 90일, 만료 뒤 30일까지를 늘어놓은 시간선](/images/study-infosec-engineer/33-aging-timeline-dark.png)

12월 22일에 정한 비밀번호는 하루가 지나야 다시 바꿀 수 있다. 90일째인 3월 22일에 만료되고, 그 7일 전부터는 로그인할 때마다 알림이 뜬다. 만료된 뒤에도 30일 동안은 들어올 수 있지만, 들어오자마자 새 비밀번호를 정해야 한다. 그 30일마저 지나면 이 비밀번호로는 들어오지 못하고 관리자를 찾아야 한다. 일곱째 칸은 이름이 비활성이라 오래 접속하지 않은 날수로 읽기 쉬운데, 만료된 다음부터 세는 날수다.

여덟째 칸은 이 흐름과 따로 움직인다. 비밀번호가 아니라 계정이 끝나는 날이고, 그날이 지나면 [어떤 방법으로도](https://man7.org/linux/man-pages/man5/shadow.5.html) 들어오지 못한다. 일할 기간이 정해진 사람의 계정에는 만들 때 미리 적어 둔다.

최소 기간은 왜 있을까. 최근에 쓴 비밀번호를 다시 못 쓰게 막아 두면, 어떤 사람은 앉은자리에서 여러 번 바꿔 기억에서 밀어내고 [원래 것으로 돌아온다](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/minimum-password-age). 하루에 한 번만 바꿀 수 있으면 이 꾀가 통하지 않는다.

새 계정이 받을 값은 `/etc/login.defs`에 적는다.

```text
PASS_MAX_DAYS   90
PASS_MIN_DAYS   1
PASS_WARN_AGE   7
```

답안을 쓸 때 빠뜨리기 쉬운 것이 하나 있다. 이 파일은 계정을 만들 때 베껴 쓰는 기본값일 뿐이라서, 고쳐도 이미 있는 계정은 바뀌지 않는다. 값을 고치고 나서 `dock01`이라는 계정을 새로 만들어, 전부터 있던 소라의 계정과 셋째 칸부터 견줘 보았다.

```text
# grep -E "^(sora|dock01):" /etc/shadow | cut -d: -f1,3-
sora:20809:0:99999:7:::
dock01:20809:1:90:7:::
```

소라의 최대 기간은 여전히 99999일이다. 270년이 넘으니 끝이 없는 것과 같다. 있던 계정은 `chage`로 하나씩 바꾼다.

```text
# chage -M 90 -m 1 sora
# chage -l sora
Last password change                                    : Dec 22, 2026
Password expires                                        : Mar 22, 2027
Password inactive                                       : never
Account expires                                         : never
Minimum number of days between password change          : 1
Maximum number of days between password change          : 90
Number of days of warning before password expires       : 7
```

`-M`은 최대, `-m`은 최소, `-W`는 경고, `-I`는 비활성, `-E`는 계정 만료일을 정한다. `chage -d 0 sora`는 셋째 칸을 0으로 만들어, 다음에 로그인할 때 비밀번호를 꼭 바꾸게 한다. 임시 비밀번호를 줄 때 함께 쓴다. 최대 기간만이라면 `passwd -x 90 sora`로도 바뀐다.

### 어떤 모양이어야 하나

길이와 글자의 종류는 `/etc/security/pwquality.conf`에 적는다.

```text
minlen = 8
dcredit = -1
ucredit = -1
lcredit = -1
ocredit = -1
enforce_for_root
```

`minlen`은 최소 길이다. 그 아래 넷은 차례로 숫자(digit), 대문자(uppercase), 소문자(lowercase), 그 밖의 기호(other)를 다룬다. credit은 점수라는 뜻인데, 부호에 따라 하는 일이 정반대다. 음수면 그 종류가 적어도 그만큼 있어야 하므로 -1은 하나 이상이라는 말이다. 양수면 그 종류를 썼을 때 길이를 그만큼 쳐준다. `minlen = 12`에 `dcredit = 1`이면 숫자가 하나 든 열한 글자도 통과한다. 더 엄하게 하려고 넣은 값이 오히려 풀어 주는 셈이다. 마지막 줄의 `enforce_for_root`는 root가 정하는 비밀번호에도 이 조건을 지키게 한다.

위의 설정으로 준호의 비밀번호 후보 넷을 검사해 보았다. 검사는 먼저 걸린 까닭 하나만 알려 준다.

| 넣어 본 비밀번호 | 거절한 까닭 |
|---|---|
| `Hv7!kq` | 여덟 글자보다 짧다 |
| `greenhouse7` | 대문자가 없다 |
| `Greenhouse7!` | 사전에 있는 낱말로 만들었다 |
| `Junho2026!` | 계정 이름이 들어 있다 |

셋째 후보는 종류를 다 섞고 길이도 넉넉한데 떨어졌다. 낱말 뒤에 숫자와 기호를 하나씩 붙이는 것은 누구나 떠올리는 방법이라, 사전 공격도 그 모양부터 넣어 보기 때문이다.

### 전에 쓰던 것을 막기

`/etc/security/pwhistory.conf`에 `remember = 4`라고 적으면 최근에 쓴 네 개를 기억해 두고 다시 쓰지 못하게 한다. 이 파일은 로그인과 비밀번호 검사를 맡은 PAM의 [`pam_pwhistory`](https://man7.org/linux/man-pages/man8/pam_pwhistory.8.html) 모듈이 읽는다. 4절에서 볼 PAM 설정에 이 모듈이 들어 있어야 조건이 적용된다.

### 점검 기준에 맞는 값

32장에서 본 상세가이드의 U-02가 이 세 조건을 한꺼번에 다룬다. 조건마다 고칠 파일이 다르니 값은 파일과 묶어서 외운다.

| 조건 | 파일 | 설정 | 점검 값 |
|---|---|---|---|
| 최대 사용 기간 | `login.defs` | `PASS_MAX_DAYS` | 90일 이하 |
| 최소 사용 기간 | `login.defs` | `PASS_MIN_DAYS` | 1일 이상 |
| 길이 | `pwquality.conf` | `minlen` | 8 이상 |
| 글자의 종류 | `pwquality.conf` | `dcredit` 등 넷 | -1 |
| 재사용 막기 | `pwhistory.conf` | `remember` | 4 |

[18장](/study/infosec-engineer/18-user-authentication)에서 보았듯 미국의 NIST는 정기적으로 바꾸게 하지 말고 길이를 늘리라고 한다. 90일은 주요정보통신기반시설을 점검하는 기준의 값이다. 같은 물음도 기준에 따라 답이 달라지므로, 문제가 어느 문서를 말하는지부터 확인한다.

::: warning 교재와 지금이 다른 것
실기의 답은 2024년까지도 리눅스의 최소 길이를 `/etc/login.defs`의 `PASS_MIN_LEN`에 적는다는 것이었다. 록키 리눅스 9의 이 파일에는 `PASS_MIN_LEN`을 지원하지 않는다는 주석이 들어 있고, 2026년판 상세가이드도 길이는 `pwquality.conf`의 `minlen`으로 정하게 한다. 시험에서 `login.defs`의 항목을 물으면 `PASS_MIN_LEN`으로, 지금 서버를 고치는 방법을 물으면 `minlen`으로 답한다.
:::

실기는 다른 유닉스의 파일도 묻는다. 최소 길이를 적는 자리를 나란히 외워 둔다.

| 운영체제 | 파일 | 최소 길이 |
|---|---|---|
| 리눅스 | `/etc/security/pwquality.conf` | `minlen` |
| 솔라리스 | `/etc/default/passwd` | `PASSLENGTH` |
| AIX | `/etc/security/user` | `minlen` |
| HP-UX | `/etc/default/security` | `MIN_PASSWORD_LENGTH` |

## 3. su와 sudo

서버를 고치려면 root의 권한이 있어야 한다. 그렇다고 모두가 root로 바로 로그인하면 로그에는 root만 남아 누가 했는지 알 수 없다. 그래서 자기 계정으로 들어온 다음, 필요할 때만 root의 권한을 얻게 한다. 그 방법이 둘이다.

### su: 바뀌려는 계정의 비밀번호로

`su`는 다른 사용자로 바꿔 셸을 여는 명령이다. 이름을 주지 않으면 root가 된다. 이때 묻는 것은 바뀌려는 계정의 비밀번호다. 소라가 root가 되려면 root의 비밀번호를 넣어야 한다.

`su` 뒤에 붙이는 `-`가 무슨 일을 하는지는 결과를 견주면 보인다. 소라가 `/srv/harvest`에서 두 가지로 쳐 보았다.

| 견줄 것 | `su` | `su -` |
|---|---|---|
| 사용자 | root | root |
| 지금 폴더 | `/srv/harvest` 그대로 | `/root`로 옮김 |
| `PATH` | 소라의 것 그대로 | root의 것 |
| `USER` | `sora` | `root` |

`-`를 붙이면 root로 새로 로그인한 것과 같은 환경이 된다. 붙이지 않으면 소라의 환경을 물려받은 채로 root가 된다. 31장에서 본 `PATH`의 점처럼 소라의 환경에 문제가 있으면 그 문제까지 root의 권한으로 옮겨 가므로, 관리할 때는 `su -`를 쓴다.

root의 비밀번호를 아는 사람이 늘수록 `su`는 위험해진다. 비밀번호를 알더라도 정해 둔 그룹에 든 사람만 쓰게 좁힐 수 있다. `/etc/pam.d/su`에서 다음 줄의 주석을 풀고, 쓸 사람을 wheel 그룹에 넣는다. 이 줄을 읽는 법은 4절에서 배운다.

```text
auth    required    pam_wheel.so use_uid
```

```bash
usermod -aG wheel sora
```

이제 wheel에 들지 않은 준호는 root의 비밀번호를 맞게 넣어도 거절된다.

```text
$ su -
Password:
su: Permission denied
```

`usermod`에서는 `-a`를 빠뜨리지 않는다. `-G`만 쓰면 적은 그룹만 남고 다른 보조 그룹에서 [모두 빠진다](https://man7.org/linux/man-pages/man8/usermod.8.html).

### sudo: 내 비밀번호로, 허락받은 명령만

`sudo`는 셸을 통째로 넘기지 않고 명령 하나를 대신 실행해 준다. 묻는 것도 root의 비밀번호가 아니라 자기 비밀번호다. 그래서 root의 비밀번호를 여럿이 알 필요가 없고, 사람마다 쓸 명령을 따로 정해 줄 수 있고, 누가 어떤 명령을 실행했는지 하나하나 남는다.

누구에게 무엇을 허락할지는 [`/etc/sudoers`](https://man7.org/linux/man-pages/man5/sudoers.5.html)에 적는다.

```text
%wheel  ALL=(ALL)   ALL
junho   web=(root)  /usr/bin/systemctl restart httpd
%farm   ALL=(root)  NOPASSWD: /usr/bin/tail /var/log/messages
```

한 줄은 누가, 어느 서버에서, 누구의 권한으로, 어떤 명령을 쓰는지의 차례다. 이름 앞의 `%`는 그룹이라는 뜻이다. 그러니 첫 줄은 wheel 그룹에 든 사람이 어느 서버에서나, 누구의 권한으로든, 모든 명령을 쓸 수 있다는 말이다. 둘째 줄은 준호에게 `web`에서 웹 서버를 다시 시작하는 명령 하나를 허락한다. 인자까지 적었으므로 같은 `systemctl`이라도 `stop`은 거절된다. 셋째 줄은 farm 그룹에 로그 보기를 허락하는데, `NOPASSWD:`가 있어서 비밀번호를 묻지 않는다. 로그를 들여다보는 정도라면 괜찮아도, `ALL`처럼 넓은 권한에 붙어 있으면 그 계정을 빼앗긴 순간 root까지 빼앗긴다.

허락받지 않은 명령은 막히고, 시도한 사실이 로그에 남는다. 아래의 로그는 모양을 보이려고 앞부분을 채운 예시다.

```text
$ sudo cat /etc/shadow
[sudo] password for junho:
Sorry, user junho is not allowed to execute '/bin/cat /etc/shadow' as root on web.
```

```text
Dec 22 16:03:57 web sudo[3188]: junho : command not allowed ; PWD=/home/junho ; USER=root ; COMMAND=/bin/cat /etc/shadow
```

로그에서 `junho`가 실행한 사람, `USER=root`가 빌리려던 권한, `COMMAND`가 치려던 명령이다.

sudoers는 `visudo`로 고친다. 저장하기 전에 문법을 확인해 주기 때문이다. 문법이 깨진 채로 저장되면 아무도 `sudo`를 쓸 수 없게 된다. 파일의 소유자는 root이고, 권한은 sudo의 기본값이 440, 점검 기준이 640이다. 어느 쪽이든 그 밖의 사람에게는 아무것도 열어 주지 않는다.

둘의 차이는 표 하나로 모인다.

| 견줄 것 | su | sudo |
|---|---|---|
| 묻는 비밀번호 | 바뀌려는 계정의 것 | 자기 것 |
| 얻는 것 | 그 계정의 셸 전체 | 허락받은 명령 |
| 쓸 사람을 정하는 곳 | `/etc/pam.d/su` | `/etc/sudoers` |
| 로그에 남는 것 | 바꾼 사실 | 실행한 명령마다 |

root로 원격에서 바로 로그인하는 길을 막는 설정은 SSH와 함께 [52장](/study/infosec-engineer/52-network-management)에서 다룬다.

## 4. PAM

로그인 창, SSH, `su`, `sudo`는 서로 다른 프로그램이지만 모두 비밀번호를 확인한다. 프로그램마다 확인하는 코드를 따로 갖고 있다면, 계정 잠금 하나를 넣으려고 네 프로그램을 모두 고쳐 다시 컴파일해야 한다. 그래서 확인하는 일을 떼어 모듈로 만들고, 어떤 모듈을 어떤 차례로 돌릴지는 설정 파일에 적게 했다. 이것이 **PAM**(Pluggable Authentication Modules, 장착형 인증 모듈)이다. 파일 한 줄을 고치면 그 파일을 쓰는 프로그램에 모두 적용된다.

프로그램마다 `/etc/pam.d/` 아래에 자기 이름의 파일이 있고, 공통으로 쓰는 줄은 `system-auth`에 모아 두고 불러 쓴다. 데비안 계열에서는 이름이 `common-auth` 같은 것으로 바뀐다. 다음은 록키 리눅스 9에서 계정 잠금과 재사용 막기를 켰을 때의 `system-auth`다. 흐름을 읽는 데 필요 없는 몇 줄은 뺐다.

```text
auth      required    pam_env.so
auth      required    pam_faillock.so preauth silent
auth      sufficient  pam_unix.so nullok
auth      required    pam_faillock.so authfail
auth      required    pam_deny.so

account   required    pam_faillock.so
account   required    pam_unix.so

password  requisite   pam_pwquality.so
password  requisite   pam_pwhistory.so use_authtok
password  sufficient  pam_unix.so sha512 shadow nullok use_authtok
password  required    pam_deny.so

session   required    pam_limits.so
session   required    pam_unix.so
```

한 줄은 종류, 제어 표시, 모듈, 모듈에 줄 인자의 차례다. 3절에서 본 줄에서는 맨 끝의 `use_uid`가 인자다. 처음 로그인한 이름이 아니라 지금 `su`를 친 사람을 보라는 뜻이다. 첫 칸의 종류가 같은 줄끼리 모여 네 덩어리를 이룬다.

- `auth`: 본인이 맞는지 확인한다. 로그인할 때 비밀번호를 묻는 곳이다.
- `account`: 이 계정을 지금 써도 되는지 본다. 만료된 계정은 비밀번호가 맞아도 여기서 걸린다.
- `password`: 비밀번호를 바꿀 때 쓴다. 2절의 조건을 검사하는 모듈이 여기에 있다.
- `session`: 들어오고 나갈 때 할 일을 한다. 기록을 남기고 자원의 한도를 건다.

이름만 보면 로그인할 때 비밀번호를 확인하는 곳이 `password`일 것 같다. 확인은 `auth`가 하고, `password`는 바꿀 때만 나선다.

### auth 다섯 줄을 따라가기

둘째 칸의 제어 표시는 모듈이 성공하거나 실패했을 때 어떻게 할지를 정한다. 뜻부터 외우는 것보다 세 사람을 이 다섯 줄에 통과시켜 보는 편이 빠르다.

![auth 다섯 줄을 맞는 비밀번호, 틀린 비밀번호, 잠긴 계정에 맞는 비밀번호가 지나가는 세 갈래 그림](/images/study-infosec-engineer/33-pam-auth-light.png)
![auth 다섯 줄을 맞는 비밀번호, 틀린 비밀번호, 잠긴 계정에 맞는 비밀번호가 지나가는 세 갈래 그림](/images/study-infosec-engineer/33-pam-auth-dark.png)

첫 줄의 `pam_env`는 환경 변수를 맞출 뿐이라 누구나 지나가고, 둘째 줄은 이미 잠긴 계정만 잡아낸다. 그래서 비밀번호를 맞게 넣은 사람은 셋째 줄에서 끝난다. `pam_unix`가 `/etc/shadow`의 해시와 견줘 맞으면 성공을 알린다. `sufficient`는 이것으로 충분하다는 뜻이라, 뒤의 줄은 보지 않고 통과시킨다.

비밀번호가 틀리면 셋째 줄이 실패한다. `sufficient`의 실패는 없던 일로 치고 다음 줄로 내려간다. 넷째 줄의 `pam_faillock`이 실패를 한 번 적고, 마지막 줄의 `pam_deny`가 무조건 거절한다. 앞에서 성공하지 못한 사람을 모두 걸러 내는 문이다.

세 번째 사람은 이미 잠긴 계정에 맞는 비밀번호를 넣었다. 둘째 줄이 잠긴 것을 알아채고 실패를 알리지만, `required`는 실패를 기억만 해 두고 끝까지 간다. 그래서 비밀번호도 똑같이 묻는다. 셋째 줄에서 비밀번호가 맞아도, 앞의 `required`가 실패했으니 통과시켜 주지 않는다. 결국 거절된다. 들어오려던 사람에게는 비밀번호를 틀렸을 때와 똑같이 보인다. 둘째 줄에서 바로 끊었다면 이 계정이 있다는 것과 잠겼다는 것을 알려 주는 꼴이 된다.

나머지 하나까지 모으면 제어 표시는 [넷](https://man7.org/linux/man-pages/man5/pam.conf.5.html)이다.

| 제어 표시 | 실패하면 | 성공하면 |
|---|---|---|
| `required` | 끝까지 간 뒤 거절 | 다음 줄로 |
| `requisite` | 그 자리에서 거절 | 다음 줄로 |
| `sufficient` | 없던 일로 하고 다음 줄로 | 앞에 실패가 없으면 바로 통과 |
| `optional` | 결과에 영향 없음 | 결과에 영향 없음 |

`required`와 `requisite`는 둘 다 실패하면 거절이라 헷갈리는데, 3절의 `su`로 견주면 차이가 눈에 보인다. `pam_wheel` 줄이 `required`일 때는 준호에게 비밀번호를 묻고 나서 거절했다. `requisite`로 바꾸면 비밀번호를 묻지도 않고 거절한다. `password` 덩어리에서 `pam_pwquality`가 `requisite`인 것도 같은 까닭이다. 조건에 어긋난 비밀번호를 들고 다음 줄로 갈 일이 없다.

셋째 줄의 `nullok`도 그냥 지나치지 않는다. 비밀번호가 비어 있는 계정도 받아 준다는 인자다. 비밀번호 없이 들어올 수 있던 계정이 있었다면 이 낱말이 문을 열어 준 것이다. 5절에서 뺀다.

### 계정 잠금: pam_faillock

몇 번 틀리면 얼마나 잠글지는 `/etc/security/faillock.conf`에 적는다.

```text
deny = 5
fail_interval = 900
unlock_time = 600
silent
even_deny_root
```

900초 안에 다섯 번 틀리면 잠그고, 600초가 지나면 저절로 풀어 준다. 시간은 모두 초로 적으므로 10분은 600이다. `unlock_time = 0`이면 관리자가 풀 때까지 잠긴다. `silent`는 잠겼다는 안내를 띄우지 않게 하고, `even_deny_root`는 root까지 잠그게 한다. 따로 적지 않으면 root는 [잠기지 않는다](https://man7.org/linux/man-pages/man8/pam_faillock.8.html). 누군가 일부러 틀려서 관리자를 쫓아낼 수 있기 때문이다. 점검 기준은 열 번 안에 잠그는 것이다.

소라의 계정에 틀린 비밀번호를 다섯 번 넣으면 기록이 이렇게 쌓인다.

```text
# faillock --user sora
sora:
When                Type  Source                                           Valid
2026-12-22 16:03:57 SVC   su-l                                                 V
2026-12-22 16:04:01 SVC   su-l                                                 V
2026-12-22 16:04:04 SVC   su-l                                                 V
2026-12-22 16:04:07 SVC   su-l                                                 V
2026-12-22 16:04:10 SVC   su-l                                                 V
```

이다음에는 맞는 비밀번호를 넣어도 들어가지 못한다. 급하면 관리자가 `faillock --user sora --reset`으로 기록을 지워 풀어 준다. 네 번 틀리고 다섯 번째에 맞혔다면 `account` 덩어리의 `pam_faillock`이 기록을 지우므로 처음부터 다시 센다.

레드햇 계열 8판부터는 `system-auth`를 손으로 고치지 않는다. `authselect enable-feature with-faillock`을 치면 위의 줄들이 들어간다. 직접 고친 내용은 다음에 `authselect`를 돌릴 때 사라진다.

::: warning 교재와 지금이 다른 것
예전에는 `pam_tally2`나 더 오래된 `pam_tally`로 계정을 잠그고 `pam_tally2 -u 사용자 --reset`으로 풀었다. 2021년 2회 실기의 답도 `pam_tally`였다. 두 모듈은 2020년의 [Linux-PAM 1.5.0](https://github.com/linux-pam/linux-pam/releases)에서 없어졌고 지금은 `pam_faillock`을 쓴다. 옛 줄을 요즘 서버에 그대로 넣으면 모듈을 찾지 못해 아무도 로그인하지 못한다. `deny`와 `unlock_time`이라는 이름과 뜻은 그대로이므로, 시험에서 값을 물으면 예전과 똑같이 답한다.
:::

## 5. 계정 점검

이제 처음의 여섯 줄로 돌아간다. 실제 서버에서는 줄이 훨씬 많으므로 눈으로 훑지 않고 볼 칸만 뽑는다. `awk`의 `-F:`는 콜론으로 칸을 나누라는 뜻이고, `$3`은 셋째 칸이다.

```text
# awk -F: '$3 == 0 { print $1 }' /etc/passwd
root
sysmon
# awk -F: '$2 == "" { print $1 }' /etc/shadow
kiosk
# cut -d: -f3 /etc/passwd | sort -n | uniq -d
0
1000
```

첫 명령은 UID가 0인 계정을 뽑는다. root 말고 `sysmon`이 나왔다. 이 계정으로 들어가 `id`를 치면 `uid=0(root)`라고 답한다. 이름은 달라도 시스템에는 root다. 공격자가 root의 비밀번호를 건드리지 않고 남겨 두는 뒷문이 흔히 이런 모양이다.

둘째 명령은 비밀번호 칸이 빈 계정을 뽑는다. 농장 입구의 안내 화면용으로 만든 `kiosk`가 걸렸다. PAM에 `nullok`이 있으면 이 계정은 비밀번호를 묻지도 않고 들여보낸다.

셋째 명령은 UID만 떼어 번호 순서로 늘어놓고 겹친 것만 남긴다. 0 말고 1000이 나왔다. 카메라가 사진을 올리려고 만든 `cam01`이 준호와 같은 번호를 쓰고 있다. 시스템에는 둘이 한 사람이라서 `cam01`이 지운 파일도 준호가 지운 것으로 남는다. 누가 했는지를 되짚는 책임추적성([17장](/study/infosec-engineer/17-access-control-basics))이 깨진 것이다.

`picker`는 어느 명령에도 걸리지 않았다. 여름 수확 때 잠깐 쓰고 잊은 계정이라 모양은 멀쩡하기 때문이다. 이런 계정은 `lastlog -b 90`으로 90일 넘게 들어온 적이 없는 계정을 뽑거나([35장](/study/infosec-engineer/35-logs)), 지금 일하는 사람의 명단과 하나씩 맞춰 봐야 드러난다. 쓰는 사람이 없으니 비밀번호가 새어도 알아챌 사람이 없다.

소라는 네 계정을 이렇게 정리했다.

| 계정 | 문제 | 조치 |
|---|---|---|
| `sysmon` | UID가 0 | 들어온 흔적을 조사하고 지우기 |
| `kiosk` | 비밀번호가 빔 | 비밀번호를 정하고 `nullok` 빼기 |
| `cam01` | 준호와 UID가 같음 | 새 UID 주고 셸은 `nologin`으로 |
| `picker` | 쓰는 사람이 없음 | `userdel -r`로 지우기 |

`sysmon`을 지울 때는 조심할 것이 있다. UID가 root와 같아서 `userdel`은 누군가 쓰고 있는 계정이라며 거절한다. 그래서 `userdel -f`로 지우는데, 이때 `-r`은 붙이지 않는다. 이 계정의 홈이 `/root`로 적혀 있어서, 붙이면 root의 홈 디렉터리가 통째로 사라진다.

`nullok`은 `authselect enable-feature without-nullok`으로 뺀다. 실습 서버에서 빼고 나니 `kiosk`는 빈 비밀번호로 더는 들어오지 못했다. `cam01`의 UID를 바꾼 뒤에는 전에 올린 사진의 소유자도 `chown`으로 새 번호에 맞춰 준다.

### 막는 방법마다 막히는 길이 다르다

바로 지우기 어려운 계정은 먼저 막아 둔다. 방법은 셋인데 막히는 길이 서로 다르다. SSH 키를 등록해 둔 준호의 계정에 하나씩 걸고 키로 들어가 보았다.

| 막는 방법 | 하는 일 | 키로 들어가면 |
|---|---|---|
| `passwd -l`, `usermod -L` | 해시 앞에 느낌표를 붙임 | 그대로 들어간다 |
| `usermod -s /sbin/nologin` | 셸을 바꿈 | 셸을 얻지 못한다 |
| `chage -E 1` | 계정을 만료시킴 | 거절된다 |

비밀번호를 잠그는 것은 비밀번호로 들어오는 길만 막는다. 셸을 바꾸면 명령은 칠 수 없지만, 셸이 필요 없는 SSH의 포트 전달(이 서버를 징검다리로 삼아 안쪽의 다른 서버에 붙는 기능)은 그대로 됐다. 완전히 막으려면 계정을 만료시킨다. `-E` 뒤의 1은 1970년 1월 2일이라는 뜻이라 이미 지난 날이 된다. 그래서 사람이 그만둔 날에는 비밀번호만 잠그지 말고 계정까지 만료시킨다.

### 점검 항목으로 모아 보기

이 장에서 본 것을 상세가이드(2026년판)의 항목과 짝지으면 이렇다. 답안에는 번호보다 무엇을 어떤 값으로 고치는지를 쓴다.

| 점검할 것 | 기준 | 항목 |
|---|---|---|
| 비밀번호 정책 | 8자, 1일, 90일, 4개 기억 | U-02 |
| 계정 잠금 | 10회 이하 | U-03 |
| root 말고 UID가 0인 계정 | 없어야 함 | U-05 |
| `su`를 쓸 사람 | wheel 같은 그룹만 | U-06 |
| 쓰지 않는 계정 | 지움 | U-07 |
| 관리자 그룹 | 꼭 필요한 계정만 | U-08 |
| 같은 UID | 없어야 함 | U-10 |
| 로그인하지 않는 계정의 셸 | `nologin`이나 `false` | U-11 |
| 해시 알고리즘 | SHA-2 이상 | U-13 |
| `/etc/sudoers` | root 소유, 640 | U-63 |

::: tip 핵심 정리
- 시스템은 사람을 이름이 아니라 UID로 알아본다. UID가 0이면 이름이 무엇이든 root다.
- passwd는 일곱 칸, shadow는 아홉 칸, group은 네 칸이다. shadow의 둘째 칸에서 `$6$`은 SHA-512, `$y$`는 yescrypt, `!`는 잠금, 빈칸은 비밀번호 없음이다.
- 기간은 `login.defs`(새 계정)와 `chage`(있던 계정), 모양은 `pwquality.conf`, 재사용은 `pwhistory.conf`가 정한다. `dcredit = -1`은 숫자가 하나 이상이라는 뜻이다.
- su는 바뀌려는 계정의 비밀번호를, sudo는 자기 비밀번호를 묻는다. sudoers의 `%`는 그룹이다.
- PAM의 종류는 `auth`, `account`, `password`, `session`이다. `required`는 실패해도 끝까지 가고 `requisite`는 바로 끝난다. `sufficient`는 성공하면 바로 통과한다.
- 계정 잠금은 `pam_faillock`이 맡고 `deny`는 횟수, `unlock_time`은 초다.
- 점검할 때는 UID 0, 빈 비밀번호, 겹친 UID, 쓰지 않는 계정을 찾는다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2022년 2회 필기
다음 네 계정 가운데 로그인하는 순간부터 root와 똑같은 권한을 가지는 것은?

```text
admin:x:1003:1003::/home/admin:/bin/bash
operator:x:11:0:operator:/root:/sbin/nologin
monitor:x:0:1005::/home/monitor:/bin/bash
junho:x:1000:10::/home/junho:/bin/bash
```

1. `admin`
2. `operator`
3. `monitor`
4. `junho`

답: 3

권한을 가르는 것은 셋째 칸의 UID다. `monitor`의 UID가 0이므로 시스템은 이 계정을 root로 본다. 이름도 홈 디렉터리도 상관없다.

`operator`에서 0이 있는 곳은 넷째 칸, 곧 기본 그룹의 번호이고 UID는 11이다. 홈이 `/root`인 것도 권한과는 관계가 없다. `junho`는 wheel(10번) 그룹이 기본 그룹일 뿐이라, `su`나 `sudo`를 거쳐야 root의 권한을 얻는다. `admin`은 이름만 그럴듯한 보통 계정이다(1절, 5절).
:::

::: quiz 기출 2021년 2회 필기
`/etc/shadow`에서 준호의 줄을 뽑았다. 1970년 1월 1일부터 센 날수로 20809가 2026년 12월 22일이다. 이 줄을 바르게 읽은 것은?

```text
junho:$6$Xrj8dbXf$buiQ…:20750:3:90:7:14::
```

1. 비밀번호를 마지막으로 바꾼 날은 2026년 12월 22일이다
2. 비밀번호를 바꾸고 사흘이 지나야 다시 바꿀 수 있다
3. 비밀번호가 만료되기 14일 전부터 알림이 뜬다
4. 14일 동안 로그인하지 않으면 계정이 잠긴다

답: 2

넷째 칸의 3이 최소 사용 기간이라서 바꾼 뒤 사흘 동안은 다시 바꾸지 못한다.

셋째 칸의 20750은 20809보다 59일 앞이므로 마지막으로 바꾼 날은 10월 24일이다. 알림은 여섯째 칸의 7일 전부터 뜬다. 4번이 말한 일곱째 칸의 14는 접속하지 않은 날수가 아니라, 비밀번호가 만료된 뒤 그 비밀번호로 들어와 새로 바꿀 수 있는 날수다(1절, 2절).
:::

::: quiz 기출 2021년 2회 필기
비밀번호를 다섯 번 틀린 계정을 10분 동안 잠그려고 한다. `/etc/security/faillock.conf`에 넣을 두 줄은?

1. `deny = 5`와 `unlock_time = 600`
2. `deny = 5`와 `unlock_time = 10`
3. `deny = 600`과 `unlock_time = 5`
4. `deny = 5`와 `fail_interval = 600`

답: 1

`deny`가 잠그기까지 틀리는 횟수, `unlock_time`이 잠가 두는 시간이다. 시간은 초로 적으므로 10분은 600이다.

2번은 10초 만에 풀리고, 3번은 두 값을 뒤바꿔 600번을 틀려야 잠긴다. 4번의 `fail_interval`은 틀린 횟수를 세는 기간이다. 10분 안에 틀린 것만 세겠다는 뜻일 뿐 잠그는 시간을 정하지 않는다. 예전에 쓰던 `pam_tally2`는 2020년에 없어졌지만 `deny`와 `unlock_time`의 뜻은 같다(4절).
:::

::: quiz 기출 2019년 2회 필기
준호는 작년부터 `web`의 계정을 써 왔다. 이 계정의 비밀번호를 90일마다 바꾸게 하려면 어떻게 해야 하는가?

1. `/etc/login.defs`의 `PASS_MAX_DAYS`를 90으로 고친다
2. `chage -m 90 junho`를 친다
3. `chage -E 90 junho`를 친다
4. `chage -M 90 junho`를 친다

답: 4

이미 있는 계정의 최대 사용 기간은 `chage -M`이나 `passwd -x`로 바꾼다. shadow의 다섯째 칸이 90이 된다.

1번은 새로 만드는 계정에만 적용된다. 회사 전체에 정책을 걸 때는 1번과 4번을 함께 해야 한다. 2번의 소문자 `-m`은 최소 사용 기간이라 90일 동안 비밀번호를 바꾸지 못하게 만든다. 3번의 `-E`는 계정이 끝나는 날이다. 90은 1970년 4월 1일이므로 준호가 아예 들어오지 못한다(2절).
:::

::: quiz 기출 2025년 4회 실기 단답형 3점
`/etc/shadow`에서 두 줄을 뽑았다. `sora`의 둘째 칸에서 `$6$`은 해시 알고리즘 (ㄱ)을 뜻하고, 그다음 조각인 `TJe46iw3`은 같은 비밀번호라도 해시가 달라지게 하는 (ㄴ)이다. `picker`의 해시 알고리즘은 (ㄷ)이고, 맨 앞의 느낌표는 비밀번호가 잠겼다는 표시다. 빈칸에 들어갈 말을 적어라.

```text
sora:$6$TJe46iw3$fd8o…:20790:1:90:7:::
picker:!$5$fX9pQ2sL$5PfT…:20635:0:99999:7:::
```

답: ㄱ = SHA-512 / ㄴ = 솔트 | salt / ㄷ = SHA-256

번호와 알고리즘의 짝은 1이 MD5, 5가 SHA-256, 6이 SHA-512다. 요즘 배포판에는 `$y$`(yescrypt)도 보인다. 번호 다음이 솔트, 그다음이 해시값이다. 솔트 덕분에 미리 계산해 둔 레인보 테이블이 쓸모없어진다.

`!`는 비밀번호로 들어오는 길만 막는다. 등록해 둔 SSH 키로는 여전히 들어올 수 있으므로 완전히 막으려면 계정을 만료시킨다(1절, 5절).
:::

::: quiz 기출 2026년 1회 실기 단답형 3점
다음 줄에서 둘째 칸의 `x`는 비밀번호의 해시가 (ㄱ) 파일에 따로 있다는 뜻이다. 셋째 칸의 1000은 시스템이 사람을 알아보는 번호인 (ㄴ)이고, 마지막 칸은 로그인하면 실행되는 (ㄷ)이다. 빈칸에 들어갈 말을 적어라.

```text
junho:x:1000:1000::/home/junho:/bin/bash
```

답: ㄱ = /etc/shadow | shadow / ㄴ = UID | 사용자 ID | 사용자 번호 | 사용자 식별자 | User ID / ㄷ = 로그인 셸 | 셸 | 쉘 | 로그인 쉘 | login shell | shell

일곱 칸은 이름, 비밀번호 자리, UID, GID, 설명, 홈 디렉터리, 로그인 셸의 차례다. 이 줄은 다섯째 칸인 설명이 비어 있어 콜론이 둘 이어졌다.

셋째와 넷째를 바꿔 쓰기 쉽다. 셋째가 사람의 번호(UID), 넷째가 기본 그룹의 번호(GID)다(1절).
:::

::: quiz 기출 2025년 2회 실기 단답형 3점
PAM 설정 파일에서 한 줄의 첫 칸에는 네 종류 가운데 하나가 온다. 비밀번호를 물어 본인이 맞는지 확인하는 것은 (ㄱ), 기간이 끝나지 않았는지처럼 그 계정을 지금 써도 되는지 보는 것은 (ㄴ), 들어오고 나갈 때 기록을 남기고 자원의 한도를 거는 것은 (ㄷ)이다. 나머지 하나는 비밀번호를 바꿀 때 쓴다. 빈칸에 들어갈 종류를 적어라.

답: ㄱ = auth / ㄴ = account / ㄷ = session

본인 확인은 `auth`, 쓸 자격은 `account`, 앞뒤의 일은 `session`이다. 나머지 하나가 `password`다.

이름만 보면 (ㄱ)에 `password`를 쓰기 쉽다. `password`는 로그인할 때가 아니라 새 비밀번호를 정할 때만 나선다. 만료된 계정에 맞는 비밀번호를 넣으면 `auth`는 통과하지만 `account`에서 거절된다고 떠올리면 둘째와도 헷갈리지 않는다(4절).
:::

::: quiz 기출 2023년 4회 실기 실무형 16점
어느 통신 회사가 서버 네 대의 비밀번호 설정을 점검한 표다. 이 회사는 모든 서버에서 비밀번호를 여덟 글자 이상으로 하고, 리눅스에서는 숫자도 하나 이상 넣도록 정했다. 네 줄을 저마다 어떻게 고쳐야 하는지 설정 파일에 적을 모양으로 쓰고, 1번은 까닭도 쓰라.

| 번호 | 운영체제와 파일 | 지금 값 |
|---|---|---|
| 1 | 리눅스 `/etc/security/pwquality.conf` | `minlen = 8`, `dcredit = 1` |
| 2 | 솔라리스 `/etc/default/passwd` | `PASSLENGTH=6` |
| 3 | AIX `/etc/security/user` | `minlen = 4` |
| 4 | HP-UX `/etc/default/security` | `MIN_PASSWORD_LENGTH=6` |

답: 서술

1. `minlen = 8`은 그대로 두고 `dcredit = -1`로 고친다. 양수 1은 숫자를 쓰면 길이를 한 글자 쳐준다는 뜻이라, 숫자가 든 일곱 글자가 통과한다. 음수라야 숫자가 적어도 하나 있어야 한다는 조건이 된다.
2. `PASSLENGTH=8`
3. `minlen = 8`
4. `MIN_PASSWORD_LENGTH=8`

채점 기준(4점씩)

- 1번: `dcredit = -1`로 고치고, 양수와 음수의 뜻이 다르다는 까닭을 썼다. 값만 고치고 까닭이 없으면 2점이다.
- 2번: `PASSLENGTH`를 8 이상으로 고쳤다.
- 3번: `minlen`을 8 이상으로 고쳤다.
- 4번: `MIN_PASSWORD_LENGTH`를 8 이상으로 고쳤다.

2번부터 4번까지는 설정 파일에 적을 모양으로 써야 한다. 항목의 이름 없이 8이라고만 쓰면 2점이다.
:::

### 예상 문제

::: quiz 예상 필기
`web`의 `/etc/sudoers`에서 뽑은 세 줄이다. 소라는 wheel과 farm 그룹에, 준호는 farm 그룹에 들어 있다. `web`에서 벌어지는 일로 맞는 것은?

```text
%wheel  ALL=(ALL)   ALL
junho   web=(root)  /usr/bin/systemctl restart httpd
%farm   ALL=(root)  NOPASSWD: /usr/bin/tail /var/log/messages
```

1. 준호가 `sudo systemctl restart httpd`를 치면 root의 비밀번호를 묻는다
2. 준호가 `sudo systemctl stop httpd`를 치면 거절된다
3. 준호가 `sudo tail /var/log/messages`를 치면 준호의 비밀번호를 묻는다
4. 소라가 `sudo`로 쓸 수 있는 명령은 `tail` 하나뿐이다

답: 2

둘째 줄이 준호에게 허락한 것은 `systemctl restart httpd` 하나다. 인자까지 적혀 있으므로 `stop`은 다른 명령으로 보고 거절한다.

1번은 su와 섞은 말이다. sudo가 묻는 것은 언제나 자기 비밀번호다. 3번은 셋째 줄에 `NOPASSWD:`가 있어 비밀번호를 묻지 않는다. 4번의 소라는 wheel 그룹에 들어 있어 첫 줄에 따라 모든 명령을 쓸 수 있다(3절).
:::

::: quiz 예상 필기
다음 설정이 걸린 서버에서 준호의 계정이 이미 잠겨 있다. 준호가 맞는 비밀번호를 넣으면 어떻게 되는가?

```text
auth  required    pam_env.so
auth  required    pam_faillock.so preauth silent
auth  sufficient  pam_unix.so
auth  required    pam_faillock.so authfail
auth  required    pam_deny.so
```

1. 둘째 줄에서 바로 끝나 비밀번호를 묻지 않는다
2. 셋째 줄이 성공하므로 그 자리에서 통과한다
3. 비밀번호를 묻고, 맞게 넣어도 거절한다
4. 맞는 비밀번호라서 잠금이 풀리고 통과한다

답: 3

둘째 줄은 잠긴 것을 알아채 실패하지만 `required`라서 기억만 하고 다음 줄로 간다. 셋째 줄에서 비밀번호를 묻고 맞는 것을 확인해도, 앞에 `required`의 실패가 있으면 `sufficient`는 통과시키지 못한다. 끝까지 내려가 거절된다.

1번은 둘째 줄이 `requisite`일 때의 모습이다. 그러면 비밀번호를 묻지 않으므로 잠긴 계정이라는 것이 드러난다. 2번은 `sufficient`의 조건, 곧 앞의 `required`가 실패하지 않았어야 한다는 것을 빠뜨렸다(4절).
:::

::: quiz 예상 필기
`web`에서는 `pam_wheel`을 켜 두어 wheel 그룹에 든 사람만 `su`를 쓸 수 있다. 소라는 wheel과 farm 그룹에 보조로 들어 있다. 소라를 photo 그룹에도 넣으려고 `usermod -G photo sora`를 쳤다. 다음에 로그인하면 어떻게 되는가?

1. 소라는 wheel, farm, photo에 모두 든다
2. 소라의 기본 그룹이 photo로 바뀐다
3. 명령의 문법이 틀려 아무것도 바뀌지 않는다
4. 소라는 wheel에서 빠져 `su`로 root가 될 수 없다

답: 4

`-G`는 보조 그룹의 목록을 적은 것으로 갈아 끼운다. photo만 적었으니 wheel과 farm에서 빠지고, `su`도 거절된다. 지금 목록에 더하려면 `usermod -aG photo sora`로 적는다. 1번이 바라던 결과인데, 이것은 `-a`를 붙였을 때 나온다.

기본 그룹을 바꾸는 옵션은 소문자 `-g`라서 2번도 아니다. 명령은 오류 없이 끝나기 때문에, 소라는 나중에 `su`를 쓰려다 거절당하고서야 알게 된다(3절).
:::

::: quiz 예상 실기 단답형 3점
계정을 점검하는 명령이다. 빈칸을 채워라.

- UID가 0인 계정의 이름을 모두 뽑는다: `awk -F: '$(ㄱ) == 0 { print $1 }' /etc/passwd`
- 비밀번호 칸이 비어 있는 계정의 이름을 뽑는다: `awk -F: '$(ㄴ) == "" { print $1 }' /etc/shadow`
- 비밀번호를 여러 번 틀려 잠긴 소라의 기록을 지워 풀어 준다: `faillock --user sora` (ㄷ)

답: ㄱ = 3 | $3 / ㄴ = 2 | $2 / ㄷ = --reset | reset

`-F:`가 콜론으로 칸을 나누고 `$` 뒤의 숫자가 칸의 번호다. passwd의 셋째 칸이 UID, shadow의 둘째 칸이 비밀번호의 해시다. 첫 명령에서 root 말고 다른 이름이 나오면 바로 조사한다.

passwd의 둘째 칸을 뒤지면 모두 `x`라서 빈 비밀번호를 찾을 수 없다. 해시가 있는 shadow를 봐야 한다. 옛 시스템의 `pam_tally2`도 푸는 옵션의 이름은 `--reset`으로 같았다(4절, 5절).
:::

::: quiz 예상 실기 서술형 12점
어느 회사에서는 관리자 세 사람이 root의 비밀번호를 함께 알고, 저마다 자기 계정으로 들어와 `su -`로 root가 되어 일한다. 물음에 답하라.

1. 이 방식의 문제를 두 가지 쓰라.
2. sudo로 바꾸면 비밀번호와 권한과 기록이 어떻게 달라지는지 쓰라.
3. 웹 서버를 맡은 계정 `webop`이 서버 `www`에서 root의 권한으로 `/usr/bin/systemctl restart httpd`만 쓸 수 있게 하는 sudoers의 줄을 쓰고, 이 파일을 고칠 때 쓰는 명령과 까닭을 쓰라.

답: 서술

1. 첫째, root의 비밀번호를 여럿이 알고 있어 새기 쉽고, 한 사람이 그만둘 때마다 바꿔 나머지에게 다시 알려야 한다. 둘째, `su`로 root가 된 다음에 한 일은 모두 root의 이름으로 남아, 세 사람 가운데 누가 어떤 명령을 실행했는지 가리기 어렵다.
2. 비밀번호는 root의 것이 아니라 자기 것을 넣으므로 root의 비밀번호를 여럿이 알 필요가 없다. 권한은 셸 전체가 아니라 사람마다 허락한 명령으로 좁힐 수 있다. 기록은 누가 어떤 명령을 실행했는지, 거절된 시도까지 남는다.
3. `webop www=(root) /usr/bin/systemctl restart httpd`. `visudo`로 고친다. 저장하기 전에 문법을 확인해 주므로, 문법이 깨져 아무도 sudo를 쓰지 못하게 되는 일을 막는다.

채점 기준(4점씩)

- 1번: root의 비밀번호를 여럿이 안다, 필요보다 넓은 셸 전체를 얻는다, 누가 했는지 가리기 어렵다 가운데 둘을 썼다. 하나만 쓰면 2점이다.
- 2번: 자기 비밀번호, 명령마다 허락, 명령마다 기록의 셋을 썼다. 하나를 빠뜨리면 2점이다.
- 3번: sudoers의 줄을 사용자, 호스트, 실행할 사용자, 명령의 차례로 맞게 쓰고, `visudo`가 문법을 확인해 준다고 썼다. 줄만 맞으면 2점이다.
:::

::: quiz 예상 실기 실무형 16점
어느 서버의 계정 파일에서 뽑은 것이다. 해시는 가운데를 줄였다. 서로 다른 보안 문제를 네 가지 찾아, 저마다 근거가 되는 파일과 칸, 그리고 조치를 쓰라.

```text
[/etc/passwd]
root:x:0:0:root:/root:/bin/bash
sora:x:1001:1001:Sora:/home/sora:/bin/bash
guest:x:1006:1006::/home/guest:/bin/bash
backup:x:0:1004::/var/backup:/bin/bash
cam02:x:1001:1007::/home/cam02:/bin/bash
deliver:x:1012:1012::/home/deliver:/bin/bash
apache:x:48:48:Apache:/usr/share/httpd:/sbin/nologin

[/etc/shadow]
root:$6$kQ2v…$9sLm…:20750:1:90:7:::
sora:$6$TJe4…$fd8o…:20790:1:90:7:::
guest::20760:1:90:7:::
backup:$6$Rmuo…$hOgS…:20745:1:90:7:::
cam02:$6$4DM8…$7Lch…:20771:1:90:7:::
deliver:$1$k3Jd…$m.Sz…:20733:1:90:7:::
apache:!!:20300::::::
```

답: 서술

1. `backup`은 `/etc/passwd`의 셋째 칸(UID)이 0이라 이름만 다를 뿐 root다. 누가 만들었는지 조사하고, 필요 없으면 지운다. 백업에 꼭 필요한 계정이면 0이 아닌 새 UID를 준다.
2. `guest`는 `/etc/shadow`의 둘째 칸이 비어 있어 비밀번호 없이 들어올 수 있다. 쓰지 않으면 지우고, 쓴다면 비밀번호를 정하고 PAM의 `nullok`을 뺀다.
3. `cam02`는 `/etc/passwd`의 셋째 칸이 1001로 `sora`와 같다. 시스템이 둘을 한 사람으로 보아 서로의 파일을 고칠 수 있고, 누가 했는지 가릴 수 없다. 겹치지 않는 UID를 새로 주고 파일의 소유자를 맞춘다.
4. `deliver`는 `/etc/shadow`의 둘째 칸이 `$1$`로 시작해 MD5로 저장돼 있다. 새 비밀번호의 알고리즘이 SHA-512나 yescrypt인지 확인하고 비밀번호를 다시 정하게 한다. 설정만 바꿔서는 저장된 해시가 바뀌지 않는다.

채점 기준(4점씩)

- `backup`: UID가 0이라는 근거와, 조사한 뒤 지우거나 UID를 바꾸는 조치를 썼다.
- `guest`: shadow의 비밀번호 칸이 비었다는 근거와, 비밀번호를 정하거나 지우는 조치를 썼다.
- `cam02`: `sora`와 UID가 같다는 근거와, 새 UID를 주는 조치를 썼다.
- `deliver`: `$1$`이 MD5라는 근거와, SHA-2 이상으로 비밀번호를 다시 정하게 하는 조치를 썼다.

기준마다 근거가 2점, 조치가 2점이다. `apache`는 문제가 아니므로 꼽아도 점수가 없다. 둘째 칸의 `!!`는 맞는 비밀번호가 없다는 뜻이고, 셸도 `/sbin/nologin`이라 사람이 로그인할 수 없다.
:::

## 다음 챕터

[유닉스 서버 운영](/study/infosec-engineer/34-unix-services)에서는 뒤에서 도는 서비스와 예약 작업을 읽고, 옛 서비스와 파일 서버를 어떤 설정으로 잠그는지 본다.
