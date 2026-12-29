---
title: "도커 아래의 부품들"
description: "오타 하나가 낸 긴 오류를 따라 도커 엔진의 속으로 내려간다. dockerd, containerd, shim, runc가 나눠 맡은 일을 눈으로 확인하고, 쿠버네티스에서 도커가 빠졌다는 말의 뜻과 더 단단히 가두는 런타임까지 본다."
date: 2026-12-24
tags: [도커, 컨테이너 런타임, containerd, runc, OCI, CRI, gVisor]
prev: /study/kubernetes/09-compose
next: /study/kubernetes/11-why-kubernetes
---

# 도커 아래의 부품들

## 면접 질문

::: details Q1. (기본) `docker run`을 치면 컨테이너가 뜨기까지 어떤 프로그램을 거치는가?
`docker` 명령이 도커 엔진인 dockerd에 부탁하고, dockerd는 컨테이너를 띄우는 일을 containerd에 넘긴다. containerd는 컨테이너마다 shim이라는 작은 프로그램을 하나 붙이고, shim이 runc를 부른다. runc는 리눅스 네임스페이스와 cgroup을 차려 앱을 시작시키고 자기는 끝난다. 그 뒤로 앱의 출력을 받고 종료 코드를 거두는 것은 shim이다.
:::

::: details Q2. (기본) OCI 규격은 무엇을 정하고, 있어서 좋은 점은 무엇인가?
이미지의 모양, 컨테이너를 띄우는 법, 레지스트리와 주고받는 법의 셋을 정한다. 이 셋이 정해져 있으니 굽는 도구와 보관하는 곳과 띄우는 프로그램을 저마다 다른 것으로 골라도 맞물린다. 도커로 구운 이미지를 도커가 없는 쿠버네티스 노드가 그대로 띄우는 것도 이 덕분이다.
:::

::: details Q3. (기본) 쿠버네티스에서 도커가 빠졌다고 한다. 도커로 구운 이미지는 다시 구워야 하는가?
다시 굽지 않아도 된다. 1.24에서 빠진 것은 dockershim, 곧 노드가 컨테이너를 띄울 때 도커 엔진에 말을 옮겨 주던 코드다. 이제 노드의 kubelet은 containerd 같은 런타임에 바로 시킨다. 이미지는 OCI 규격이라 그대로 돈다. 손봐야 하는 것은 노드에서 `docker` 명령을 치던 스크립트나 도커 소켓에 붙던 감시 도구다.
:::

::: details Q4. (심화) 도는 컨테이너를 두고 containerd를 다시 시작하면 어떻게 되는가? dockerd라면?
containerd가 꺼져도 컨테이너는 계속 돈다. 앱의 부모가 containerd가 아니라 shim이기 때문이고, 다시 켜진 containerd는 shim을 찾아 이어서 관리한다. dockerd는 다르다. 꺼질 때 컨테이너를 모두 멈추는 것이 기본값이라 앱도 함께 멈춘다. `live-restore`를 켜 두면 dockerd가 없는 동안에도 앱이 돈다.
:::

::: details Q5. (심화) gVisor와 Kata는 보통의 컨테이너와 무엇이 다르고 언제 쓰는가?
보통의 컨테이너는 서버의 커널을 함께 쓰므로 커널에 구멍이 나면 벽도 뚫린다. gVisor는 앱이 커널에 하는 부탁을 커널인 척하는 프로그램이 대신 받게 하고, Kata는 파드마다 가벼운 가상 머신을 띄워 커널을 따로 준다. 그만큼 시스템 콜이 느려지거나 메모리가 더 든다. 그래서 모든 앱에 쓰지 않고, 남이 올린 코드처럼 믿을 수 없는 것을 돌릴 때 골라 쓴다.
:::

::: info 학습 목표
- `docker run`이 거치는 프로그램을 차례로 들고, 저마다 맡은 일을 설명할 수 있다.
- 컨테이너가 뜨지 못했다는 긴 오류에서 어느 층의 일인지 가려낼 수 있다.
- OCI 규격 셋이 정하는 것을 구분하고, 도커로 구운 이미지가 다른 곳에서도 도는 까닭을 설명할 수 있다.
- `docker`가 없는 쿠버네티스 노드에서 `crictl`로 파드와 컨테이너와 로그를 찾을 수 있다.
- 돌릴 코드를 누가 짰는지에 따라 runc, gVisor, Kata 가운데 하나를 고를 수 있다.
:::

::: tip 시작하기 전에
도커 엔진의 속은 리눅스에서만 보인다. 1절과 2절과 5절의 명령은 도커를 깐 리눅스 서버에서 친 것이고, 맥에서 Colima를 쓴다면 `colima ssh`로 가상 머신에 들어가 똑같이 칠 수 있다. 4절의 화면은 [12장](/study/kubernetes/12-first-deploy)에서 만들 클러스터의 노드에서 얻었다. 지금은 읽어 두고 12장을 마친 뒤에 쳐 봐도 된다. 부품을 하나씩 꺼 보는 실험과 gVisor는 시험용으로 따로 띄운 도커 29.10에서 했다. 나머지 출력은 앞 장들과 같은 29.2.1의 것이다. 5절의 Kata는 돌려 보지 못해 공식 문서를 따라 썼다.
:::

9장은 서버가 한 대라서 모자란 것들로 끝났다. 서버를 늘리는 이야기는 11장에서 이어 간다. 그때가 되면 `docker`라는 명령은 뒤로 물러나고, 그 아래에 있던 부품들을 직접 만나게 된다. 그러니 떠나기 전에 잠깐 멈춰, 지금까지 숱하게 친 `docker run` 아래에서 무엇이 움직이고 있었는지 들여다보자.

내려가는 문은 오타 하나가 열어 준다. 소라가 farm-api를 띄우면서 `python`을 `pyhton`으로 잘못 쳤다.

```bash
docker run --rm farm-api:1.0 pyhton app.py
```

한 줄로 길게 나온 것을 쌍점에서 끊어 적으면 이렇다.

```text
docker: Error response from daemon:
  failed to create task for container:
  failed to create shim task:
  OCI runtime create failed:
  runc create failed:
  unable to start container process: error during container init:
  exec: "pyhton": executable file not found in $PATH
```

오타라는 것은 마지막 줄만 봐도 안다. 그런데 그 말 하나를 하는 데 처음 보는 이름이 줄줄이 붙었다. shim은 무엇이고 runc는 또 누구일까.

## 1. docker run이 지나가는 길

이런 오류는 뒤에서부터 읽는다. 맨 안쪽에서 난 일을 바깥으로 전하면서, 전하는 쪽마다 앞에 제 말을 덧붙인 것이라 그렇다. 맨 끝에서 `pyhton`이라는 실행 파일을 찾지 못했다. 그것을 본 runc가 만들기에 실패했다고 했고, shim과 도커 엔진(daemon)이 차례로 그 말을 받아 전했다. 거꾸로 보면 소라의 부탁이 내려간 길이 그대로 적혀 있는 셈이다.

이름들은 2장에서도 한 번 지나쳤다. `docker version`의 Server 쪽 끝에서 줄임표로 덜어 냈던 줄이다.

```bash
docker version
```

```text
…
Server: Docker Engine - Community
 Engine:
  Version:          29.2.1
  …
 containerd:
  Version:          v2.2.1
  …
 runc:
  Version:          1.3.4
  …
```

지금까지 도커 엔진이라고 뭉뚱그려 부른 것은 판 번호가 저마다 다른 여러 프로그램이었다. 이번에는 제대로 친 farm-api를 하나 띄우고, 서버의 프로세스 목록에서 이들을 찾아본다.

```bash
docker run -d --name farm-api --memory 256m farm-api:1.0
ps -eo pid,ppid,args | grep -E 'containerd|python'
```

`grep` 자신의 줄과 긴 옵션은 덜어 냈다. 첫 칸이 프로세스의 번호이고 둘째 칸이 부모의 번호다.

```text
e2b2393c0cffcdf2a8d3b3f6f81116085c12382de49830edb4682b5ba265980e

   1232       1 /usr/bin/containerd
   1311       1 /usr/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock …
1328962       1 /usr/bin/containerd-shim-runc-v2 -namespace moby -id e2b2393c0cff… -address …
1328997 1328962 python app.py
```

둘째 줄의 **dockerd**가 `docker` 명령의 부탁을 받는 프로그램이다. 이미지를 굽고, 7장의 네트워크를 잇고, 8장의 볼륨을 붙이고, 죽은 컨테이너를 다시 띄우는 일이 모두 여기서 나온다. 정작 컨테이너를 띄우는 일은 직접 하지 않는다. 옵션의 `--containerd=`에 적힌 소켓으로 첫 줄의 프로그램에 넘긴다.

그 첫 줄이 **containerd**다. 이미지의 층을 받아 보관하고, 컨테이너를 만들고 멈추고 상태를 지켜본다. 원래 도커 안에 있던 것을 [도커가 따로 떼어 내놓은](https://www.cncf.io/announcements/2017/03/29/containerd-joins-cloud-native-computing-foundation/) 프로그램이라, 도커 없이도 혼자 쓸 수 있다. 4절에서 그런 곳을 본다.

셋째 줄이 오류에 나온 **shim**이다. `-id`에 붙은 글자를 보면 방금 띄운 컨테이너의 ID다. 컨테이너를 하나 띄울 때마다 하나씩 생겨 그 컨테이너만 맡는다. 앱이 찍는 출력을 받아 넘기고, 앱이 끝나면 종료 코드를 거둬 containerd에게 [알려 준다](https://github.com/containerd/containerd/blob/main/docs/runtime-v2.md). 넷째 줄을 보면 farm-api의 부모도 1328962번, 곧 이 shim이다.

그런데 runc가 없다. 이름이 shim의 파일 이름 속에 끼어 있을 뿐이다. 앱을 실제로 시작시켰다는 프로그램이 어디로 갔을까. containerd와 runc에게 저마다 아는 컨테이너를 물어본다. `ctr`은 containerd에 딸려 오는 점검용 명령이다. `moby`는 containerd가 도커의 컨테이너를 담아 두는 칸의 이름이고, `task`는 돌고 있는 컨테이너를 containerd가 부르는 말이다.

```bash
sudo ctr -n moby task ls
sudo runc --root /run/docker/runtime-runc/moby list
```

```text
TASK             PID        STATUS
e2b2393c0cff…    1328997    RUNNING

ID               PID        STATUS     BUNDLE                                   …
e2b2393c0cff…    1328997    running    /run/containerd/…/moby/e2b2393c0cff…    …
```

둘 다 같은 컨테이너를 알고 있고, 앱의 번호도 프로세스 목록과 같은 1328997이다. 그러니 runc가 띄운 것은 맞다. **runc**는 늘 켜져 있는 프로그램이 아니라 shim이 부를 때만 잠깐 도는 명령이다. 3장에서 본 리눅스 네임스페이스와 cgroup을 차리고, 그 안에서 앱을 시작시키고, 끝난다. 부모를 잃은 앱은 shim이 넘겨받도록 미리 정해 두었기 때문에, 목록에는 shim이 부모로 나온 것이다. 지금 `list`에 답한 것도 새로 뜬 runc가 `--root`의 폴더에 남겨 둔 기록을 읽은 것이다. 목수는 집을 짓고 떠났고, 집을 지키는 일은 shim이 맡았다.

![docker 명령에서 dockerd, containerd, shim을 거쳐 farm-api가 뜨고, runc는 시작만 시키고 끝나는 모습](/images/study-kubernetes/10-run-path-light.png)
![docker 명령에서 dockerd, containerd, shim을 거쳐 farm-api가 뜨고, runc는 시작만 시키고 끝나는 모습](/images/study-kubernetes/10-run-path-dark.png)

3장에서 런타임을 컨테이너를 실제로 띄우는 프로그램이라고 했다. 그림에서 그 말에 드는 것은 containerd와 runc다. 둘 다 런타임이라고 부르지만 높이가 다르다. containerd는 이미지를 챙기는 일부터 지켜보는 일까지 맡는 위쪽 런타임이고, runc는 하나를 띄우고 물러나는 아래쪽 런타임이다. 쿠버네티스의 문서가 런타임이라고 하면 위쪽을 말한다.

도커를 아주 새로 깐 서버라면 목록에 `containerd` 줄이 없을 수도 있다. 29.8부터 dockerd는 containerd가 따로 깔려 있지 않으면 제 안에 품은 것을 쓴다. 이미지를 맡는 쪽도 판에 따라 다르다. 29부터 새로 깐 도커는 containerd가 보관하고, 그 전에 깔아 판만 올려 온 서버에서는 [dockerd가 보관한다](https://docs.docker.com/engine/storage/containerd/). 어느 쪽이든 부탁이 내려가는 길은 같다.

### 하나씩 꺼 보면

지켜보는 일이라면 containerd가 하면 될 텐데, 왜 컨테이너마다 shim을 따로 붙였을까. 연습용 서버에서 farm-api를 띄워 둔 채로 하나씩 꺼 보았다.

먼저 containerd를 껐다. farm-api는 아무 일 없다는 듯 요청에 답했고, shim도 그대로 떠 있었다. 새 컨테이너만 띄울 수 없었다. containerd를 다시 켜자 `docker ps`에 같은 컨테이너가 이어서 나왔고 새 컨테이너도 떴다. 출력과 종료 코드를 containerd가 직접 받고 있었다면 꺼져 있는 동안의 것을 놓쳤을 것이다. 컨테이너마다 shim을 붙여 둔 덕분에, 위의 프로그램은 앱을 세우지 않고도 껐다 켜거나 새 판으로 바꿀 수 있다.

다음은 dockerd 차례다. 이번에는 farm-api도 함께 멈췄다. shim이 못 버틴 것이 아니라, dockerd가 꺼지면서 [컨테이너를 모두 멈추는 것이 기본값](https://docs.docker.com/engine/daemon/live-restore/)이기 때문이다. `restart`(9장)를 정해 주지 않은 컨테이너는 dockerd가 다시 켜져도 멈춘 채로 남는다. 도커의 판을 올리는 날 앱이 끊기는 까닭이 이것이다.

끊기지 않게 하려면 `/etc/docker/daemon.json`에 한 줄을 적고 도커에게 다시 읽힌다.

```json
{ "live-restore": true }
```

```bash
sudo systemctl reload docker
```

이렇게 두고 dockerd를 끄니 farm-api는 계속 답했고, 다시 켠 dockerd가 그 컨테이너를 이어받았다. 다만 도커의 문서는 29.2.1에서 29.2.2로 가는 것처럼 [맨 끝 번호만 오르는 때에만](https://docs.docker.com/engine/daemon/live-restore/#live-restore-during-upgrades) 이 방법을 받쳐 준다. 크게 올리는 날에는 잠깐 멈출 것을 미리 알려 둔다.

## 2. 누가 만들어도 통하게: OCI 규격

runc에게 일을 시킬 때 무엇을 건네는지 보면 이 부품들이 맞물리는 방법이 드러난다. 앞의 목록에 `BUNDLE`이라는 칸이 있었다. runc에게 건넨 폴더의 위치다. 그 안에는 `config.json`이라는 파일이 하나 있고, 여기서 볼 칸만 뽑는다. `jq`는 JSON에서 원하는 칸을 골라 주는 도구이고, 없으면 `sudo apt install jq`로 깐다.

```bash
ID=$(docker inspect -f '{{.Id}}' farm-api)
sudo jq '{args: .process.args, uid: .process.user.uid, root: .root.path, memory: .linux.resources.memory.limit, namespaces: (.linux.namespaces | map(.type) | join(" "))}' \
  /run/containerd/io.containerd.runtime.v2.task/moby/$ID/config.json
```

```text
{
  "args": [
    "python",
    "app.py"
  ],
  "uid": 10001,
  "root": "/var/lib/docker/rootfs/overlayfs/e2b2393c0cff…",
  "memory": 268435456,
  "namespaces": "mount network uts pid ipc cgroup"
}
```

낯익은 것들이 한 장에 모였다. `args`는 5장에서 `CMD`에 적은 명령이고, `uid`의 10001은 6장에서 `USER`로 정한 사용자다. `root`는 4장에서 본, 이미지의 층을 겹쳐 놓은 폴더다. `memory`는 방금 `--memory 256m`으로 준 256MB이고, `namespaces`에는 3장에서 본 칸막이가 늘어서 있다. 이미지에 적힌 것과 우리가 옵션으로 준 것을 합쳐 이 설계도를 그리는 일을 dockerd와 containerd가 맡고, runc는 그려진 대로 짓기만 한다.

그렇다면 폴더와 설계도만 있으면 도커가 없어도 컨테이너가 떠야 한다. 손으로 해 본다. `docker export`는 컨테이너의 파일을 통째로 꺼내 주는 명령이다. 이것으로 알파인의 파일을 폴더에 풀어 놓고, `runc spec`으로 기본 설계도를 한 장 만든다.

```bash
mkdir -p demo/rootfs && cd demo
docker create --name tmp alpine:3
docker export tmp | sudo tar -x -C rootfs
docker rm tmp
runc spec
ls
```

```text
…
config.json
rootfs
```

폴더 하나와 파일 하나가 전부다. 이 자리에서 runc를 바로 부르면 셸이 열린다. 뒤에 붙인 `demo`는 폴더가 아니라 새 컨테이너의 이름이고, 설계도는 지금 있는 폴더에서 찾는다. 여기서부터 도커는 하는 일이 없다.

```bash
sudo runc run demo
```

```text
/ # ps
PID   USER     TIME  COMMAND
    1 root      0:00 sh
    8 root      0:00 ps
/ # ip addr
1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN qlen 1000
    …
/ # exit
```

셸이 1번이고 바깥의 프로세스는 보이지 않으니 3장에서 본 컨테이너가 맞다. 그런데 네트워크에는 자기 자신을 가리키는 `lo`뿐이다. 7장에서 본 `eth0`도, 바깥으로 나가는 길도 없다. 그것은 dockerd가 컨테이너마다 따로 이어 주던 것이었다. 이미지를 받아 오는 일, 로그를 모으는 일, 죽으면 다시 띄우는 일도 runc에는 없다. runc가 아는 것은 폴더와 설계도뿐이다.

### 규격 셋

아는 것이 그뿐이라는 점이 오히려 쓸모 있다. 폴더와 `config.json`의 모양만 지키면 누가 만들어 건네든 runc는 띄운다. 거꾸로 runc 자리에 다른 프로그램을 두어도 같은 폴더를 읽을 줄만 알면 된다. 이 모양을 여럿이 함께 정해 둔 약속이 **OCI 규격**이다. 도커와 CoreOS를 비롯한 회사들이 [2015년 6월에 세운](https://opencontainers.org/about/overview/) OCI(Open Container Initiative)라는 단체가 돌본다. runc도 도커가 이 단체에 내놓은 것이다.

규격은 셋이고, 셋 다 앞에서 이미 만난 것들의 모양을 정한다.

| 규격 | 정하는 것 | 앞에서 본 곳 |
|---|---|---|
| [이미지](https://github.com/opencontainers/image-spec) | 층, 설정, 인덱스의 모양 | 4장에서 푼 `alpine` 폴더 |
| [실행](https://github.com/opencontainers/runtime-spec) | 푼 폴더와 `config.json`, 띄우는 순서 | 방금 만든 `demo` 폴더 |
| [배포](https://github.com/opencontainers/distribution-spec) | 레지스트리와 주고받는 HTTP | 2장의 받기, 5장의 올리기 |

콘센트의 모양이 정해져 있으면 전기밥솥을 만든 회사와 집을 지은 회사가 달라도 꽂아 쓸 수 있다. 이미지도 그렇다. 굽는 일은 도커로 하고, 보관은 클라우드의 레지스트리에 맡기고, 띄우는 일은 containerd가 해도 맞물린다. 도커 대신 [Podman](https://podman.io/)이나 [Buildah](https://buildah.io/)로 구워도 띄우는 쪽은 알아채지 못한다. 소라에게 이 약속이 중요해지는 때는 곧 온다. 다음에 옮겨 갈 쿠버네티스의 서버에는 도커가 없다.

## 3. 쿠버네티스에서 도커가 빠졌다는 말

쿠버네티스를 알아보던 소라는 "쿠버네티스에서 도커가 빠졌다"는 제목의 글을 보고 덜컥했다. farm-api도 farm-web도 도커로 구웠는데 모두 다시 구워야 하는 것일까. 그렇지 않다. 무엇이 빠졌는지 보면 까닭을 알 수 있다.

쿠버네티스는 여러 서버에 컨테이너를 나눠 띄워 주는 프로그램이다. 이렇게 묶인 서버 한 대 한 대를 노드라고 하고, 노드마다 kubelet이라는 프로그램이 떠서 자기 몫의 컨테이너를 돌본다. 13장에서 자세히 볼 텐데, 여기서는 kubelet도 컨테이너를 직접 띄우지 않는다는 것만 알면 된다. 노드에 깔린 런타임에 시킨다.

초기의 쿠버네티스가 시킬 줄 아는 상대는 도커 엔진 하나였다. 다른 런타임도 끼울 수 있게 하려고, 쿠버네티스는 kubelet이 런타임에게 일을 시킬 때 쓰는 말을 정해 두었다. 이 약속을 **CRI**(Container Runtime Interface)라고 한다. "파드를 하나 마련해라", "이 이미지를 받아라", "이 컨테이너를 시작해라" 같은 부탁의 목록이다. 파드(pod)는 쿠버네티스가 컨테이너를 띄우는 단위로, 함께 떠야 하는 컨테이너를 하나 이상 담은 묶음이다. CRI를 알아듣기만 하면 어떤 런타임이든 노드에 둘 수 있다.

정작 도커 엔진은 이 말을 몰랐다. 그래서 쿠버네티스 쪽에서 통역을 하나 만들어 kubelet 안에 넣어 두었는데, 그것이 dockershim이다. 1절의 shim과 이름이 비슷해도 하는 일은 다르다. 통역은 [처음부터 임시였다](https://kubernetes.io/blog/2022/02/17/dockershim-faq/). 그사이 containerd는 CRI를 스스로 알아듣게 되었고, 그러자 길이 이상해졌다.

![예전에는 kubelet이 dockershim과 dockerd를 거쳐 containerd에 닿았고, 지금은 CRI로 바로 닿는 모습](/images/study-kubernetes/10-cri-path-light.png)
![예전에는 kubelet이 dockershim과 dockerd를 거쳐 containerd에 닿았고, 지금은 CRI로 바로 닿는 모습](/images/study-kubernetes/10-cri-path-dark.png)

위쪽 길에서 dockershim과 dockerd는 부탁을 받아 아래로 넘기기만 한다. 네트워크도 볼륨도 쿠버네티스가 따로 챙기니, 노드에서는 dockerd가 잘하는 일을 쓸 데가 없다. 그런데도 통역은 쿠버네티스가 계속 고쳐 가며 맞춰야 했다. 그래서 2020년 12월에 나온 1.20이 이 길을 없애겠다고 알렸고, 2022년 5월의 1.24에서 dockershim이 빠졌다. 지금은 아래쪽 길만 남아 있다.

두 길의 끝이 같다는 것을 눈여겨보자. 예전에도 컨테이너를 띄운 것은 containerd와 runc였고 지금도 그렇다. 이미지는 2절의 규격을 따르므로 도커로 구운 것도 그대로 뜬다. 소라가 다시 구울 것은 하나도 없고, 노트북에서 도커로 굽고 돌려 보는 일도 그대로다.

달라진 것은 노드 안에 도커가 있으리라고 믿던 쪽이다. 노드에 들어가 `docker ps`를 치던 스크립트, 도커 소켓에 붙어 로그와 지표를 모으던 도구, 파드 안에서 노드의 도커로 이미지를 굽던 배포 서버가 그렇다. `/etc/docker/daemon.json`에 적어 둔 레지스트리 설정도 containerd의 설정으로 옮겨 적어야 한다. 꼭 도커 엔진으로 노드를 돌려야 한다면 통역을 밖으로 꺼낸 [cri-dockerd](https://kubernetes.io/docs/setup/production-environment/container-runtimes/#docker)를 따로 깔면 된다.

containerd만 있는 것도 아니다. 쿠버네티스만 바라보고 만든 [CRI-O](https://cri-o.io/)도 CRI를 알아듣고, 그 아래에서는 똑같이 runc 같은 아래쪽 런타임을 부른다. 이 스터디의 클러스터는 containerd를 쓴다.

## 4. 노드 안에서 보기: crictl

이제 도커가 없는 곳으로 가 본다. 12장에서 만들 클러스터에는 `saessak-worker`라는 노드가 있고, 거기에 farm-api의 파드가 하나 떠 있다. 이 클러스터는 노트북에서 연습하려고 노드를 컨테이너로 흉내 낸 것이라 `docker exec`로 노드에 들어간다. 진짜 서버라면 SSH로 들어가 `sudo`를 붙여 치면 된다. 먼저 버릇대로 `docker ps`를 쳐 본다.

```bash
docker exec saessak-worker docker ps
```

```text
OCI runtime exec failed: exec failed: unable to start container process: exec: "docker": executable file not found in $PATH
```

첫머리의 오타와 똑같은 꼴의 오류다. 이제는 노드 안에 `docker`라는 실행 파일이 없다는 말로 읽힌다. 그 자리에 있는 것이 **crictl**이다. kubelet이 쓰는 CRI로 런타임에게 직접 물어보는 명령이다.

```bash
docker exec saessak-worker crictl version
docker exec saessak-worker crictl pods --namespace farm
docker exec saessak-worker crictl ps --pod fc87a4c5da7dd
docker exec saessak-worker crictl logs a3dc704cbd786
```

```text
Version:  0.1.0
RuntimeName:  containerd
RuntimeVersion:  v2.3.4
RuntimeApiVersion:  v1

POD ID          …   STATE   NAME                        NAMESPACE   ATTEMPT   RUNTIME
fc87a4c5da7dd   …   Ready   farm-api-6c89bddd55-mv4b4   farm        0         (default)

CONTAINER       IMAGE           …   STATE     NAME   ATTEMPT   POD ID          POD                         NAMESPACE
a3dc704cbd786   12317e4ed37a0   …   Running   api    0         fc87a4c5da7dd   farm-api-6c89bddd55-mv4b4   farm

{"time": "13:53:09", "pod": "farm-api-6c89bddd55-mv4b4", "event": "started", "version": "1.0"}
```

노드의 런타임은 containerd 2.3.4이고, CRI의 `v1`로 말한다. `--namespace farm`은 쿠버네티스가 앱을 나눠 담는 칸을 고르는 옵션으로, 3장에서 본 커널의 네임스페이스와는 이름만 같다. 파드를 먼저 찾고(`pods`), 그 ID로 안의 컨테이너를 찾고(`ps`), 컨테이너의 ID로 로그를 읽었다(`logs`). ID는 띄울 때마다 다르니 자기 화면에 나온 것을 넣고, 파드가 둘 나오면 하나를 고른다. 파드 줄의 끝에 있는 `(default)`는 기본 런타임으로 띄웠다는 표시다. 5절처럼 다른 런타임을 고르면 여기에 그 이름이 들어간다.

도커에서 익힌 손놀림은 거의 그대로 옮겨 간다.

| 하려는 일 | 도커 | 노드 |
|---|---|---|
| 도는 컨테이너 보기 | `docker ps` | `crictl ps` |
| 파드 보기 | 없음 | `crictl pods` |
| 로그 읽기 | `docker logs` | `crictl logs` |
| 안에서 명령 돌리기 | `docker exec` | `crictl exec` |
| 이미지 보기 | `docker image ls` | `crictl images` |
| 설정 들여다보기 | `docker inspect` | `crictl inspect` |

다만 crictl은 보는 데에만 쓴다. 이 노드에는 컨테이너를 돌보는 kubelet이 따로 있기 때문이다. 시험 삼아 `crictl stop`으로 farm-api를 멈추고 4초 뒤에 다시 물었다.

```bash
docker exec saessak-worker crictl ps -a --pod fc87a4c5da7dd
```

```text
CONTAINER       …   CREATED              STATE     NAME   ATTEMPT   POD ID          …
f43254a880346   …   4 seconds ago        Running   api    1         fc87a4c5da7dd   …
a3dc704cbd786   …   About a minute ago   Exited    api    0         fc87a4c5da7dd   …
```

멈춘 것은 `Exited`로 남고 새 컨테이너가 벌써 떠 있다. kubelet은 이 파드가 떠 있어야 한다고 알고 있으니, 멈춘 것을 보자마자 다시 띄운 것이다. 앱을 정말 멈추거나 바꾸려면 kubelet에게 일을 맡긴 쪽에 말해야 하고, 그 방법은 12장부터 배운다. crictl은 그 길이 막혔을 때, 이를테면 노드가 클러스터와 연락이 끊겼을 때 노드에서 무엇이 도는지 보는 마지막 수단이다.

### 파드마다 shim 하나

1절에서 도커는 컨테이너마다 shim을 하나씩 붙였다. 노드에서는 어떨까. 멈추기 전에 파드의 ID로 shim을 찾고, 나온 번호로 그 자식들을 뽑아 두었다.

```bash
docker exec saessak-worker ps -eo pid,ppid,args | grep fc87a4c5da7dd
docker exec saessak-worker ps -o pid,ppid,args --ppid 291794
```

```text
 291794       1 /usr/local/bin/containerd-shim-runc-v2 -namespace k8s.io -id fc87a4c5da7dd… -address …

    PID    PPID COMMAND
 291819  291794 /pause
 291844  291794 python app.py
```

`-id`에 붙은 것이 컨테이너가 아니라 파드의 ID다. 그 아래에 프로세스가 둘 있다. farm-api와, 우리가 띄운 적 없는 `/pause`다. `/pause`는 파드의 주소를 붙잡고 있으려고 파드마다 먼저 뜨는 작은 컨테이너로, [17장](/study/kubernetes/17-pod)에서 다시 만난다. 컨테이너를 둘 담은 파드도 띄워 보았는데, shim은 여전히 하나이고 그 아래의 프로세스만 셋으로 늘었다. 쿠버네티스의 노드에서 shim은 파드마다 하나다.

shim의 줄에서 1절과 다른 곳이 하나 더 있다. `-namespace` 뒤가 `moby`가 아니라 `k8s.io`다. containerd는 손님마다 칸을 나눠 컨테이너를 담아 두는데, 도커의 칸이 `moby`이고 쿠버네티스의 칸이 `k8s.io`다. 이름은 네임스페이스이지만 3장에서 본 커널의 것과도, 쿠버네티스에서 배울 것과도 상관이 없다. 도커와 kubelet을 한 서버에 함께 깔았을 때 이 칸이 말썽이 된다. 파드가 멀쩡히 도는데도 `docker ps`에는 아무것도 나오지 않는다. 도커는 제 칸만 보기 때문이다. 그럴 때도 물어볼 상대는 crictl이다.

## 5. 더 단단히 가두는 런타임

새싹농장의 개발자가 새 기능을 하나 꺼냈다. 밭마다 셈법이 달라 통계를 자기 식으로 내고 싶어 하는 농장주가 많으니, 파이썬 코드를 올리면 새싹농장의 서버에서 돌려 주자는 것이다. 소라는 선뜻 그러자고 하지 못했다. 지금까지 띄운 것은 모두 우리가 짠 앱이거나 널리 쓰이는 이미지였다. 이번에는 누가 무엇을 적어 올릴지 모른다.

3장에서 보았듯 컨테이너의 칸막이는 서버의 커널이 쳐 주고, 그 커널은 모든 컨테이너가 함께 쓴다. 커널에 구멍이 하나 나면 거기를 노린 코드가 칸막이를 넘을 수 있다. 6장에서 배운 단속을 다 해도 커널을 함께 쓴다는 사실은 남는다. 그러니 남의 코드를 돌리려면 앱과 서버의 커널 사이에 벽이 한 겹 더 있어야 한다. 2절에서 runc 자리에 다른 프로그램을 끼울 수 있다고 했는데, 바로 그 자리에 벽을 넣는다.

### gVisor: 커널을 대신하는 프로그램

첫 번째 방법은 앱이 커널에 하는 부탁(시스템 콜)을 다른 프로그램이 가로채 대신 들어주는 것이다. 구글이 만든 [gVisor](https://gvisor.dev/docs/)가 이렇게 한다. 리눅스 서버에 [설치 안내](https://gvisor.dev/docs/user_guide/install/)대로 깔면 runc 대신 쓸 `runsc`라는 런타임이 생기고 도커에도 등록된다. 어느 런타임으로 띄울지는 `--runtime`으로 고른다. 서버와 보통의 컨테이너와 gVisor의 컨테이너에게 커널의 판을 차례로 물었다.

```bash
uname -r
docker run --rm alpine:3 uname -r
docker run --rm --runtime=runsc alpine:3 uname -r
```

```text
6.8.0-100-generic

6.8.0-100-generic

4.19.0-gvisor
```

앞의 둘은 같다. 커널을 함께 쓰니 당연하다. 셋째는 이 서버에 있지도 않은 커널의 이름을 댄다. 답한 것이 서버의 커널이 아니라 **Sentry**, 곧 gVisor가 컨테이너와 함께 띄우는 프로그램이기 때문이다. Sentry는 리눅스 커널인 척하며 앱의 부탁을 받아 스스로 처리하고, 서버의 커널에 꼭 물어야 할 때만 [좁혀 둔 몇 가지 부탁](https://gvisor.dev/docs/architecture_guide/security/)으로 묻는다. 그래서 커널에 구멍이 있어도 앱이 그 앞까지 가기가 훨씬 어렵다.

farm-api도 고친 것 없이 그대로 떴다. 띄운 다음 안과 밖에서 프로세스를 뽑아 보면 벽이 어디에 섰는지 보인다.

```bash
docker run -d --name guest --runtime=runsc farm-api:1.0
docker exec guest ps
docker top guest
```

```text
4dd2e2166b5087a173396a727c9e3f07f4129f82a322de49ed4215ddcb32fe27

PID   USER     TIME  COMMAND
    1 10001     0:00 python app.py
    4 10001     0:00 ps

PID     USER    TIME    COMMAND
2920    root    0:00    {gvisor_sentry} runsc-sandbox …
```

안에서는 `python app.py`가 1번이다. 그런데 밖에서 보면 파이썬이 없고 `gvisor_sentry`만 있다. 1절에서는 서버의 목록에 `python app.py`가 그대로 나왔다. 이번에는 파이썬이 Sentry 안에서 돌고 있어서, 서버의 커널이 상대하는 것은 Sentry뿐이다.

### Kata: 파드마다 가벼운 가상 머신

두 번째 방법은 커널을 흉내 내는 대신 진짜 커널을 하나 더 주는 것이다. [Kata Containers](https://katacontainers.io/)는 파드마다 [가벼운 가상 머신](https://github.com/kata-containers/kata-containers/blob/main/docs/design/virtualization.md)을 하나 띄우고, 그 안의 리눅스 커널 위에서 컨테이너를 돌린다. 1장에서 가상 머신은 하이퍼바이저가 한 겹 더 막아 줘서 단단하다고 했는데, 그 단단함을 컨테이너의 쓰임새 그대로 얻으려는 것이다. 쓰던 이미지를 그대로 쓰고, 다시 구울 것도 없다.

대신 서버가 가상 머신을 띄울 수 있어야 한다. 클라우드에서 빌린 서버는 그것부터가 가상 머신일 때가 많다. 가상 머신 안에서 다시 가상 머신을 띄우는 것(중첩 가상화)은 되는 서버와 안 되는 서버가 있으니, 되는 종류를 골라 빌려야 한다.

![runc는 앱이 서버의 커널에 바로 닿고, gVisor는 Sentry가, Kata는 가상 머신의 커널이 사이에 서는 모습](/images/study-kubernetes/10-three-walls-light.png)
![runc는 앱이 서버의 커널에 바로 닿고, gVisor는 Sentry가, Kata는 가상 머신의 커널이 사이에 서는 모습](/images/study-kubernetes/10-three-walls-dark.png)

왼쪽에서는 앱의 부탁이 서버의 커널에 바로 닿는다. 가운데와 오른쪽에서는 앱이 먼저 만나는 커널이 따로 있고, 거기서 서버의 커널로 내려가는 길은 훨씬 좁다.

### 무엇을 치르나

벽이 두꺼워진 만큼 치르는 것이 있다.

| 견주는 것 | runc | gVisor | Kata |
|---|---|---|---|
| 앱이 만나는 커널 | 서버의 커널 | Sentry | 가상 머신의 커널 |
| 서버에 있어야 할 것 | 없음 | 리눅스 5.9 이상 | 하드웨어 가상화 |
| 더 드는 것 | 없음 | 시스템 콜의 시간 | 커널 한 벌의 메모리 |

gVisor에서 숫자를 셈하기만 하는 일은 [거의 느려지지 않는다](https://gvisor.dev/docs/architecture_guide/performance/). CPU가 직접 하는 일이라 Sentry가 끼어들지 않는다. 느려지는 것은 작은 파일을 수없이 열거나 짧은 요청을 끝없이 주고받는 일, 곧 커널에 자주 부탁하는 일이다. 얼마나 느려지는지는 앱마다 다르니 자기 앱으로 재 봐야 한다. Sentry가 리눅스의 모든 기능을 갖춘 것도 아니라서, [띄워 보기 전에는](https://gvisor.dev/docs/user_guide/compatibility/) 되는지 알 수 없는 프로그램도 있다. Kata는 진짜 커널이라 되고 안 되고는 덜 가리지만, 파드마다 커널 한 벌의 메모리를 따로 쓴다.

그래서 모두를 이 벽 안에 넣지는 않는다. 우리가 짠 앱은 runc로 띄우고 root를 빼앗는 것 같은 단속부터 챙긴다. 농장주가 올린 코드처럼 누가 짰는지 모르는 것만 골라 더 두꺼운 벽 안에서 돌린다. 여러 회사의 앱을 한곳에서 돌려 주는 클라우드도 같은 셈을 한다. 구글의 Cloud Run이나 디지털오션의 App Platform이 손님의 앱을 돌리는 데 [gVisor를 쓴다](https://gvisor.dev/docs/user_guide/compatibility/).

### 쿠버네티스에서는 파드마다 고른다

도커에서 `--runtime`으로 고른 것을 쿠버네티스에서는 **RuntimeClass**로 고른다. 노드의 containerd에 등록해 둔 런타임에 이름을 하나 붙이고, 파드에 그 이름을 적는다. 쿠버네티스에는 이렇게 바라는 것을 파일에 적어 건네는데, 파일을 읽는 법은 14장에서 배우니 여기서는 두 이름이 이어지는 것만 보면 된다.

```yaml
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: gvisor                # 파드에서 부를 이름
handler: runsc                # 노드의 containerd에 등록한 이름
---
apiVersion: v1
kind: Pod
metadata:
  name: guest
spec:
  runtimeClassName: gvisor    # 이 파드만 gVisor로 띄운다
  containers:
    - name: app
      image: farm-api:1.0
```

이것을 적는다고 런타임이 깔리지는 않는다. gVisor를 [노드마다 미리 깔아 containerd에 등록해](https://gvisor.dev/docs/user_guide/containerd/quick_start/) 두어야 한다. 아무것도 깔지 않은 클러스터에 넣어 보니 파드는 `ContainerCreating`에 머물렀다. 쿠버네티스에 물어보는 명령인 `kubectl`로 `kubectl describe pod guest`를 치자 까닭이 나왔다.

```text
Failed to create pod sandbox: … no runtime for "runsc" is configured
```

파드가 들어갈 자리(sandbox)를 만들려는데 노드의 containerd가 `runsc`라는 이름을 모른다는 말이다. 반대로 없는 RuntimeClass의 이름을 파드에 적으면 만드는 자리에서 거절당한다.

다 보았으면 띄워 둔 것을 치운다.

```bash
docker rm -f farm-api guest
cd .. && sudo rm -r demo
```

::: tip 핵심 정리
- `docker run`은 dockerd, containerd, shim, runc를 차례로 거친다. runc는 앱을 시작시키고 끝나고, 앱의 부모로 남는 것은 shim이다.
- containerd를 껐다 켜도 컨테이너는 산다. dockerd를 끄면 기본으로 함께 멈추고, `live-restore`를 켜면 산다.
- OCI 규격은 이미지, 실행, 배포의 셋이다. 이 덕분에 굽는 도구와 띄우는 런타임이 달라도 같은 이미지가 돈다.
- 쿠버네티스에서 빠진 것은 도커 엔진에 말을 옮기던 dockershim이다. 도커로 구운 이미지는 그대로 돌고, 노드에서는 `docker` 대신 `crictl`로 본다.
- shim은 도커에서는 컨테이너마다, 쿠버네티스 노드에서는 파드마다 하나다.
- 누가 짰는지 모르는 코드는 gVisor나 Kata로 커널까지 따로 두고 돌린다. 더 드는 것이 있으니 필요한 것만 골라 넣는다.
:::

## 문제로 확인하기

::: quiz 확인
어떤 쿠버네티스 노드에서 프로세스를 뽑아, 볼 줄만 남겼더니 다음과 같았다. 이 목록에 보이는 파드는 몇 개인가?

```text
    PID    PPID COMMAND
 456227       1 /usr/local/bin/containerd-shim-runc-v2 -namespace k8s.io -id 0f3c9d…
 456321  456227 /pause
 456416  456227 python app.py
 456538  456227 sleep 600
 457102       1 /usr/local/bin/containerd-shim-runc-v2 -namespace k8s.io -id b81e44…
 457130  457102 /pause
 457188  457102 python app.py
```

답: 2 | 2개 | 두 개 | 둘

노드에서는 파드마다 shim이 하나씩 붙는다. shim이 둘이니 파드도 둘이다. 첫 파드에는 `python app.py`와 `sleep 600`이 함께 들었고, 둘째 파드에는 `python app.py`만 들었다. `/pause`는 파드마다 하나씩 먼저 뜨는 것이라 이것을 세어도 답이 같다.

도커만 쓰는 서버였다면 shim은 컨테이너마다 하나이고 `/pause`는 없다.
:::

::: quiz 확인
개발자가 시작 스크립트를 넣어 새로 구운 이미지를 띄웠더니 다음 오류가 나왔다. 무엇부터 고쳐야 하는가?

```text
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "/app/start.sh": permission denied
```

1. 도커 엔진이 응답하지 못하고 있으니 다시 시작한다
2. containerd와 runc의 판이 맞지 않으니 함께 올린다
3. 이미지 안의 `start.sh`에 실행 권한을 준다
4. 레지스트리에 로그인하고 이미지를 다시 받는다

답: 3

뒤에서부터 읽는다. 맨 끝은 `/app/start.sh`를 실행하려다 권한이 없어 막혔다는 말이다. 파일은 있는데 실행할 수 있다는 표시가 없는 것이니, `chmod +x`를 하고 다시 굽는다.

daemon, shim, runc가 줄줄이 나오지만 고장 난 것이 아니라 맨 안쪽의 말을 차례로 전한 것이다. 여기까지 내려갔다는 것은 오히려 엔진도 이미지 받기도 제 일을 했다는 뜻이다.
:::

::: quiz 확인
옛 쿠버네티스 클러스터를 1.23에서 1.24로 올리면서 노드의 런타임을 도커 엔진에서 containerd로 바꿨다. 앱은 모두 잘 뜨는데, 노드마다 깔아 둔 감시 도구만 컨테이너를 하나도 찾지 못한다. 이 도구는 `/var/run/docker.sock`으로 컨테이너의 목록을 읽는다. 바르게 본 것은 무엇인가?

1. 도구가 물어볼 도커 엔진이 노드에 없다. containerd에 묻는 판으로 바꾼다
2. 도커로 구운 이미지라 containerd가 목록에 올리지 못한다. 이미지를 다시 굽는다
3. runc가 앱을 띄우고 사라져 컨테이너를 셀 수 없다. runc를 늘 켜 둔다
4. dockershim이 빠져 kubelet이 앱을 돌보지 못한다. 1.23으로 되돌린다

답: 1

파드는 이제 kubelet이 containerd에 바로 시켜 띄운다. 도커 엔진은 그 길에 없으니, 도커 소켓에 묻는 도구는 답할 상대를 잃은 것이다. CRI나 containerd에 묻도록 바꾸면 된다.

이미지는 OCI 규격이라 다시 굽지 않는다. 앱이 잘 뜨는 것이 그 증거다. runc가 끝나는 것은 전에도 그랬고, kubelet은 dockershim 없이도 앱을 돌본다.
:::

## 다음 챕터

부품은 보았으니 다시 새싹농장의 서버로 돌아간다. [서버가 여러 대가 되면](/study/kubernetes/11-why-kubernetes)에서는 컴포즈로 돌던 그 서버가 새벽에 죽는다. 소라가 밤새 손으로 한 일을 적어 보고, 그 일을 넘겨받을 쿠버네티스를 만난다.
