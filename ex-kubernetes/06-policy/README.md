# 06-policy

`team-a`, `dev-ns` 네임스페이스는 파일 안에 적혀 있어 `-n`을 붙이지 않는다.

## ResourceQuota, LimitRange

```bash
kubectl apply -f 06-policy/1-quota-a-limitrange.yaml
kubectl apply -f 06-policy/1-quota-b-pod.yaml
kubectl -n team-a describe quota            # 사용량 / 한도

kubectl apply -f 06-policy/1-quota-c-fail.yaml  # 거부: minimum memory usage per Container is 99Mi, but request is 64Mi
```

## RBAC

`--as`로 다른 유저인 것처럼 권한을 확인한다.

```bash
kubectl apply -f 06-policy/2-rbac.yaml
kubectl auth can-i delete pods --as dev-user -n dev-ns    # yes
kubectl auth can-i get secrets --as dev-user -n dev-ns    # no (Role에 없음)
kubectl auth can-i get pods --as dev-user -n default      # no (다른 네임스페이스)
```

## ServiceAccount

```bash
kubectl -n ex-k8s apply -f 06-policy/3-serviceaccount.yaml
D=/var/run/secrets/kubernetes.io/serviceaccount
kubectl -n ex-k8s exec deploy/secure-app -- ls $D       # No such file (자동 마운트 꺼짐)
kubectl -n ex-k8s exec deploy/web-dashboard -- ls $D    # token (직접 마운트)
```
