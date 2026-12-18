# 03-storage: 데이터 저장

| 방식 | 데이터가 유지되는 범위 |
|---|---|
| emptyDir | Pod가 살아 있는 동안 |
| hostPath | 그 노드에 계속 |
| PV/PVC | PV의 회수 정책(`Retain`/`Delete`)에 따라 |

## emptyDir, hostPath

파일: [`1-emptydir.yaml`](1-emptydir.yaml), [`2-hostpath.yaml`](2-hostpath.yaml)

```bash
kubectl apply -f 03-storage/1-emptydir.yaml
kubectl logs log-share-pod -c sidecar-processor   # 다른 컨테이너가 쓴 로그가 보임

kubectl apply -f 03-storage/2-hostpath.yaml
docker exec <k3d 노드 이름> cat /data/node-log/hello.txt   # hello from pod (예: k3d-k8s-lab-server-0)
```

## 정적 볼륨 (PV를 직접 만듦)

파일: [`3-pv-pvc.yaml`](3-pv-pvc.yaml), [`3-pvc-default-class.yaml`](3-pvc-default-class.yaml)

```bash
kubectl apply -f 03-storage/3-pv-pvc.yaml
kubectl get pvc my-pvc   # Bound, VOLUME=manual-pv

kubectl apply -f 03-storage/3-pvc-default-class.yaml
kubectl get pvc pvc-default-class   # 적지 않은 STORAGECLASS가 local-path로 채워짐
```

`pvc-default-class`는 쓰는 Pod가 없어 Pending이 정상이다.

## 동적 볼륨 (PV가 자동으로 생김)

파일: [`4-storageclass.yaml`](4-storageclass.yaml)

```bash
kubectl apply -f 03-storage/4-storageclass.yaml
kubectl get pvc sc-pvc   # Bound, VOLUME=pvc-... (자동 생성)
```

## 정리할 때

`Retain`이라 PVC를 지워도 PV가 `Released` 상태로 남고 자동으로 재사용되지 않는다.
다시 실습하려면 PV도 지운다: `kubectl delete pv manual-pv`
