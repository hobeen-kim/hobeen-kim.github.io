---
title: "설정과 비밀값"
description: "이미지에 박혀 있던 주소와 인사말을 컨피그맵으로, 비밀번호를 시크릿으로 빼낸다. 고친 값이 언제 앱에 닿는지 재 보고, base64가 왜 암호화가 아닌지 확인하고, 설정까지 함께 되돌아가게 만든다."
date: 2026-12-24
tags: [쿠버네티스, 컨피그맵, 시크릿, 환경 변수, 설정]
prev: /study/kubernetes/20-deployment
next: /study/kubernetes/22-daemonset
---

# 설정과 비밀값

## 면접 질문

::: details Q1. (기본) 설정을 이미지에 넣지 않고 컨피그맵으로 빼는 까닭은 무엇인가?
이미지 하나를 여러 곳에서 그대로 쓰기 위해서다. 접속할 주소나 로그의 양처럼 곳마다 다른 값이 이미지에 들어 있으면, 값이 다를 때마다 이미지를 따로 구워야 한다. 그러면 연습용에서 시험한 이미지와 운영에 올라가는 이미지가 다른 것이 된다. 값을 컨피그맵에 두고 파드가 뜰 때 환경 변수나 파일로 넣어 주면, 시험한 이미지를 그대로 옮기고 컨피그맵만 바꾸면 된다.
:::

::: details Q2. (기본) 컨피그맵을 고치면 떠 있는 파드에 바로 반영되는가?
환경 변수로 넣은 값은 바뀌지 않는다. 프로세스가 시작할 때 한 번 받는 값이기 때문이다. 볼륨으로 붙인 파일은 1분 안팎이 지나면 새 내용으로 바뀌지만, 앱이 그 파일을 다시 읽지 않으면 동작은 그대로다. `subPath`로 붙인 파일은 아예 바뀌지 않는다. 그래서 보통은 컨피그맵을 고친 다음 `kubectl rollout restart`로 파드를 새로 띄운다.
:::

::: details Q3. (기본) 시크릿의 값은 암호화되어 있는가?
아니다. `kubectl get -o yaml`에 보이는 글자는 base64로 적은 것이라 누구나 되돌릴 수 있다. 기본 설정에서는 etcd에도 원래 글자 그대로 들어 있다. 시크릿이 컨피그맵과 다른 점은 종류가 따로여서 읽을 권한을 따로 줄 수 있고, `describe`에 값이 찍히지 않고, 노드에서는 디스크가 아니라 메모리에만 놓인다는 것이다. 저장할 때 암호화하려면 API 서버에 따로 설정해야 한다.
:::

::: details Q4. (심화) 비밀번호를 환경 변수로 줄 때와 파일로 줄 때 무엇이 다른가?
환경 변수는 앱을 고치지 않고 쓰기 쉽지만 새어 나갈 길이 많다. 자식 프로세스가 물려받고, 오류 보고나 로그에 환경 변수를 통째로 찍는 앱도 있다. 파일은 권한으로 읽을 사용자를 좁힐 수 있고, 시크릿을 고치면 파드를 새로 띄우지 않아도 내용이 바뀐다. 앱이 파일에서 읽을 수 있다면 파일이 낫고, 인증서처럼 때마다 바뀌는 것은 파일로 준다.
:::

::: details Q5. (심화) 설정을 바꾼 배포를 되돌렸는데 옛 설정이 돌아오지 않는다. 어떻게 막는가?
`rollout undo`는 파드의 틀을 되돌리는데, 틀에는 컨피그맵의 이름만 적혀 있다. 이름을 그대로 두고 내용을 고쳤다면 옛 틀로 돌아가도 새 내용을 읽는다. 고칠 때마다 `farm-config-2`처럼 새 이름으로 만들고 틀의 이름을 바꾸면, 내용이 바뀔 때 롤아웃이 저절로 시작되고 되돌릴 때 옛 설정도 함께 돌아온다. `immutable: true`를 적어 두면 만들어 둔 것을 누가 고치는 일도 막는다.
:::

::: info 학습 목표
- 곳마다 다른 값을 이미지에서 빼내 컨피그맵에 담고, 환경 변수나 파일로 파드에 넣을 수 있다.
- 컨피그맵을 고친 뒤 새 값이 언제 앱에 닿는지 넣은 방법에 따라 구분할 수 있다.
- 시크릿을 만들어 앱에 넣고, base64가 암호화가 아닌 것을 확인해 보일 수 있다.
- 시크릿의 값을 볼 수 있는 사람이 누구인지 꼽을 수 있다.
- 이름에 판을 붙여, 되돌릴 때 설정까지 함께 돌아오게 만들 수 있다.
:::

::: tip 시작하기 전에
[20장](/study/kubernetes/20-deployment)까지 쓰던 클러스터와 `farm-api.yaml`, [9장](/study/kubernetes/09-compose)에서 구운 이미지 `farm-web:1.0`을 쓴다. `farm-db`는 아직 클러스터에 없다. 이 장에서는 비밀번호만 준비하고 데이터베이스는 [23장](/study/kubernetes/23-statefulset)에서 띄운다.
:::

farm-api가 자리를 잡았으니 소라는 화면을 내주는 farm-web도 클러스터로 옮기기로 했다. 9장에서 구운 이미지가 있으니 어려울 것이 없다. 노드에 이미지를 넣고 매니페스트를 적어 올렸더니 첫 화면이 잘 나온다. 그런데 밭 목록이 뜨지 않는다. 9장의 컴포즈에서는 탈 없이 돌던 바로 그 이미지다.

## 1. 이미지 하나로 여러 곳에서

소라가 올린 것부터 그대로 따라 해 본다. 이미지는 12장에서처럼 노드의 창고로 옮기고, `farm-web.yaml`을 새로 적는다.

```yaml
# farm-web.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: farm-web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: farm-web
  template:
    metadata:
      labels:
        app: farm-web
    spec:
      containers:
        - name: web
          image: farm-web:1.0
---
apiVersion: v1
kind: Service
metadata:
  name: farm-web
spec:
  selector:
    app: farm-web
  ports:
    - port: 80
      targetPort: 80
```

설정 이야기에 집중하려고 프로브와 `preStop`은 뺐다. 운영에 쓸 때는 farm-api처럼 붙인다. 넣은 다음 첫 화면과 밭 목록을 차례로 불러 본다. `-T 8`은 8초까지만 기다리라는 옵션이다.

```bash
kind load docker-image farm-web:1.0 --name saessak
kubectl apply -f farm-web.yaml
kubectl rollout status deployment/farm-web
kubectl exec deployment/farm-api -- wget -qO- http://farm-web/
kubectl exec deployment/farm-api -- wget -T 8 -O- http://farm-web/api/fields
```

```text
…
<h1>새싹농장</h1>

Connecting to farm-web (10.96.117.28:80)
wget: download timed out
command terminated with exit code 1
```

화면은 nginx가 가진 파일이라 바로 나왔고, farm-api에 물어봐야 하는 밭 목록은 답이 없다. nginx가 어디에 묻고 있는지 설정을 열어 본다.

```bash
kubectl exec deployment/farm-web -- cat /etc/nginx/conf.d/default.conf
```

```text
server {
  listen 80;
  …
  location /api/ {
    proxy_pass http://farm-api:8080/;
  }
}
```

`farm-api:8080`이 문제다. 컴포즈에서는 이 이름이 컨테이너를 바로 가리켜서 앱이 듣는 8080번으로 갔다. 클러스터에서 이 이름은 서비스이고, 12장에서 서비스는 80번으로 받게 했다. 열려 있지 않은 번호를 두드리고 있으니 답이 올 리 없다.

`:8080` 다섯 글자를 지우고 이미지를 다시 구우면 클러스터에서는 된다. 그 대신 컴포즈로 돌리는 개발자의 노트북에서 안 된다. 노트북용과 클러스터용을 따로 구우면 이번에는 노트북에서 시험한 이미지와 클러스터에 올리는 이미지가 다른 물건이 된다. 곳마다 다른 값이 이미지 안에 들어 있는 한 풀리지 않는 문제다. 그러니 이미지에는 어디서나 같은 것만 담고, 곳마다 다른 값은 밖에서 넣어 준다.

값을 밖에서 넣는 길은 이미 보았다. 17장과 20장에서 매니페스트의 `env`에 `DB_HOST`나 `PORT`의 값을 적었다. 한두 개라면 그것으로 넉넉하다. 하지만 같은 값을 여러 앱이 쓰면 여러 파일에 되풀이해 적게 되고, nginx의 설정처럼 앱이 파일로 읽는 것은 환경 변수로 줄 수 없다. 값만 따로 모아 둘 자리가 필요하다.

## 2. 컨피그맵에 담기

그 자리가 **컨피그맵**(ConfigMap)이다. 이름표를 붙인 값을 모아 둔 오브젝트인데, 하는 일이라고는 값을 담고 있는 것뿐이다. 그것을 파드에 넣는 방법이 둘 있다.

### 환경 변수로

짧은 값부터 해 본다. farm-api가 돌려주는 인사말은 앱의 소스에 적혀 있지만, 환경 변수 `GREETING`이 있으면 그것을 쓴다. 새싹농장은 철마다 인사말을 바꾸고 싶어 한다.

```yaml
# farm-config.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: farm-config
data:                       # spec 대신 data
  GREETING: 새싹농장에 오신 것을 환영합니다
```

`farm-api.yaml`에서는 컨테이너의 `image` 바로 아래에 세 줄을 더한다.

```yaml
          image: farm-api:2.0
          envFrom:                  # 여기에 든 것을 모두 환경 변수로
            - configMapRef:
                name: farm-config
```

`envFrom`은 컨피그맵의 키를 통째로 환경 변수로 만든다. 키의 이름이 그대로 변수의 이름이 되므로 `GREETING`이라고 적었다. 순서를 틀리면 어떻게 되는지도 볼 겸, 컨피그맵은 아직 넣지 않고 `farm-api.yaml`만 넣어 본다.

```bash
kubectl apply -f farm-api.yaml
kubectl get pods -l app=farm-api
```

```text
…
NAME                        READY   STATUS                       RESTARTS   AGE
farm-api-5c545fd8d5-2bvbg   1/1     Running                      0          41s
farm-api-5c545fd8d5-8vbv4   1/1     Running                      0          41s
farm-api-5c545fd8d5-94bxt   1/1     Running                      0          41s
farm-api-bd45db45-2fvtl     0/1     CreateContainerConfigError   0          9s
```

새 파드가 `CreateContainerConfigError`에 걸렸다. `describe`로 이벤트를 보면 `configmap "farm-config" not found`라고 적혀 있다. 넣어 줄 값을 찾지 못해 컨테이너를 만들지 못한 것이다. 20장에서 본 대로 옛 파드 셋은 그대로 요청을 받고 있으니 서두를 것은 없다. 없던 것을 넣어 준다.

```bash
kubectl apply -f farm-config.yaml
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
```

```text
configmap/farm-config created

…
deployment "farm-api" successfully rolled out

{"message": "새싹농장에 오신 것을 환영합니다", "version": "2.0", "pod": "farm-api-bd45db45-rqqfg"}
```

걸려 있던 파드가 저절로 떴고 롤아웃도 이어졌다. 이미지는 2.0 그대로인데 인사말이 달라졌다.

컨피그맵에 든 것 가운데 하나만 쓰거나 다른 이름의 변수로 받고 싶으면 `envFrom` 대신 `env`에 하나씩 적는다. 4절에서 비밀번호를 그렇게 넣는다.

### 파일로

nginx의 설정은 파일이다. 컨피그맵의 값은 여러 줄이어도 되므로 파일을 통째로 담을 수 있다. `farm-web.yaml`의 맨 앞에 이것을 적고, `---`를 그어 디플로이먼트 앞에 둔다.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: farm-web
data:
  default.conf: |                 # 키가 파일의 이름이 된다
    server {
      listen 80;

      location / {
        root /usr/share/nginx/html;
      }
      location /api/ {
        proxy_pass http://farm-api/;
      }
    }
---
```

`|`는 아래의 여러 줄을 줄바꿈까지 그대로 담으라는 YAML의 표시다. `:8080`은 뺐다. 붙이는 법은 17장의 `emptyDir`과 같다. 파드의 `volumes`에 폴더를 하나 두고 컨테이너의 `volumeMounts`에서 자리를 정하는데, 이번에는 빈 폴더 대신 컨피그맵이 폴더가 된다.

```yaml
      containers:
        - name: web
          image: farm-web:1.0
          volumeMounts:
            - name: conf
              mountPath: /etc/nginx/conf.d    # 이 폴더에 놓는다
      volumes:
        - name: conf
          configMap:
            name: farm-web
```

```bash
kubectl apply -f farm-web.yaml
kubectl rollout status deployment/farm-web
kubectl exec deployment/farm-api -- wget -qO- http://farm-web/api/fields
```

```text
configmap/farm-web created
deployment.apps/farm-web configured
service/farm-web unchanged

…
deployment "farm-web" successfully rolled out

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
```

밭 목록이 나왔다. 이미지에는 여전히 `farm-api:8080`이라고 적힌 파일이 들어 있지만, 그 위에 덮은 폴더가 앞을 가린다. 개발자의 노트북에서는 가리는 것이 없으니 원래 파일대로 돈다. 이미지 하나가 두 곳에서 모두 맞는다.

![컨피그맵 farm-config는 환경 변수로 farm-api에, farm-web은 파일로 farm-web 파드에 들어가는 모습](/images/study-kubernetes/21-two-ways-light.png)
![컨피그맵 farm-config는 환경 변수로 farm-api에, farm-web은 파일로 farm-web 파드에 들어가는 모습](/images/study-kubernetes/21-two-ways-dark.png)

같은 컨피그맵이라도 `envFrom`에서는 키가 변수의 이름이 되고 `volumes`에서는 파일의 이름이 된다. 둘을 섞어 담으면 `default.conf`라는 이름의 환경 변수까지 생기므로, 변수로 줄 것과 파일로 줄 것은 컨피그맵을 나눠 담는다.

::: warning 덮으면 원래 있던 것이 안 보인다
볼륨은 폴더를 통째로 가린다. 그 폴더에 다른 파일도 있었다면 함께 사라진 것처럼 보여서 앱이 뜨지 않기도 한다. 파일 하나만 끼워 넣는 `subPath`라는 칸이 있지만, 이렇게 붙인 파일은 컨피그맵을 고쳐도 바뀌지 않는다.
:::

담을 수 있는 크기에는 끝이 있다. 컨피그맵 하나는 [1MiB까지](https://kubernetes.io/docs/concepts/configuration/configmap/#motivation)다. `kubectl apply`로 넣으면 그보다 먼저 막힌다. 15장에서 본 대로 `apply`는 지난번 파일을 애너테이션에 적어 두는데, 애너테이션은 모두 더해 262144바이트(256KiB)를 넘지 못한다. 300KB짜리를 넣어 보니 `metadata.annotations: Too long`으로 거절당했다. 그만큼 큰 것은 설정이라기보다 자료이니 이미지나 볼륨에 둔다.

## 3. 고치면 언제 바뀌나

모종 철이 되어 인사말을 바꾼다. `farm-config.yaml`의 `GREETING`을 `모종 철이 시작됐습니다`로 고친다. farm-web에도 살아 있는지 물어볼 주소를 하나 더하기로 했다. `farm-web.yaml`의 `default.conf`에서 `location /api/` 묶음 아래에 세 줄을 넣는다.

```text
      location /ping {
        return 200 "web ok\n";
      }
```

둘 다 넣고 바로 불러 본다.

```bash
kubectl apply -f farm-config.yaml
kubectl apply -f farm-web.yaml
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
kubectl exec deployment/farm-web -- wget -qO- http://127.0.0.1/ping
```

```text
configmap/farm-config configured

configmap/farm-web configured
deployment.apps/farm-web unchanged
service/farm-web unchanged

{"message": "새싹농장에 오신 것을 환영합니다", "version": "2.0", "pod": "farm-api-bd45db45-rqqfg"}

wget: server returned error: HTTP/1.1 404 Not Found
```

둘 다 그대로다. `apply`의 답을 다시 보면 컨피그맵은 `configured`인데 디플로이먼트는 `unchanged`다. 파드의 틀에는 컨피그맵의 이름만 적혀 있고 이름은 바뀌지 않았으니, 디플로이먼트가 보기에는 달라진 것이 없다. 20장의 롤아웃도 일어나지 않는다. 그렇다면 기다리면 바뀔까. 파일이 바뀔 때까지 1초마다 들여다보게 해 둔다.

```bash
kubectl exec deployment/farm-web -- sh -c 'until grep -q ping /etc/nginx/conf.d/default.conf; do sleep 1; done; ls -la /etc/nginx/conf.d'
kubectl exec deployment/farm-web -- wget -qO- http://127.0.0.1/ping
```

```text
…
drwxr-xr-x    2 root     root          4096 Dec 28 11:38 ..2026_12_28_11_38_18.1789429108
lrwxrwxrwx    1 root     root            32 Dec 28 11:38 ..data -> ..2026_12_28_11_38_18.1789429108
lrwxrwxrwx    1 root     root            19 Dec 28 11:25 default.conf -> ..data/default.conf

wget: server returned error: HTTP/1.1 404 Not Found
```

58초 뒤에 파일이 바뀌었다. 같은 일을 열두 번 재 보았을 때는 빠르면 10초, 늦으면 82초였다. 노드의 kubelet이 제 파드를 [주기적으로 돌아보며](https://kubernetes.io/docs/concepts/configuration/configmap/#mounted-configmaps-are-updated-automatically) 맞추기 때문에 언제 차례가 오느냐에 따라 다르다. 바뀌는 순간은 깔끔하다. 새 내용을 다른 폴더에 다 적은 다음 `..data`라는 바로 가기가 가리키는 곳만 바꾸므로, 반쯤 적힌 파일을 앱이 읽는 일은 없다.

그런데 파일이 바뀌었는데도 `/ping`은 여전히 404다. nginx는 뜰 때 설정을 읽고 그 뒤로는 파일을 다시 보지 않는다. `kubectl exec deployment/farm-web -- nginx -s reload`로 다시 읽으라고 시키면 그제야 `web ok`가 나온다. 그것도 명령이 들어간 파드 하나만 그렇고, 다른 하나는 아직 404다.

![컨피그맵을 고친 뒤 환경 변수는 끝까지 그대로, 파일은 58초 뒤에 바뀌고 nginx는 다시 읽어야 바뀌는 시간표](/images/study-kubernetes/21-when-applied-light.png)
![컨피그맵을 고친 뒤 환경 변수는 끝까지 그대로, 파일은 58초 뒤에 바뀌고 nginx는 다시 읽어야 바뀌는 시간표](/images/study-kubernetes/21-when-applied-dark.png)

새 값이 앱에 닿기까지 문턱이 둘 있는 셈이다. 컨피그맵에서 파드까지, 파드에서 앱까지다. 파일은 첫째 문턱을 저절로 넘지만 둘째는 앱에 달렸다. 환경 변수는 첫째부터 넘지 못한다. 프로세스가 시작할 때 한 번 받는 값이라, 이미 도는 프로세스의 것을 밖에서 바꿀 길이 없다.

### 다시 띄우기

가장 단순하고 확실한 방법은 파드를 새로 띄우는 것이다. 틀이 그대로여도 롤아웃을 시키는 명령이 있다.

```bash
kubectl rollout restart deployment/farm-api deployment/farm-web
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
```

```text
deployment.apps/farm-api restarted
deployment.apps/farm-web restarted

…
deployment "farm-api" successfully rolled out

{"message": "모종 철이 시작됐습니다", "version": "2.0", "pod": "farm-api-5898d4794c-dvfft"}
```

`rollout restart`는 틀에 `kubectl.kubernetes.io/restartedAt`이라는 애너테이션으로 지금 시각을 적는다. 틀이 달라졌으니 20장에서 본 롤아웃이 그대로 일어나고, 새로 뜬 파드는 새 값을 읽는다. 프로브와 `preStop`을 갖춘 farm-api라면 그동안에도 요청이 끊기지 않는다.

고치고 나서 다시 띄우는 것을 잊으면 더 고약한 일이 생긴다. 당장은 아무 일도 없다. 며칠 뒤 파드 하나가 새로 만들어지면 그 파드만 새 값을 읽고, 같은 앱의 파드들이 서로 다른 설정으로 돈다. 고친 사람은 이미 잊었을 때다.

## 4. 시크릿

다음은 비밀번호다. 17장에서 시험 삼아 데이터베이스를 띄울 때는 매니페스트에 `DB_PASSWORD`의 값을 그대로 적었다. 그 파일을 Git에 올리면 저장소를 볼 수 있는 사람이 모두 비밀번호를 본다. 나중에 지워도 옛 커밋에 남는다. 컨피그맵으로 옮겨도 파일만 달라질 뿐 마찬가지다.

비밀번호, 토큰, 인증서처럼 보여서는 안 되는 값은 **시크릿**(Secret)에 담는다. 생김새와 쓰는 법은 컨피그맵과 거의 같다. 이번에는 파일로 적지 않고 명령으로 만든다. 값이 든 파일을 남기지 않으려는 것이다. 다만 명령은 셸의 기록에 남으니, 진짜 비밀번호라면 `--from-literal` 대신 파일에서 읽는 `--from-file`을 쓰고 그 파일을 지운다.

```bash
kubectl create secret generic farm-db --from-literal=password=change-me-please
kubectl describe secret farm-db
```

```text
secret/farm-db created

Name:         farm-db
…
Type:  Opaque

Data
====
password:  16 bytes
```

`describe`는 값 대신 길이만 보여 준다. 앱에는 `farm-api.yaml`의 `envFrom` 묶음 아래에 이렇게 이어 적는다.

```yaml
          env:
            - name: DB_PASSWORD       # 앱이 읽는 이름
              valueFrom:
                secretKeyRef:
                  name: farm-db       # 시크릿의 이름
                  key: password       # 그 안의 키
```

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- printenv GREETING DB_PASSWORD
```

```text
…
모종 철이 시작됐습니다
change-me-please
```

매니페스트에는 이제 시크릿의 이름만 적혀 있어 Git에 올려도 된다. 컨피그맵의 키 하나를 이렇게 넣을 때는 `secretKeyRef` 대신 `configMapKeyRef`를 쓴다.

### base64는 암호화가 아니다

`describe`가 가려 주던 값은 다른 명령으로 바로 나온다.

```bash
kubectl get secret farm-db -o yaml
echo Y2hhbmdlLW1lLXBsZWFzZQ== | base64 -d
```

```text
apiVersion: v1
data:
  password: Y2hhbmdlLW1lLXBsZWFzZQ==
kind: Secret
…

change-me-please
```

알아볼 수 없는 글자로 보이지만 열쇠 없이 명령 하나로 풀렸다. **base64**는 어떤 바이트든 영문과 숫자로 옮겨 적는 방법이다. 인증서나 이진 파일처럼 YAML에 그대로 적을 수 없는 것까지 담으려고 이렇게 적을 뿐, 숨기려는 것이 아니다. API가 YAML이나 JSON으로 주고받을 때의 표기일 뿐이어서, 클러스터의 저장소인 etcd에는 [원래 글자 그대로](https://kubernetes.io/docs/concepts/configuration/secret/) 들어 있다.

그래서 시크릿의 매니페스트도 Git에 올리지 않는다. 비밀번호를 그대로 적은 것과 다르지 않다. 그러면 시크릿은 어디에 적어 두느냐는 물음이 남는데, 암호화해서 Git에 두거나 바깥의 비밀 저장소에서 가져오는 방법을 [47장](/study/kubernetes/47-supply-chain-secrets)에서 다룬다.

::: warning 줄바꿈이 따라 들어간다
매니페스트의 `data`에 넣으려고 `echo change-me-please | base64`로 값을 만들면 `Y2hhbmdlLW1lLXBsZWFzZQo=`가 나온다. 끝이 다르다. `echo`가 붙인 줄바꿈까지 비밀번호가 된 것이다. 눈으로는 같아 보이는데 접속만 거절당한다. `printf %s change-me-please | base64`로 만들거나, `data` 대신 [`stringData`](https://kubernetes.io/docs/concepts/configuration/secret/#restriction-names-data)에 원래 글자를 적어 API 서버가 옮기게 한다. `describe`에 찍히는 길이가 글자 수보다 1 크면 이것부터 의심한다.
:::

### 누가 볼 수 있나

암호화도 아니라면 컨피그맵과 무엇이 다를까. 값을 담은 그릇이 다르니 다루는 규칙을 따로 둘 수 있다는 점이 다르다. 컨피그맵은 보여 주고 시크릿은 막는 권한을 줄 수 있고, `describe`나 `kubectl diff`는 값을 가려 준다. 파일로 붙이면 노드의 디스크가 아니라 메모리에만 놓였다가 파드와 함께 사라진다. 규칙을 두지 않으면 아무것도 지켜지지 않는다는 말이기도 하다. 지금 `farm-db`의 값을 볼 수 있는 사람은 다음과 같다.

- 시크릿을 읽을 권한이 있는 사람. `get`만이 아니라 `list`로도 값이 나온다.
- `farm`에 파드를 만들 수 있는 사람. 시크릿을 넣은 파드를 띄워 로그로 찍으면 된다.
- farm-api 파드에 `kubectl exec`로 들어갈 수 있는 사람. 방금 `printenv`로 보았다.
- etcd나 그 백업 파일에 손댈 수 있는 사람.

앞의 셋은 권한의 문제라 [43장](/study/kubernetes/43-auth-rbac)에서 좁히고, 마지막은 저장할 때 암호화하는 47장의 설정으로 막는다.

### 환경 변수로 줄까, 파일로 줄까

시크릿도 컨피그맵처럼 파일로 붙일 수 있다. `volumes`에서 `configMap` 대신 `secret`을 쓰고, 이름은 `secretName`에 적는다.

| 견줄 것 | 환경 변수 | 파일 |
|---|---|---|
| 고친 값이 들어오는 때 | 파드를 새로 띄울 때 | 1분 안팎 |
| 알맞은 값 | 짧은 글자 | 설정 파일, 인증서 |
| 새어 나가기 쉬운 곳 | 로그, 자식 프로세스 | 파일을 읽을 수 있는 사용자 |

환경 변수는 앱을 고치지 않아도 되어 편하지만, 앱이 띄운 다른 프로그램이 그대로 물려받고 오류를 보고할 때 환경 변수를 통째로 찍는 앱도 있다. 앱이 파일에서 읽을 줄 안다면 비밀값은 파일로 주는 편이 낫다. farm-api는 환경 변수만 읽으므로 여기서는 그대로 둔다. 파일로 줄 때는 앱을 돌리는 사용자가 그 파일을 읽을 수 있어야 하는데, 권한을 맞추는 법은 [45장](/study/kubernetes/45-pod-security)에 있다.

방금 만든 시크릿의 `Type`은 `Opaque`였다. 속을 따지지 않는다는 뜻이다. 쓸 데가 정해진 것들은 종류가 따로 있어서 키의 이름까지 정해져 있다. 웹 서버의 인증서를 담는 `kubernetes.io/tls`는 `tls.crt`와 `tls.key`가 있어야 하고, 비공개 레지스트리에서 이미지를 받을 때 쓰는 로그인 정보는 `kubernetes.io/dockerconfigjson`에 담는다. 뒤의 것은 `kubectl create secret docker-registry`로 만들고, 파드의 `imagePullSecrets`에 [그 이름을 적는다](https://kubernetes.io/docs/tasks/configure-pod-container/pull-image-private-registry/). 빠뜨리면 레지스트리가 거절해서 파드가 12장에서 본 `ImagePullBackOff`에 머문다. 인증서를 담아 쓰는 모습은 [36장](/study/kubernetes/36-ingress)에서 본다. 나머지 종류는 [공식 문서의 표](https://kubernetes.io/docs/concepts/configuration/secret/#secret-types)에 있다.

## 5. 바꾸지 못하게 하기

3절의 방식에는 허점이 하나 더 있다. 새 인사말이 마음에 들지 않아 20장에서 배운 `rollout undo`를 친다고 하자. 옛 파드의 틀이 돌아오지만, 그 틀에도 `farm-config`라는 이름만 적혀 있다. 그 이름을 따라가면 이미 고친 값이 있다. 파드는 새로 뜨는데 인사말은 돌아오지 않는다.

고치는 대신 새로 만들면 풀린다. 이름 뒤에 번호를 붙여 하나 더 만들고, 고치지 못하게 잠가 둔다.

```yaml
# farm-config-2.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: farm-config-2       # 이름이 다르다
immutable: true             # 만든 뒤로는 고칠 수 없다
data:
  GREETING: 수확 철이 시작됐습니다
```

`farm-api.yaml`의 `configMapRef`도 `farm-config-2`를 가리키게 고친다. 틀이 바뀌었으니 이번에는 `restart`를 시키지 않아도 된다.

```bash
kubectl apply -f farm-config-2.yaml
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- printenv GREETING
```

```text
configmap/farm-config-2 created

deployment.apps/farm-api configured
service/farm-api unchanged

…
deployment "farm-api" successfully rolled out

수확 철이 시작됐습니다
```

이제 되돌려 본다.

```bash
kubectl rollout undo deployment/farm-api
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- printenv GREETING
```

```text
Warning: …
deployment.apps/farm-api rolled back

…
deployment "farm-api" successfully rolled out

모종 철이 시작됐습니다
```

앱의 판을 되돌리듯 설정도 함께 돌아왔다. 옛 틀이 가리키는 `farm-config`가 손대지 않은 채 남아 있기 때문이다.

![같은 이름을 고쳐 쓰면 옛 리비전도 새 값을 읽고, 이름에 판을 붙이면 리비전마다 제 설정을 읽는 모습](/images/study-kubernetes/21-versioned-config-light.png)
![같은 이름을 고쳐 쓰면 옛 리비전도 새 값을 읽고, 이름에 판을 붙이면 리비전마다 제 설정을 읽는 모습](/images/study-kubernetes/21-versioned-config-dark.png)

왼쪽에서는 두 리비전이 컨피그맵 하나를 함께 가리켜서, 고치는 순간 옛 리비전의 설정까지 바뀐다. 오른쪽에서는 리비전마다 제 것을 가리킨다.

`immutable`은 이 약속을 지키게 하는 자물쇠다. 급한 김에 `farm-config-2`의 값을 고쳐 넣으면 이렇게 거절당한다.

```text
The ConfigMap "farm-config-2" is invalid: data: Forbidden: field is immutable when `immutable` is set
```

`immutable: false`로 되돌리는 것도 안 되니, 바꾸려면 새 이름으로 만들어야 한다. 시크릿에도 같은 칸이 있다. 덤도 있다. 바뀔 일이 없는 것은 kubelet이 [지켜보지 않아도 되므로](https://kubernetes.io/docs/concepts/configuration/configmap/#configmap-immutable), 파드가 아주 많은 클러스터에서는 API 서버의 짐이 줄어든다.

번호를 손으로 붙이다 보면 틀의 이름을 고치는 것을 빠뜨리기 쉽다. [54장](/study/kubernetes/54-kustomize)의 Kustomize는 번호 대신 내용의 해시를 이름 뒤에 붙이고, 틀에 적힌 이름까지 함께 고쳐 준다. 4장에서 본 대로 해시는 내용이 한 글자만 달라도 달라지므로 고칠 때마다 새 이름이 된다. [53장](/study/kubernetes/53-helm)의 헬름에서는 이름을 그대로 두고, 설정의 해시를 틀의 애너테이션에 적어 두는 방법을 흔히 쓴다. 설정이 바뀌면 틀도 바뀌니 롤아웃이 저절로 일어난다. 안 쓰게 된 옛 컨피그맵은 저절로 지워지지 않으니, 되돌아갈 일이 없어지면 치운다.

이 스터디는 읽기 쉽도록 이름을 `farm-config` 하나로 두고 이어 간다. 파일의 `configMapRef`를 `farm-config`로 돌려놓고 `kubectl apply -f farm-api.yaml`을 친 다음, `kubectl delete configmap farm-config-2`로 치운다.

::: tip 핵심 정리
- 이미지에는 어디서나 같은 것만 담는다. 곳마다 다른 값은 컨피그맵에, 보여서는 안 되는 값은 시크릿에 두고 파드가 뜰 때 넣어 준다.
- 환경 변수로 넣은 값은 파드를 새로 띄워야 바뀐다. 파일로 붙인 것은 1분 안팎에 바뀌지만 앱이 다시 읽어야 쓰인다.
- 컨피그맵을 고친 다음에는 `kubectl rollout restart`를 친다. 잊으면 나중에 새로 뜬 파드만 새 값으로 돈다.
- 시크릿의 base64는 옮겨 적는 방법이지 암호화가 아니다. 매니페스트를 Git에 올리지 않고, 읽을 수 있는 사람을 권한으로 좁힌다.
- `rollout undo`는 설정을 되돌리지 않는다. 이름에 판을 붙여 새로 만들고 `immutable`로 잠그면 설정도 함께 돌아온다.
:::

## 문제로 확인하기

::: quiz 확인
소라가 `farm-config`의 `GREETING`을 고쳐 `kubectl apply`했다. 그날은 아무 일도 없었는데, 며칠 뒤부터 농장주들이 인사말이 볼 때마다 다르다고 한다. farm-api는 `envFrom`으로 이 컨피그맵을 읽는다. 무슨 일이 있었던 것인가?

```text
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-5db8555dfc-hztpn   1/1     Running   0          11m
farm-api-5db8555dfc-xs9qv   1/1     Running   0          4d
farm-api-5db8555dfc-z5x9x   1/1     Running   0          4d
```

1. 서비스가 다른 네임스페이스의 파드에도 요청을 보내고 있다
2. kubelet이 `hztpn`의 환경 변수만 먼저 고쳤고 나머지 둘은 차례를 기다린다
3. 컨피그맵을 고친 뒤 새로 만들어진 `hztpn`만 새 값을 읽었다
4. 롤아웃이 멈춰 옛 판의 파드 둘이 남아 있다

답: 3

환경 변수는 컨테이너가 시작할 때 한 번 받는다. 나흘 된 둘은 고치기 전에 떠서 옛 값을 가지고 있고, 11분 전에 어떤 까닭으로 다시 만들어진 하나만 새 값을 읽었다. `kubectl rollout restart deployment/farm-api`로 셋을 모두 새로 띄우면 같아진다.

기다려도 나머지 둘은 바뀌지 않는다. kubelet이 때마다 맞춰 주는 것은 볼륨으로 붙인 파일이다. 롤아웃이 멈춘 것이라면 이름의 가운데 글자가 둘로 갈렸을 텐데, 여기서는 셋이 모두 `5db8555dfc`다.
:::

::: quiz 확인
farm-api가 데이터베이스에 접속하지 못하고 비밀번호가 틀렸다는 오류를 낸다. 비밀번호는 `sprout-2027`, 열한 글자다. 시크릿은 `echo sprout-2027 | base64`로 만든 값을 매니페스트의 `data`에 적어 넣었다. `describe`의 끝은 이렇다. 무엇을 고쳐야 하는가?

```text
Data
====
password:  12 bytes
```

1. 줄바꿈이 섞여 들어간 값을 `printf %s`로 다시 만들어 넣는다
2. base64로 두 번 옮겨 적어 길이를 맞춘다
3. 종류가 `Opaque`이므로 비밀번호용 종류로 바꾼다
4. 환경 변수로는 비밀번호를 줄 수 없으니 파일로 붙인다

답: 1

열한 글자인데 12바이트다. `echo`는 글 뒤에 줄바꿈을 하나 붙이고, 그것까지 base64로 옮겨졌다. 앱은 줄바꿈이 달린 비밀번호로 접속하니 거절당한다. `kubectl create secret generic`의 `--from-literal`이나 매니페스트의 `stringData`를 쓰면 이런 일이 없다.

`describe`가 세는 것은 base64를 푼 원래 값의 길이다. 두 번 옮겨 적으면 앱은 base64 글자를 비밀번호로 받게 된다. `Opaque`는 속을 따지지 않는 종류일 뿐 값을 바꾸지 않는다.
:::

::: quiz 확인
farm-api 1.0이 `farm-config`의 `GREETING: 봄 농사를 시작합니다`로 돌고 있었다. 개발자가 같은 컨피그맵의 값을 `여름 장마에 대비하세요`로 고치고, 이미지도 2.0으로 바꿔 함께 올렸다. 2.0에 문제가 있어 `kubectl rollout undo deployment/farm-api`를 쳤고 롤아웃도 끝났다. 지금 farm-api가 돌려주는 인사말은 무엇인가?

답: 여름 장마에 대비하세요 | 여름 | 여름 장마 | 여름 인사말

이미지는 1.0으로 돌아가지만 인사말은 여름의 것이다. `undo`가 되돌린 틀에는 `farm-config`라는 이름만 적혀 있고, 새로 뜬 파드는 그 이름에 지금 들어 있는 값을 읽는다.

봄의 인사말까지 돌려놓으려면 컨피그맵도 옛 값으로 고친 다음 다시 띄워야 한다. 처음부터 `farm-config-2`를 새로 만들어 가리켰다면 `undo` 한 번으로 둘 다 돌아왔을 것이다.
:::

## 다음 챕터

[데몬셋: 노드마다 하나씩](/study/kubernetes/22-daemonset)에서는 몇 개가 아니라 노드마다 하나씩 떠 있어야 하는 것을 다룬다. 로그를 모으는 프로그램처럼, 노드가 늘면 따라 늘고 줄면 따라 주는 파드다.
