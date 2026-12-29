---
title: "컨테이너의 속: 네임스페이스와 cgroup"
description: "컨테이너를 둘러싼 칸막이를 안과 밖에서 들여다본다. 무엇이 보이는지를 나누는 리눅스 네임스페이스, 얼마나 쓰는지를 나누는 cgroup, 한도를 넘겼을 때 생기는 일을 실제 출력으로 따라간다."
date: 2026-12-24
tags: [도커, 컨테이너, 리눅스 네임스페이스, cgroup, OOMKilled]
prev: /study/kubernetes/02-first-container
next: /study/kubernetes/04-image-layers
---

# 컨테이너의 속: 네임스페이스와 cgroup

## 면접 질문

::: details Q1. (기본) 컨테이너가 격리된다는 것은 무엇이 무엇을 나누는 일인가?
리눅스 커널이 두 가지를 나눈다. 리눅스 네임스페이스는 프로세스에게 무엇이 보이는지를 나눠서, 컨테이너 안에서는 자기 프로세스와 자기 주소와 자기 파일만 보인다. cgroup은 얼마나 쓸 수 있는지를 나눠서, 그 묶음이 쓰는 CPU와 메모리를 세고 한도를 지키게 한다. 둘은 따로 논다. 도커는 앞의 것을 늘 나누지만 뒤의 한도는 옵션으로 줄 때만 건다.
:::

::: details Q2. (기본) CPU 한도를 넘는 것과 메모리 한도를 넘는 것은 어떻게 다른가?
CPU는 느려지고 메모리는 죽는다. CPU를 한도만큼 쓰면 커널이 다음 주기까지 세워 두었다가 다시 돌린다. 메모리는 이미 쓰고 있는 것을 잠깐 빼앗았다 돌려줄 수 없으므로, 비울 것을 비우고도 모자라면 프로세스를 죽인다. 느려진 것은 `cpu.stat`의 `nr_throttled`로, 죽은 것은 종료 코드 137과 `OOMKilled`로 확인한다.
:::

::: details Q3. (기본) 컨테이너가 137로 끝났는데 로그에는 아무 말도 없다. 무엇부터 보는가?
137은 128에 9번 신호를 더한 값으로, 앱이 스스로 끝난 것이 아니라 강제로 끝났다는 뜻이다. 앱은 마지막 말을 남길 틈이 없으니 로그가 비어 있는 것이 정상이다. `docker inspect`로 `OOMKilled`를 보고, `true`면 메모리 한도를 넘긴 것이다. `false`면 `docker stop`이 10초를 기다리다 강제로 끝낸 것은 아닌지 살핀다.
:::

::: details Q4. (심화) 컨테이너 안의 root는 서버의 root와 같은가?
사용자 번호는 같은 0번이다. 도커는 리눅스의 user 네임스페이스를 기본으로 나누지 않기 때문이다. 다만 힘은 같지 않다. root의 권한을 41가지로 쪼갠 가운데 14가지만 주고, 위험한 시스템 콜은 seccomp로 막는다. `--privileged`를 붙이면 이 단속이 모두 풀려 서버의 root와 다름없어진다. 그래서 앱은 처음부터 root가 아닌 사용자로 돌리는 것이 좋다.
:::

::: details Q5. (심화) 컨테이너에 메모리를 512MB만 주었는데 안에서 `free`를 치면 16GB로 나온다. 왜 그런가?
`free`가 읽는 값은 커널이 서버 전체를 두고 적어 둔 것이고, 리눅스 네임스페이스는 이 값을 나누지 않기 때문이다. 한도는 cgroup의 `memory.max`에 따로 적혀 있다. 그래서 서버의 메모리를 보고 자기 몫을 정하는 프로그램은 한도보다 크게 잡았다가 죽을 수 있다. CPU 수를 알려 주는 `nproc`도 마찬가지로 서버의 것을 보여 준다.
:::

::: info 학습 목표
- 컨테이너의 프로세스를 안과 밖에서 찾아, 같은 프로세스에 번호가 둘인 까닭을 설명할 수 있다.
- 도커가 나누는 리눅스 네임스페이스와 나누지 않는 것을 가려내고, 거기서 생기는 결과를 말할 수 있다.
- CPU와 메모리의 한도를 걸고, 걸린 값을 cgroup 파일에서 읽을 수 있다.
- 느려진 컨테이너와 죽은 컨테이너를 보고 한도 때문인지 진단할 수 있다.
- `--privileged`와 도커 소켓이 왜 위험한지 설명할 수 있다.
:::

소라에게는 지난달 말일에 겪은 일이 마음에 걸려 있다. 결산을 돌리던 장부 프로그램이 서버의 메모리를 모두 써 버렸다. 같은 서버에 있던 farm-api까지 느려져서, 민지는 "앞들 논 물 대기"를 적고 저장을 누른 채 1분 넘게 기다려야 했다.

둘을 컨테이너로 나눠 담으면 이런 일이 없어질까. 1장에서 컨테이너는 커널이 칸막이를 둘러쳐 준 프로세스라고 했다. 칸막이라는 말만 들으면 옆집에서 무슨 짓을 해도 괜찮을 것 같다. 그런데 2장에서 `docker run`을 여러 번 치는 동안 메모리를 얼마까지 쓰라고 정해 준 적은 한 번도 없었다. 앱을 옮기기 전에 이 칸막이가 무엇을 막고 무엇을 막지 못하는지, 컨테이너 하나를 띄워 안과 밖에서 들여다보기로 했다.

## 1. 컨테이너 안의 1번 프로세스

한 시간 동안 잠만 자는 컨테이너를 띄우고, 그 안에서 프로세스 목록을 뽑는다.

```bash
docker run -d --name box alpine:3 sleep 3600
docker exec box ps
```

```text
84b942963581aa233288a92c0661cadb393b80b0c25e8e843d5c0d021940c50b

PID   USER     TIME  COMMAND
    1 root      0:00 sleep 3600
    6 root      0:00 ps
```

둘뿐이다. 하나는 방금 띄운 `sleep`이고 다른 하나는 목록을 보려고 친 `ps` 자신이다. 눈여겨볼 것은 `sleep`의 번호다. 리눅스에서 1번은 컴퓨터가 켜질 때 가장 먼저 뜨는 프로세스의 번호다. 그 자리에 `sleep`이 앉아 있으니, 이 안에서 보면 `sleep` 하나를 돌리려고 켠 컴퓨터 같다.

그런데 1장에서 서버의 프로세스 목록을 뽑았을 때는 컨테이너의 farm-api가 다른 프로그램들 사이에 섞여 있었다. 번호도 1번이 아니라 11332번이었다. `sleep`도 밖에서 찾아보자. `docker top`은 컨테이너에 든 프로세스를 서버 쪽에서 본 모습으로 보여 준다.

```bash
docker top box
```

```text
UID    PID      PPID     …   CMD
root   111700   111661   …   sleep 3600
```

밖에서는 111700번이다. 이 번호는 띄울 때마다 다르다. 혹시 `sleep`이 두 개 떠 있는 것은 아닐까. 리눅스는 프로세스마다 `/proc/번호` 폴더에 그 프로세스의 사정을 적어 두므로, 거기서 111700번의 것을 읽으면 알 수 있다. 자기 화면에서는 방금 나온 번호를 넣는다.

```bash
docker run --rm --pid=host alpine:3 grep -E '^(Name|NSpid)' /proc/111700/status
```

```text
Name:	sleep
NSpid:	111700	1
```

`NSpid` 줄에 번호 둘이 나란히 있다. 프로세스는 하나이고, 밖에서 부르는 번호와 안에서 부르는 번호가 따로 있는 것이다. 명령에 붙인 `--pid=host`는 이 컨테이너에게만 서버의 프로세스를 모두 보여 주라는 옵션이다. 컨테이너를 돌리는 서버를 호스트(host)라고 부르기 때문에 이런 이름이 붙었다. 맥에서는 숨어 있는 리눅스 가상 머신이 호스트다. 그래서 맥에서 `ps`를 치면 찾을 수 없던 `sleep`이 이 방법으로는 나온다.

![서버의 프로세스 목록에서 111700번인 sleep이 컨테이너 box 안에서는 1번으로 보이는 모습](/images/study-kubernetes/03-two-pids-light.png)
![서버의 프로세스 목록에서 111700번인 sleep이 컨테이너 box 안에서는 1번으로 보이는 모습](/images/study-kubernetes/03-two-pids-dark.png)

밖에서는 안이 훤히 보이고, 안에서는 밖이 보이지 않는다. 같은 때에 `--pid=host`로 세어 보니 실습 서버에는 프로세스가 300개 넘게 떠 있었다. `box`가 그 가운데 자기 것밖에 못 본 것은 나머지가 없어서가 아니라 커널이 보여 주지 않아서다.

## 2. 보이는 것을 나누기

커널이 가려 주는 것은 프로세스만이 아니다. `box`에게 이름과 주소와 파일을 물어본다.

```bash
docker exec box hostname
docker exec box ip -4 addr show eth0
docker exec box ls /
```

```text
84b942963581

2: eth0@if626: <BROADCAST,MULTICAST,UP,LOWER_UP,M-DOWN> mtu 1500 …
    inet 172.17.0.4/16 …

bin
dev
etc
…
```

호스트 이름은 서버의 것이 아니라 컨테이너 ID의 앞 열두 자리다. 주소도 서버의 것과 다르고, 파일은 알파인 이미지에 든 것들이다. 이렇게 프로세스마다 시스템의 어느 부분을 보여 줄지 나눠 두는 커널의 기능이 **리눅스 네임스페이스**(Linux namespace)다. 칸을 여러 개 만들어 두고, 같은 칸에 든 프로세스끼리만 같은 것을 보게 한다. 쿠버네티스에도 네임스페이스라는 말이 나오지만 전혀 다른 것이다. 그래서 이 스터디에서 커널의 것은 늘 앞에 "리눅스"를 붙여 부른다.

칸은 한 가지가 아니다. 프로세스 번호를 나누는 칸, 주소를 나누는 칸이 저마다 따로 있고, 리눅스에는 모두 [여덟 가지](https://man7.org/linux/man-pages/man7/namespaces.7.html)가 있다. 어떤 프로세스가 어느 칸에 들었는지는 `/proc` 아래에 번호로 적혀 있다. `box`의 것과 서버의 1번 프로세스의 것을 차례로 읽는다.

```bash
docker exec box ls -l /proc/self/ns
docker run --rm --privileged --pid=host alpine:3 ls -l /proc/1/ns
```

둘째 명령에 붙은 `--privileged`는 서버의 1번 프로세스까지 들여다볼 힘을 주는 옵션인데, 5절에서 다시 만난다. 나온 출력에서 번호만 뽑아 나란히 놓았다. 번호 자체는 컴퓨터마다 다르니 같은지 다른지만 본다. 같으면 한 칸에 있는 것이다.

| 리눅스 네임스페이스 | 나누는 것 | 서버의 1번 | `box` |
|---|---|---:|---:|
| pid | 프로세스 번호 | 4026531836 | 4026532889 |
| net | 주소와 포트 | 4026531840 | 4026532896 |
| mnt | 파일 시스템 | 4026531841 | 4026532886 |
| uts | 호스트 이름 | 4026531838 | 4026532887 |
| ipc | 함께 쓰는 메모리 | 4026531839 | 4026532888 |
| cgroup | cgroup의 경로 | 4026531835 | 4026532895 |
| user | 사용자 번호 | 4026531837 | 4026531837 |
| time | 켜진 뒤 흐른 시간 | 4026531834 | 4026531834 |

위의 여섯은 번호가 다르다. 도커가 `box`를 띄우면서 칸을 새로 만들어 준 것들이다. ipc가 나누는 것은 프로세스끼리 말을 주고받으려고 함께 쓰는 메모리이고, cgroup은 3절에서 볼 폴더의 자리다. 아래의 둘은 번호가 같으니 서버와 한 칸을 쓴다.

그 가운데 user는 기억해 둘 만하다. 사용자 번호를 나누지 않았으므로 컨테이너 안의 root는 서버에서도 똑같은 0번 사용자다. `docker top`의 `UID` 칸에 `root`가 찍힌 것이 그 표시다. 안의 root를 밖에서는 힘없는 사용자로 바꿔 주는 [설정](https://docs.docker.com/engine/security/userns-remap/)도 있지만 따로 켜야 한다. 이것이 무슨 뜻인지는 5절에서 이어진다.

time은 도커의 판에 따라 다르다. 이 출력을 낸 도커는 29.2라서 한 칸을 쓰고, [29.5부터](https://docs.docker.com/engine/release-notes/29/)는 이것도 컨테이너마다 나눈다. 나뉘는 것은 켜진 뒤로 흐른 시간뿐이고 지금이 몇 시인지는 나누지 않는다.

### 칸을 골라서 함께 쓰기

칸이 종류마다 따로라면 하나만 골라 함께 쓸 수도 있다. 1절의 `--pid=host`가 바로 그것이었다. 파일과 주소는 자기 칸을 쓰면서 프로세스 번호만 서버의 칸을 쓰게 했다. 서버 대신 다른 컨테이너의 칸을 가리켜도 된다. `side`를 띄우면서 주소와 프로세스는 `box`의 칸을 쓰게 해 본다.

```bash
docker run -d --name side --network container:box --pid container:box alpine:3 sleep 1800
docker exec side ps
docker exec side touch /hello
docker exec box ls /hello
```

```text
06fb4ef508bb345e7cb474f2ed6373cf4aff64dd6e0514521f38da3ca6cbb855

PID   USER     TIME  COMMAND
    1 root      0:00 sleep 3600
   35 root      0:00 sleep 1800
   41 root      0:00 ps

ls: /hello: No such file or directory
```

`side` 안에서 `box`의 `sleep 3600`이 1번으로 보인다. 자기가 띄운 `sleep 1800`은 35번이다. 프로세스는 이렇게 한 방에 있는데, `side`가 만든 파일은 `box`에 없다. mnt는 함께 쓰라고 하지 않았기 때문이다. 쿠버네티스가 컨테이너 여럿을 묶어 파드 하나로 만들 때 쓰는 방법이 이것이다. 어느 칸을 함께 쓰고 어느 칸을 따로 두는지는 [17장](/study/kubernetes/17-pod)에서 확인한다.

## 3. 쓸 수 있는 양을 나누기

이제 소라의 질문으로 돌아가 보자. 장부와 farm-api를 컨테이너에 나눠 담으면 둘은 서로를 보지 못한다. 하지만 지난달의 장부도 farm-api를 보고 괴롭힌 것이 아니었다. 자기 일을 하느라 메모리를 다 썼을 뿐이다. 보이지 않는다고 덜 쓰는 것은 아니다. `box`가 얼마까지 쓸 수 있는지 안에서 읽어 본다. `grep .`은 파일의 내용을 이름과 함께 보여 주는 요령이다.

```bash
docker exec box sh -c 'cd /sys/fs/cgroup; grep . cpu.max memory.max pids.max'
```

```text
cpu.max:max 100000
memory.max:max
pids.max:max
```

셋 다 `max`, 곧 한도가 없다. `box`는 마음만 먹으면 서버의 메모리를 모두 쓸 수 있다. 컨테이너에 담기만 해서는 지난달의 일이 그대로 되풀이된다.

지금 읽은 것이 **cgroup**(control group)의 파일이다. 커널은 프로세스들을 묶음으로 나누고, 묶음마다 CPU와 메모리를 얼마나 썼는지 세면서 한도를 지키게 한다. 묶음 하나가 `/sys/fs/cgroup` 아래의 폴더 하나이고, 한도는 그 안의 파일에 숫자로 적는다. 도커는 컨테이너마다 묶음을 하나씩 만든다. 이번에는 한도를 주어 띄우고 같은 파일을 읽는다.

```bash
docker run -d --name capped --memory 64m --cpus 0.5 --pids-limit 100 alpine:3 sleep 3600
docker exec capped sh -c 'cd /sys/fs/cgroup; grep . cpu.max memory.max pids.max'
```

```text
81183c959ded2fb9f139ce0f700153c68076f0298ec5d70364705a6b2f7a58f2

cpu.max:50000 100000
memory.max:67108864
pids.max:100
```

옵션 셋이 파일 셋에 그대로 적혔다. `memory.max`는 쓸 수 있는 메모리다. 64MB를 바이트로 적으면 64 곱하기 1024 곱하기 1024, 곧 67108864가 된다. `pids.max`는 동시에 띄울 수 있는 프로세스의 수다. `cpu.max`만 숫자가 둘인데, 단위는 백만분의 1초다. 뒤의 100000이 한 주기의 길이이고 앞의 50000이 그 안에서 쓸 수 있는 시간이다. 0.1초마다 0.05초씩이니 CPU를 반 개 쓰는 셈이다.

숫자를 적은 것은 도커지만 지키는 것은 커널이다. 그래서 컨테이너가 도는 중에도 숫자만 바꾸면 한도가 바뀐다.

```bash
docker update --memory 100m capped
docker exec capped cat /sys/fs/cgroup/memory.max
```

```text
capped

104857600
```

다시 띄우지 않았는데 100MB가 되었다. 안에서 이 파일을 고쳐 한도를 풀 수는 없다. 컨테이너에게는 읽기만 되도록 붙여 두었기 때문에 `Read-only file system`이라며 거절한다. 쿠버네티스에 적는 한도도 끝에 가면 컨테이너가 도는 서버의 이 파일에 적힌다. 그 이야기는 [25장](/study/kubernetes/25-requests-limits)이 이어받는다.

![컨테이너를 네임스페이스와 cgroup이 감싸고, 그 아래의 커널을 모든 컨테이너가 함께 쓰는 모습](/images/study-kubernetes/03-two-walls-light.png)
![컨테이너를 네임스페이스와 cgroup이 감싸고, 그 아래의 커널을 모든 컨테이너가 함께 쓰는 모습](/images/study-kubernetes/03-two-walls-dark.png)

칸막이는 이렇게 두 가지였다. 리눅스 네임스페이스는 무엇이 보이는지를 나누고, cgroup은 얼마나 쓰는지를 나눈다. 앞의 것은 도커가 늘 쳐 주지만 뒤의 것은 우리가 숫자를 줄 때만 생긴다.

### free와 nproc은 서버를 보여 준다

둘이 따로라서 생기는 함정이 하나 있다. 한도를 건 `capped` 안에서 메모리와 CPU가 얼마나 되는지 흔히 쓰는 명령으로 물어본다.

```bash
docker exec capped sh -c 'free -m | head -2; nproc'
```

```text
              total        used        free      shared  buff/cache   available
Mem:           3906        2929          91         135         886         671
4
```

100MB만 쓸 수 있는데 `free`는 3906MB가 있다고 하고, CPU를 반 개만 받았는데 `nproc`은 4개라고 한다. 두 명령이 읽는 것은 서버 전체의 값이고, 리눅스 네임스페이스 여덟 가지 가운데 이 값을 나누는 것은 없다. 프로그램도 같은 곳을 본다. 메모리가 4GB라고 믿고 1GB를 캐시로 잡거나, CPU가 넷인 줄 알고 일꾼을 넷 띄우는 식이다. 요즘의 자바처럼 cgroup 파일을 읽어 맞추는 것도 있지만 모두 그렇지는 않다. 컨테이너의 한도가 궁금하면 `free`가 아니라 `/sys/fs/cgroup`을 본다.

오래된 서버에서는 파일 이름이 이 장과 다를 수 있다. cgroup의 옛 판(v1)을 쓰는 곳이다. `docker info`에 `Cgroup Version: 2`라고 나오면 이 장과 같다. v1은 사라지는 중이어서, 쿠버네티스는 1.35부터 v1을 쓰는 서버에서 [기본으로 뜨지 않는다](https://kubernetes.io/docs/concepts/architecture/cgroups/).

## 4. 한도를 넘으면

숫자는 적었으니 정말 지키는지 넘겨 볼 차례다.

### CPU는 느려진다

1부터 300만까지 세는 일을 시키고 걸린 시간을 잰다. 끝나면 `cpu.stat`에서 두 줄을 읽는다. `--cpus`만 바꿔 세 번 돌렸는데, 아래는 0.2로 돌린 것이다.

```bash
docker run --rm --cpus 0.2 alpine:3 sh -c 'time seq 3000000 > /dev/null; grep -m2 nr_ /sys/fs/cgroup/cpu.stat'
```

```text
real	0m 1.51s
user	0m 0.31s
sys	0m 0.00s
nr_periods 16
nr_throttled 15
```

`real`은 시계로 잰 시간이고 `user`와 `sys`는 CPU를 실제로 쓴 시간이다. CPU는 0.31초만 썼는데 1.51초가 걸렸다. 나머지 1.2초는 서 있던 시간이다. `nr_periods`는 지나간 주기의 수, `nr_throttled`는 그 가운데 몫을 다 써서 멈춰 세워진 주기의 수다. 이렇게 커널이 세워 두는 일을 **스로틀링**(throttling)이라고 한다. 세 번의 결과를 모으면 한도를 줄인 만큼 시간이 늘어난다. 몇 초인지는 컴퓨터마다 다르니 셋의 비율만 본다.

| `--cpus` | 걸린 시간 | 멈춘 주기 / 전체 |
|---:|---:|---:|
| 1 | 0.31초 | 0 / 3 |
| 0.5 | 0.56초 | 6 / 6 |
| 0.2 | 1.51초 | 15 / 16 |

![CPU 한도가 0.5일 때 0.1초 주기마다 앞의 0.05초만 돌고 나머지는 멈춰 있는 모습](/images/study-kubernetes/03-cpu-throttle-light.png)
![CPU 한도가 0.5일 때 0.1초 주기마다 앞의 0.05초만 돌고 나머지는 멈춰 있는 모습](/images/study-kubernetes/03-cpu-throttle-dark.png)

그림의 위쪽이 한도가 없을 때이고 아래쪽이 `--cpus 0.5`일 때다. 하는 일의 양은 같은데 주기마다 끊기니 끝나는 때가 밀린다. 앱은 멀쩡히 돌고 오류도 남기지 않는다. 그저 대답이 늦어질 뿐이라 까닭을 찾기 어렵다. 이유 없이 느린 컨테이너가 있으면 `nr_throttled`가 늘고 있는지부터 본다.

### 메모리는 죽는다

CPU는 다음 주기에 다시 나눠 주면 되지만 메모리는 그럴 수 없다. 프로그램이 이미 값을 적어 둔 메모리를 잠깐 빼앗았다가 돌려줄 방법이 없기 때문이다. 그래서 커널은 한도에 닿으면 [비워도 되는 것부터 비우고](https://docs.kernel.org/admin-guide/cgroup-v2.html), 그래도 모자라면 그 묶음에서 프로세스를 골라 죽인다. 64MB만 준 컨테이너에서 100MB를 한 번에 쥐어 본다. `dd`는 자료를 옮겨 적는 명령이고, `bs=100M`은 한 번에 옮길 100MB를 메모리에 올려 두라는 뜻이다.

```bash
docker run --name big --memory 64m alpine:3 dd if=/dev/zero of=/dev/null bs=100M count=1
docker ps -a --filter name=big
docker logs big
docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' big
```

```text
CONTAINER ID   IMAGE      COMMAND                  …   STATUS                                 …   NAMES
13d8f294d949   alpine:3   "dd if=/dev/zero of=…"   …   Exited (137) Less than a second ago   …   big

137 true
```

첫 명령은 아무 말 없이 끝났고 로그도 비어 있다. 2장에서 본 종료 코드 137이다. 128에 9를 더한 값이고, 9번 신호는 묻지 않고 끝내라는 신호다. 앱은 마지막 말을 남길 틈도 없이 사라진다. 그래서 메모리로 죽은 컨테이너는 로그를 아무리 뒤져도 까닭이 나오지 않는다. 답은 `docker inspect`에 있다. `OOMKilled`의 OOM은 메모리가 바닥났다(out of memory)는 말을 줄인 것이고, `true`면 커널이 메모리 때문에 죽인 것이다.

같은 일이 이렇게 보일 때도 있다. 이번에는 셸을 먼저 띄우고 그 셸이 `dd`를 부르게 한다.

```bash
docker run --name half --memory 64m alpine:3 sh -c 'dd if=/dev/zero of=/dev/null bs=100M count=1; echo "dd: $?"'
docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' half
```

```text
Killed
dd: 137

0 true
```

`dd`는 137로 죽었는데 컨테이너의 종료 코드는 0이다. 커널이 죽인 것은 메모리를 쥔 `dd`이고, 주 프로세스인 셸은 살아남아 할 일을 마치고 탈 없이 끝났다. 웹 서버처럼 주 프로세스가 일꾼 여럿을 거느리는 앱에서도 이런 일이 생긴다. 컨테이너는 계속 떠 있는데 일꾼이 하나씩 죽어 나가고, 요청 몇 개만 이유 없이 끊긴다. 137이 보이지 않아도 `OOMKilled`를 확인하는 까닭이다.

실습 서버에는 스왑이 없어서 곧바로 죽었다. 스왑은 메모리가 모자랄 때 디스크를 대신 쓰는 자리다. 스왑이 켜진 서버에서는 `--memory`만 주면 [같은 양의 스왑을 더](https://docs.docker.com/engine/containers/resource_constraints/) 쓸 수 있어서, 죽기 전에 먼저 몹시 느려진다.

### 프로세스는 더 뜨지 못한다

남은 하나는 `pids.max`다. 다섯까지만 허락하고 여섯을 더 띄워 본다.

```bash
docker run --rm --pids-limit 5 alpine:3 sh -c 'for i in 1 2 3 4 5 6; do sleep 1 & done; wait'
```

```text
sh: line 0: can't fork: Resource temporarily unavailable
```

이번에는 죽지도 느려지지도 않고, 새 프로세스를 만들지 못한다는 오류가 돌아왔다. 잘못 짠 스크립트가 프로세스를 끝없이 낳을 때 서버까지 번지는 것을 이 한도가 막아 준다.

소라의 질문에는 이제 답할 수 있다. 장부를 컨테이너에 담기만 해서는 달라지지 않는다. 담으면서 `--memory`를 주면, 결산이 메모리를 넘기는 날 죽는 것은 장부 하나이고 farm-api는 하던 일을 계속한다. 얼마를 주어야 하는지는 재 보고 정한다. 그 방법은 25장에 있다.

## 5. 격리가 약한 곳

두 칸막이는 모두 커널이 쳐 준 것이다. 그 커널은 서버와 모든 컨테이너가 함께 쓴다. 그래서 커널에 구멍이 나면 칸막이도 함께 뚫린다. 2026년 봄에도 커널의 암호 기능에 있던 구멍 하나로 컨테이너 안에서 권한을 올릴 수 있다는 것이 알려졌다. 도커는 [29.4.2에서](https://docs.docker.com/engine/release-notes/29/) 컨테이너가 그 기능에 다가가는 길을 기본으로 막았다. 커널을 고친 새 판이 나와도 컨테이너의 이미지를 다시 받는 것으로는 소용이 없다. 서버의 커널을 올려야 한다.

커널이 멀쩡해도 조심할 곳이 있다. 2절에서 컨테이너의 root가 서버의 root와 같은 0번이라고 했다. 그러면 안에서 무엇이든 할 수 있을까. 메모리로 만든 디스크를 하나 붙여 보고, 가짜 네트워크 장치도 하나 만들어 본다. 둘 다 서버의 root라면 늘 되는 일이다.

```bash
docker exec box mount -t tmpfs none /mnt
docker exec box ip link add dummy0 type dummy
```

```text
mount: permission denied (are you root?)
ip: RTNETLINK answers: Operation not permitted
```

root인데도 거절당했다. 리눅스는 root가 할 수 있는 일을 [권한(capability)](https://man7.org/linux/man-pages/man7/capabilities.7.html)이라는 조각으로 나눠 두었다. 실습 서버의 커널에는 41가지가 있는데, 도커는 그 가운데 14가지만 쥐여 준다. 파일의 주인을 바꾸는 것은 되지만 디스크를 붙이는 것은 안 되는 식이다. 여기에 더해 프로그램이 커널에게 하는 부탁(시스템 콜) 가운데 [위험한 것 마흔 개 남짓을](https://docs.docker.com/engine/security/seccomp/) 아예 받지 않게 한다. 이 거름망의 이름이 seccomp다. 도커는 기본으로 켜 주지만 쿠버네티스는 저절로 켜 주지 않으므로 [45장](/study/kubernetes/45-pod-security)에서 직접 켠다.

### 단속을 모두 푸는 옵션

그런데 이 단속을 한 번에 푸는 옵션이 있다. 앞에서 서버의 1번 프로세스를 들여다볼 때 썼던 `--privileged`다. 같은 일을 옵션 없이 한 번, 붙여서 한 번 해 본다. `/dev`는 장치가 파일로 나와 있는 폴더다.

```bash
docker run --rm alpine:3 sh -c 'ls /dev | wc -l; mount -t tmpfs none /mnt && echo mounted'
docker run --rm --privileged alpine:3 sh -c 'ls /dev | wc -l; mount -t tmpfs none /mnt && echo mounted'
```

```text
15
mount: permission denied (are you root?)

191
mounted
```

막혔던 일이 되고, 보이는 장치는 15개에서 191개로 늘었다. 늘어난 것 가운데에는 서버의 디스크도 있다. 권한 41가지를 모두 쥐고 seccomp도 꺼진 0번 사용자가 서버의 디스크까지 보고 있으니, 이 컨테이너 안의 root는 서버의 root와 다름없다. 인터넷에서 "안 되면 `--privileged`를 붙여라"라는 글을 자주 만나지만, 풀어야 할 것은 대개 권한 하나다. 그때는 `--cap-add`로 모자란 하나만 더한다.

### 도커 소켓을 쥐여 주는 것

옵션 이름만 보고는 위험을 알아채기 어려운 것도 있다. 빌드 도구나 컨테이너 관리 화면의 설치 안내에서 `-v /var/run/docker.sock:/var/run/docker.sock`이라는 줄을 자주 본다. `-v`는 쌍점 앞에 적은 서버의 파일을 컨테이너 안의 뒤 경로에 그대로 붙여 주는 옵션이고, 자세한 것은 [8장](/study/kubernetes/08-volumes)에서 배운다. 그러니 이 줄은 서버의 `docker.sock`을 컨테이너에게도 쥐여 주라는 말이다. 이 파일이 도커 소켓이다. 2장에서 `docker` 명령은 부탁을 전하기만 하고 일은 도커 엔진이 한다고 했는데, 그 부탁이 들어가는 문이 이것이다.

도커 엔진은 보통 root로 돌면서, 부탁한 사람이 누구인지 가리지 않고 들어준다. 그러니 이 문을 쥔 컨테이너는 엔진을 시켜 서버에 무엇이든 띄울 수 있다. `--privileged`를 붙인 컨테이너도 띄울 수 있다. 자기 권한이 아무리 적어도 서버의 root를 부리는 것과 같다. 2장에서 `docker` 그룹에 아무나 넣지 말라고 한 까닭도 똑같다. 그 그룹은 이 문을 열 수 있는 사람의 명단이고, 도커의 문서도 [믿을 수 있는 사람에게만](https://docs.docker.com/engine/security/) 도커를 맡기라고 적어 두었다.

앱을 옮기면서 소라가 지키기로 한 것은 셋이다.

- 한도 없이 띄우지 않는다. 메모리 한도는 꼭 준다.
- `--privileged`와 도커 소켓은 왜 필요한지 확인하기 전에는 주지 않는다.
- 앱을 root로 돌리지 않는다. 방법은 [6장](/study/kubernetes/06-small-safe-images)에서 배운다.

우리가 짠 앱을 우리 서버에서 나란히 돌리는 데에는 이만하면 된다. 누가 짰는지 모르는 코드를 돌려야 한다면 커널에 닿는 길을 컨테이너마다 한 겹 더 막아 주는 런타임(컨테이너를 실제로 띄우는 프로그램)이 있고, 이것은 [10장](/study/kubernetes/10-container-runtime)에서 만난다. 다 보았으면 띄워 둔 것을 치운다.

```bash
docker rm -f box side capped big half
```

::: tip 핵심 정리
- 컨테이너는 커널이 두 가지로 칸막이를 친 프로세스다. 리눅스 네임스페이스는 무엇이 보이는지를, cgroup은 얼마나 쓰는지를 나눈다.
- 도커는 보이는 것을 늘 나누지만 한도는 옵션을 줄 때만 건다. 한도 없는 컨테이너는 서버의 메모리를 모두 쓸 수 있다.
- 걸린 한도는 `/sys/fs/cgroup`의 `cpu.max`, `memory.max`, `pids.max`에 있다. `free`와 `nproc`은 서버를 보여 준다.
- CPU 한도를 넘으면 느려지고, 메모리 한도를 넘으면 죽는다. 자식만 죽으면 종료 코드가 137이 아닐 수 있으니 `OOMKilled`를 함께 본다.
- 커널은 하나를 함께 쓴다. `--privileged`와 도커 소켓은 컨테이너에게 서버의 root를 주는 것과 같다.
:::

## 문제로 확인하기

::: quiz 확인
어떤 컨테이너 안에서 한도를 읽었더니 아래와 같았다. CPU를 1초 동안 꽉 채워 써야 끝나는 계산을 이 안에서 하나 돌리면 몇 초쯤 걸리는가?

```text
cpu.max:20000 100000
```

답: 5 | 5초 | 약 5초 | 5초쯤

한 주기는 100000, 곧 0.1초이고 그 안에서 20000만큼, 곧 0.02초를 쓸 수 있다. 1초를 채우려면 주기가 쉰 번 지나야 하니 5초쯤 걸린다. `--cpus 0.2`로 띄운 컨테이너이고, 1초를 0.2로 나눈 값과 같다.

도는 동안 오류는 나지 않는다. 주기마다 몫을 쓰고 멈추기를 되풀이하므로 `nr_throttled`만 늘어난다.
:::

::: quiz 확인
사진을 줄여 주는 앱 `resizer`가 가끔 요청을 떨어뜨린다. 주 프로세스 하나가 일꾼 넷을 거느리는 앱이다. 컨테이너는 사흘째 떠 있고, 로그에는 일꾼을 새로 띄웠다는 줄이 몇 번 있을 뿐이다. 안에서 파일 둘을 읽었더니 아래와 같았다. 가장 먼저 의심할 것은 무엇인가?

```bash
docker exec resizer sh -c 'cd /sys/fs/cgroup; grep . memory.max; grep oom_kill memory.events'
```

```text
268435456
oom_kill 6
```

1. CPU 한도에 걸려 일꾼이 멈춰 서 있다
2. 일꾼이 메모리 한도를 넘겨 커널에게 죽고 있다
3. 띄울 수 있는 프로세스의 수가 모자란다
4. 서버의 메모리가 모자라 컨테이너가 통째로 다시 떴다

답: 2

`oom_kill`은 메모리 한도 때문에 커널이 죽인 프로세스의 수다. 한도는 256MB이고 벌써 여섯이 죽었다. 죽은 것이 일꾼이라 주 프로세스는 살아 있고, 컨테이너도 떠 있는 것처럼 보인다. 큰 사진이 들어온 요청만 떨어졌을 것이다. 한도를 늘리거나 일꾼을 줄인다.

CPU 한도였다면 느려질 뿐 죽지 않는다. 프로세스 수의 한도라면 일꾼을 새로 띄우지 못한다는 오류가 로그에 남았을 것이다. 컨테이너는 사흘째 떠 있으니 다시 뜬 적도 없다.
:::

::: quiz 확인
서버의 컨테이너를 웹 화면으로 관리해 주는 도구를 깔려고 한다. 안내서에는 다음 명령이 적혀 있고, "`--privileged`를 쓰지 않아 안전합니다"라는 설명이 붙어 있다. 바르게 본 것은 무엇인가?

```bash
docker run -d -p 9000:9000 --memory 256m \
  -v /var/run/docker.sock:/var/run/docker.sock example/manager:2.4
```

1. 메모리 한도를 걸었으니 서버에 해를 끼칠 수 없다
2. 권한이 14가지뿐이라 다른 컨테이너를 건드리지 못한다
3. 사용자 번호가 나뉘어 있어 안의 root는 밖에서 힘이 없다
4. 이 화면에 들어온 사람은 서버의 root나 마찬가지다

답: 4

도커 소켓을 쥔 컨테이너는 도커 엔진에 무엇이든 시킬 수 있고, 엔진은 root로 돈다. 권한을 모두 가진 컨테이너를 새로 띄우라고 시킬 수도 있으니, 자기에게 `--privileged`가 없는 것은 아무 보탬이 되지 않는다. 이런 도구를 꼭 써야 한다면 아무나 접속하지 못하게 막고, 만든 곳을 믿을 수 있는지부터 따진다.

메모리 한도는 얼마나 쓰는지를 막을 뿐이다. 사용자 번호는 도커가 기본으로 나누지 않으므로 안의 root는 밖에서도 0번이다.
:::

## 다음 챕터

[이미지는 층으로 쌓인다](/study/kubernetes/04-image-layers)에서는 `box`가 보던 파일이 어디에서 왔는지 따라간다. 이미지 하나로 컨테이너를 여럿 띄워도 파일이 서로 섞이지 않는 까닭과, 같은 이름의 이미지가 어제와 오늘 달라지는 까닭이 거기에 있다.
