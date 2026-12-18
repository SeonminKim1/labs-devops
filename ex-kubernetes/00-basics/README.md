# 00-basics

`kubectl` 기본 명령을 nginx 하나로 이어서 써 본다: 만들기 → 조회 → 접속 → 바꾸기 → 고장 원인 찾기

매번 `-n ex-k8s`를 붙이기 번거로우면 기본 네임스페이스를 바꿔 둔다.

```bash
kubectl config set-context --current --namespace=ex-k8s    # 되돌리기: --namespace=default
```

## 1. 만들기

```bash
kubectl -n ex-k8s create deployment web --image=nginx:1.25 --replicas=2   # 명령형: 바로 만들기

# 만들지 않고 YAML 초안만 출력. 처음부터 손으로 쓰지 않아도 된다
kubectl -n ex-k8s create deployment web --image=nginx:1.25 --replicas=2 --dry-run=client -o yaml

kubectl -n ex-k8s delete deployment web
kubectl -n ex-k8s apply -f 00-basics/1-web.yaml                           # 선언형: 파일로 만들기
```

실무에서는 선언형을 쓴다. 파일이 남아 현재 상태를 알 수 있고 Git으로 관리할 수 있다.

## 2. 조회

```bash
kubectl -n ex-k8s get all                           # 주요 리소스 (ConfigMap, Secret 등은 안 나온다)
kubectl -n ex-k8s get pod -o wide                   # IP, 노드까지
kubectl -n ex-k8s get pod --show-labels
kubectl -n ex-k8s get pod -l app=web                # label로 고르기
kubectl -n ex-k8s get deploy web -o yaml            # 저장된 전체 내용
kubectl -n ex-k8s describe deploy web               # 사람이 읽기 쉬운 요약 + 이벤트
kubectl -n ex-k8s get pod -w                        # 변화를 계속 보기 (Ctrl+C로 종료)
kubectl -n ex-k8s top pod                           # CPU, 메모리 사용량

kubectl explain deployment.spec.strategy            # YAML key의 뜻이 궁금할 때
kubectl explain deployment.spec --recursive         # 쓸 수 있는 key 전체
```

## 3. 접속

```bash
kubectl -n ex-k8s exec -it deploy/web -- bash       # 컨테이너 안으로 (exit로 나오기)
kubectl -n ex-k8s logs deploy/web                   # Pod 하나를 골라 로그 출력. 계속 보려면 -f
kubectl -n ex-k8s port-forward deploy/web 9090:80   # 내 PC의 9090 → Pod의 80. 다른 터미널에서 curl localhost:9090

kubectl -n ex-k8s expose deployment web --port=80   # Service 만들기
# 일회용 Pod로 클러스터 안에서 호출. --rm이라 끝나면 지워진다
kubectl -n ex-k8s run tmp --rm -i --restart=Never --image=busybox:1.36 -- wget -qO- http://web
```

## 4. 바꾸기

```bash
kubectl -n ex-k8s scale deployment web --replicas=3
kubectl -n ex-k8s set image deployment/web nginx=nginx:1.26    # <컨테이너 이름>=<이미지>
kubectl -n ex-k8s edit deployment web                          # 에디터로 직접 수정
kubectl diff -n ex-k8s -f 00-basics/1-web.yaml                 # 파일과 현재 상태의 차이
kubectl -n ex-k8s apply -f 00-basics/1-web.yaml                # 파일 내용으로 되돌아감
kubectl -n ex-k8s replace --force -f 00-basics/1-web.yaml      # 지우고 새로 만듦 (잠시 중단됨)
```

명령으로 바꾼 값은 파일에 남지 않아, 다음 `apply` 때 파일 내용으로 덮인다.

## 5. 고장 원인 찾기

```bash
kubectl -n ex-k8s apply -f 00-basics/2-crash-fail.yaml
kubectl -n ex-k8s get pod crash                              # CrashLoopBackOff
kubectl -n ex-k8s describe pod crash                         # Exit Code와 이벤트
kubectl -n ex-k8s logs crash --previous                      # 죽은 이전 컨테이너의 로그 → ERROR: DB_HOST is not set
kubectl -n ex-k8s get events --sort-by=.lastTimestamp        # 네임스페이스에서 일어난 일을 시간순으로
```

이미지에 셸이나 `curl`이 없으면 도구가 든 컨테이너를 실행 중인 Pod에 잠시 붙인다.

```bash
POD=$(kubectl -n ex-k8s get pod -l app=web -o jsonpath='{.items[0].metadata.name}')
kubectl -n ex-k8s debug -it $POD --image=busybox:1.36 --target=nginx -- sh   # 안에서: wget -qO- localhost
```

| 상태 | 주로 볼 것 |
|---|---|
| `Pending` | `describe`의 이벤트 (자원 부족, taint, PVC) |
| `ImagePullBackOff` | `describe`의 이벤트 (이미지 이름, 태그, 인증) |
| `CreateContainerConfigError` | `describe`의 이벤트 (없는 ConfigMap/Secret) |
| `CrashLoopBackOff` | `logs --previous` |
| Running인데 접속 안 됨 | Service의 `selector`, Pod의 READY ([`07-network`](../07-network/)) |

## 정리

```bash
kubectl -n ex-k8s delete -f 00-basics/
kubectl -n ex-k8s delete service web
```
