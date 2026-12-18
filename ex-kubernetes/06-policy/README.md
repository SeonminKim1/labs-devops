# 06-policy: 자원 제한과 권한

`team-a`, `dev-ns` 네임스페이스를 따로 만들어 쓴다. 파일 안에 적혀 있어 그대로 적용하면 된다.

## ResourceQuota, LimitRange

파일: [`1-quota-a-limitrange.yaml`](1-quota-a-limitrange.yaml), [`1-quota-b-pod.yaml`](1-quota-b-pod.yaml), [`1-quota-c-fail.yaml`](1-quota-c-fail.yaml)

```bash
kubectl apply -f 06-policy/1-quota-a-limitrange.yaml
kubectl apply -f 06-policy/1-quota-b-pod.yaml
kubectl -n team-a describe quota   # 사용량 / 한도

# 거부: minimum memory usage per Container is 99Mi, but request is 64Mi
kubectl apply -f 06-policy/1-quota-c-fail.yaml
```

## RBAC

파일: [`2-rbac.yaml`](2-rbac.yaml)

`--as`로 다른 유저인 것처럼 권한을 확인한다.

```bash
kubectl apply -f 06-policy/2-rbac.yaml
kubectl auth can-i delete pods --as dev-user -n dev-ns   # yes
kubectl auth can-i get secrets --as dev-user -n dev-ns   # no (Role에 없음)
kubectl auth can-i get pods --as dev-user -n default     # no (다른 네임스페이스)
```

## ServiceAccount

파일: [`3-serviceaccount.yaml`](3-serviceaccount.yaml)

```bash
kubectl apply -f 06-policy/3-serviceaccount.yaml
D=/var/run/secrets/kubernetes.io/serviceaccount
kubectl exec deploy/secure-app -- ls $D      # No such file (자동 마운트 꺼짐)
kubectl exec deploy/web-dashboard -- ls $D   # token (직접 마운트)
```
