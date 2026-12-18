# 08-kustomize: 환경별 YAML 관리

공통 YAML(`base`)은 그대로 두고 환경마다 다른 부분만 `overlays`에 적는다.

```
base/                 공통 Deployment (web + memcached, replicas 1)
overlays/dev/         이름 앞에 dev-, label과 annotation 추가
overlays/prod/        replicas 5, memcached 제거, org label 제거, 이름 앞에 prod-
```

```bash
kubectl kustomize 08-kustomize/overlays/prod   # 적용하지 않고 결과만 출력
kubectl diff -k 08-kustomize/overlays/prod     # 클러스터의 현재 상태와 비교

kubectl apply -k 08-kustomize/overlays/dev
kubectl apply -k 08-kustomize/overlays/prod
kubectl get deploy dev-my-app prod-my-app

kubectl delete -k 08-kustomize/overlays/dev
kubectl delete -k 08-kustomize/overlays/prod
```

리소스가 많아지면 폴더마다 `kustomization.yaml`을 두고, 상위에서는 폴더 이름만 적는다.

```yaml
resources:
  - db        # db/kustomization.yaml을 읽는다
  - nginx
```
