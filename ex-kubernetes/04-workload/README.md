# 04-workload

| 리소스 | 언제 쓰나 |
|---|---|
| Deployment | 어느 Pod든 똑같은 서버 (웹, API) |
| DaemonSet | 노드마다 하나씩 필요한 것 (로그 수집, 모니터링) |
| StatefulSet | Pod마다 이름과 데이터가 달라야 하는 것 (DB) |
| Job / CronJob | 끝이 있는 작업 / 그것을 주기적으로 |
| HPA | 부하에 따라 Pod 수 조절 |

## Deployment: 업데이트와 롤백

```bash
kubectl -n ex-k8s apply -f 04-workload/1-deployment.yaml
kubectl -n ex-k8s rollout status deploy/myapp-deployment

# 정상 업데이트
kubectl -n ex-k8s set image deploy/myapp-deployment nginx=nginx:1.26
kubectl -n ex-k8s rollout status deploy/myapp-deployment
kubectl -n ex-k8s rollout history deploy/myapp-deployment                  # revision 1, 2
kubectl -n ex-k8s get rs -l app=myapp                                      # 버전마다 ReplicaSet이 하나씩

# 일부러 없는 이미지로 바꾸기
kubectl -n ex-k8s set image deploy/myapp-deployment nginx=nginx:no-such-tag
kubectl -n ex-k8s rollout status deploy/myapp-deployment --timeout=20s     # 끝나지 않고 timeout
kubectl -n ex-k8s get pod -l app=myapp                                     # 새 Pod만 실패, 기존 3개는 계속 Running

# 롤백
kubectl -n ex-k8s rollout undo deploy/myapp-deployment                     # 직전 버전(1.26)으로
kubectl -n ex-k8s rollout status deploy/myapp-deployment
```

롤백할 때 `previously managed with 'kubectl apply'` 경고가 나온다. 파일은 그대로라서 다음 `apply` 때 파일의 버전으로 바뀐다는 뜻이다.
실무에서는 롤백 후 파일의 이미지도 맞춰 둔다.

특정 버전으로 되돌리려면 `rollout undo ... --to-revision=<번호>`를 쓴다.

## DaemonSet

```bash
kubectl -n ex-k8s apply -f 04-workload/2-daemonset.yaml
kubectl -n ex-k8s get ds log-agent           # DESIRED = 노드 수
kubectl -n ex-k8s logs ds/log-agent
```

## StatefulSet

```bash
kubectl -n ex-k8s apply -f 04-workload/3-statefulset.yaml
kubectl -n ex-k8s rollout status sts/db
kubectl -n ex-k8s get pod,pvc -l app=db                                  # db-0, db-1 순서대로 생성. PVC도 하나씩
kubectl -n ex-k8s exec db-1 -- wget -qO- http://db-0.db:8080             # 이름으로 특정 Pod에 접속

kubectl -n ex-k8s delete pod db-0                                        # 같은 이름으로 다시 생긴다
kubectl -n ex-k8s wait --for=condition=Ready pod/db-0
kubectl -n ex-k8s exec db-1 -- wget -qO- http://db-0.db:8080             # 처음 시각 그대로 = 데이터 유지
```

다시 생긴 직후에는 DNS에 이전 IP가 남아 timeout이 날 수 있다. 잠시 뒤 다시 실행한다.

StatefulSet을 지워도 PVC는 남는다: `kubectl -n ex-k8s delete pvc -l app=db`

## Job

```bash
kubectl -n ex-k8s apply -f 04-workload/4-job.yaml
kubectl -n ex-k8s logs -f job/db-migration-job
kubectl -n ex-k8s get job db-migration-job          # Complete

kubectl -n ex-k8s apply -f 04-workload/4-job-fail.yaml
kubectl -n ex-k8s get pod -l job-name=job-fail      # 최초 1번 + 재시도 1번 = Error Pod 2개
kubectl -n ex-k8s get job job-fail                  # 1분쯤 뒤 Failed
```

## CronJob

새벽 2시까지 기다리지 않고 바로 한 번 실행해 본다.

```bash
kubectl -n ex-k8s apply -f 04-workload/5-cronjob.yaml
kubectl -n ex-k8s create job --from=cronjob/daily-db-backup manual-backup
kubectl -n ex-k8s logs -f job/manual-backup
```

## HPA

```bash
kubectl -n ex-k8s apply -f 04-workload/6-hpa.yaml
kubectl -n ex-k8s get hpa -w    # 터미널 1: 처음에는 <unknown>, 잠시 후 cpu: 0%/80%

# 터미널 2: Pod 하나에 2분간 CPU 부하 → REPLICAS가 2에서 3으로
kubectl -n ex-k8s exec deploy/nginx-deployment -- sh -c 'timeout 120 yes > /dev/null'
```

부하가 끝나도 바로 줄지 않고 기본 5분쯤 지켜본 뒤 2개로 돌아간다.
