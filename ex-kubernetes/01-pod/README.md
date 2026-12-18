# 01-pod: Pod 구성, 상태 검사, 보안 설정

## init, sidecar 컨테이너

파일: [`1-multi-container.yaml`](1-multi-container.yaml)

```bash
kubectl apply -f 01-pod/1-multi-container.yaml
kubectl exec multi-container-pod -c main-app -- curl -s localhost/config.txt   # init이 만든 파일
kubectl logs multi-container-pod -c sidecar-logger                             # 같은 파일을 사이드카도 읽음
```

## probe

파일: [`2-probe.yaml`](2-probe.yaml), [`2-probe-fail.yaml`](2-probe-fail.yaml)

| 종류 | 질문 | 실패하면 |
|---|---|---|
| startup | 구동이 끝났나? | 컨테이너 재시작 (성공 전까지 나머지 검사는 대기) |
| liveness | 살아 있나? | 컨테이너 재시작 |
| readiness | 요청을 받을 수 있나? | Service 트래픽에서 제외 |

```bash
kubectl apply -f 01-pod/2-probe.yaml
kubectl get pod probe-all-cases-demo   # 잠시 후 3/3 Running

kubectl apply -f 01-pod/2-probe-fail.yaml
kubectl get pod probe-fail -w     # RESTARTS가 늘다가 CrashLoopBackOff (Ctrl+C로 종료)
kubectl describe pod probe-fail   # Liveness probe failed: ... statuscode: 404
```

## securityContext

파일: [`3-security-context.yaml`](3-security-context.yaml), [`3-security-context-fail.yaml`](3-security-context-fail.yaml)

```bash
kubectl apply -f 01-pod/3-security-context.yaml
kubectl exec security-context-demo -- id   # uid=1000 gid=3000 groups=2000,3000

kubectl apply -f 01-pod/3-security-context-fail.yaml
kubectl get pod security-context-fail   # CreateContainerConfigError (root 이미지라 거부)
```
