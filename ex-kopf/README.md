# ex-kopf

[kopf](https://kopf.readthedocs.io/)(Kubernetes Operator Pythonic Framework) 학습용 예제 모음.
operator(리소스 변화를 감시해 자동으로 처리하는 프로그램)의 기본 동작을 하나씩 확인한다.

## 사전 준비

- CRD가 처음이면 [`ex-kubernetes/09-crd`](../ex-kubernetes/09-crd/)를 먼저 본다
- Python >= 3.11, [uv](https://docs.astral.sh/uv/)
- kubectl로 접속 가능한 Kubernetes 클러스터 (예: `k3d cluster create`, 예제는 k3s v1.35 기준)
- 의존성 설치: `uv sync` (kopf 1.45, kubernetes 37)
- CRD 등록: `kubectl apply -f manifests/crd.yaml` → 학습용 리소스 `Memo`(`kubectl get memo`)
- 08만 추가로: Docker, [k3d](https://k3d.io/) (로컬 이미지를 클러스터에 넣는 데 사용)

## 구조

```
ex-kopf/
├── manifests/      # 공용 CRD(crd.yaml)와 선언 파일 key 설명
├── 01-.../         # 예제 하나 = 폴더 하나: ex<번호>.py + 그 예제의 Memo 선언 파일
├── ...
└── 08-deploy/      # Dockerfile, rbac.yaml, deployment.yaml
```

## 실행

```
uv run kopf run -n default --standalone 01-first-handler/ex1.py   # 터미널 1: operator
kubectl apply / patch / delete ...                               # 터미널 2: 파일 하단 "확인" 명령
```

- `-n default`: default 네임스페이스만 감시. `--standalone`: 여러 operator 간 조율(peering) 없이 단독 실행
- 명령은 모두 `ex-kopf/`에서 실행한다
- 리소스 이름: `ex<번호>-<이름>`, 선언 파일: `<예제 폴더>/<리소스 이름>.yaml`
- 예제마다 operator를 Ctrl+C로 끄고 다음 파일로 다시 실행한다 (handler가 섞이지 않게)
- 08만 로컬 실행 대신 클러스터에 배포한다 (아래 [08 실행](#08-실행))

## 목차

| # | 폴더 | 내용 |
|---|------|------|
| 1 | [`01-first-handler`](01-first-handler/) | 첫 operator: `@kopf.on.create`, handler 인자(`spec`, `name`, `logger`, `**kwargs` 필수), 반환값 → `status.<handler 이름>` |
| 2 | [`02-lifecycle`](02-lifecycle/) | 생애주기: `on.update`(`diff`/`old`/`new`, label·annotation도 반응, status는 무시), `on.resume`, `on.delete`, 꺼진 동안의 변경 따라잡기 |
| 3 | [`03-finalizer`](03-finalizer/) | finalizer(삭제 전 정리 훅): 삭제가 멈추는 원리, operator 재시작으로 마무리, 강제 제거, `optional=True` |
| 4 | [`04-error-retry`](04-error-retry/) | 에러와 재시도: `kopf.TemporaryError(delay=)`, `kopf.PermanentError`, 일반 예외, `retries`/`backoff`, `retry` 인자, 멱등성 |
| 5 | [`05-child-resource`](05-child-resource/) | 하위 리소스: Memo → ConfigMap 생성, `kopf.adopt`(ownerReferences, 소유자 정보) → Memo 삭제 시 GC로 함께 삭제, 409 Conflict 처리 |
| 6 | [`06-status-event-filter`](06-status-event-filter/) | 사용자에게 보이기: `patch.status`, Event(`kopf.info`/`kopf.warn`), 필드 단위 handler(`field=`), `labels=`/`when=` 필터 |
| 7 | [`07-reconcile-timer-daemon`](07-reconcile-timer-daemon/) | reconcile(원하는 상태로 계속 맞추기): `@kopf.timer`로 ConfigMap 삭제·변조 복구, `@kopf.daemon`과 `stopped` 신호(async로 작성) |
| 8 | [`08-deploy`](08-deploy/) | 클러스터에 배포: 07의 ex7을 이미지로 빌드(`Dockerfile`), ServiceAccount·RBAC(`rbac.yaml`), Deployment·liveness probe(`deployment.yaml`) |

## 08 실행

로컬에서 돌던 operator(07 등)는 먼저 끈다. 둘이 동시에 돌면 같은 Memo를 함께 처리한다.

```
docker build -f 08-deploy/Dockerfile -t ex8-operator:0.1 .   # ex-kopf/에서 (context에 07의 ex7.py 필요)
k3d image import ex8-operator:0.1 -c <클러스터 이름>          # 로컬 이미지를 k3d 노드에 넣기 (이름 확인은 아래 참고)
kubectl apply -f 08-deploy/rbac.yaml -f 08-deploy/deployment.yaml
kubectl rollout status deploy/ex8-operator
kubectl logs -f deploy/ex8-operator                         # 터미널 1: operator 로그

kubectl apply -f 08-deploy/ex8-memo.yaml                    # 터미널 2: ex7과 같은 동작을 확인
kubectl get cm ex8-memo-cm -o jsonpath='{.data}'            # {"text":"in-cluster"}
kubectl patch cm ex8-memo-cm --type merge -p '{"data":{"text":"hacked"}}'   # 10초 안에 복구
```

- `<클러스터 이름>`은 `k3d cluster list`의 `NAME` 열이다 (예: `k8s-lab`). kubectl context 이름(`k3d-k8s-lab`)에서 `k3d-`를 뺀 것과 같고, context 이름을 그대로 넣으면 클러스터를 못 찾는다
- RBAC를 빼고 배포해 보면 로그에 `APIForbiddenError(... cannot list ...)`가 반복된다. kopf는 `-n default`여도 시작할 때 CRD·namespace 목록을 클러스터 범위로 조회하므로 ClusterRole이 필요하다
- 정리는 Memo → operator 순서로 한다. operator를 먼저 지우면 finalizer를 뗄 주체가 없어 Memo 삭제가 멈춘다 (03)
  ```
  kubectl delete memo ex8-memo
  kubectl delete -f 08-deploy/deployment.yaml -f 08-deploy/rbac.yaml
  ```

## 전체 정리

Memo → (operator 종료) → CRD 순서로 지운다.

```
kubectl delete memo --all                     # finalizer를 뗄 operator가 켜진 채로
kubectl delete -f manifests/crd.yaml
```

- 주의: delete handler(02·03)나 daemon(07·08)이 있던 Memo에는 finalizer가 붙어 있다. operator가 꺼져 있으면 Memo 삭제가 멈추므로 해당 예제 operator를 다시 켜거나 finalizer를 직접 뗀다 (03 하단 참고)
- 주의: CRD를 먼저 지우면 남은 Memo도 함께 지워지는데, kopf가 감시를 멈춰서 operator가 켜져 있어도 finalizer가 안 떼진다 → CRD 삭제가 Terminating에서 멈춘다. 이때도 finalizer를 직접 떼면 마무리된다
