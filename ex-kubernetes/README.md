# ex-kubernetes

YAML과 `kubectl`로 Kubernetes 기본 리소스를 실행해 보는 예제 모음.
예제마다 결과를 확인하는 명령이 있고, 일부러 실패시켜 원인을 찾아보는 예제도 있다.

## 목차

| 폴더 | 내용 |
|---|---|
| [`00-basics`](00-basics/) | `kubectl` 기본 명령: 생성, 조회, 접속, 수정, 고장 원인 찾기 |
| [`01-pod`](01-pod/) | init/sidecar 컨테이너, probe, securityContext |
| [`02-scheduling`](02-scheduling/) | nodeAffinity, taint/toleration, PriorityClass |
| [`03-storage`](03-storage/) | emptyDir, hostPath, PV/PVC, StorageClass |
| [`04-workload`](04-workload/) | Deployment, DaemonSet, StatefulSet, Job, CronJob, HPA |
| [`05-config`](05-config/) | ConfigMap, Secret |
| [`06-policy`](06-policy/) | ResourceQuota, LimitRange, RBAC, ServiceAccount |
| [`07-network`](07-network/) | Service, Ingress, NetworkPolicy |
| [`08-kustomize`](08-kustomize/) | base/overlay, patch, transformer |
| [`99-reference`](99-reference/) | 참고용 코드: kubeadm, etcd, Helm, Gateway API 등. **로컬에서 실행되지 않을 수 있다** |

## 시작하기

실습용 네임스페이스를 만들고 기본값으로 정한다. 이후 명령에는 `-n`을 붙이지 않는다.

```bash
kubectl config current-context    # 실습용 클러스터가 맞는지 확인
kubectl create namespace ex-k8s
kubectl config set-context --current --namespace=ex-k8s
```

모든 명령은 `ex-kubernetes/` 폴더에서 실행한다.

## 파일 이름과 주석

| 표시 | 의미 |
|---|---|
| `1-`, `2-` | 읽는 순서. 번호가 같으면 같은 주제 |
| `-a-`, `-b-` | 이 순서대로 적용해야 한다 |
| `-fail` | 일부러 실패시키는 예제. 오류가 나야 정상 |
| `[원본]` | 바꾸기 전 코드. 바꾼 이유가 `→` 뒤에 있다 |
| `[추가]` | 실행이나 비교를 위해 새로 넣은 코드 |
| `[k3d]` | k3d에 의존하는 설정 |

`[원본]`은 학습 노트에 적어 둔 코드를 말한다.

## k3d에 의존하는 부분

단일 노드 k3d(k3s v1.35.5)에서 확인했다. 다른 클러스터에서는 아래를 바꿔야 한다.

| 예제 | k3d | 다른 클러스터 |
|---|---|---|
| `03-storage` hostPath | 노드가 컨테이너라 `docker exec`로 확인 | 노드에 접속해 확인 |
| `03-storage` StorageClass | `rancher.io/local-path` | 환경에 맞는 provisioner (AWS: `ebs.csi.aws.com`) |
| `04-workload` StatefulSet | 기본 StorageClass `local-path` 사용 | 기본값이 없으면 `storageClassName` 지정 |
| `04-workload` HPA | metrics-server 기본 설치 | 없으면 설치 |
| `07-network` NodePort | 노드 컨테이너 안에서 확인 | `<노드 IP>:30080`으로 접속 |
| `07-network` Ingress | `ingressClassName: traefik` | 설치한 컨트롤러의 이름 (예: `nginx`) |
| `07-network` NetworkPolicy | 기본 지원 | 지원하는 CNI 필요 (Calico 등. Flannel만으로는 안 됨) |

## 전체 정리

```bash
kubectl config set-context --current --namespace=default    # 기본 네임스페이스 되돌리기
kubectl delete namespace ex-k8s team-a dev-ns --ignore-not-found

# 네임스페이스에 속하지 않아 따로 지운다
kubectl delete priorityclass high-priority --ignore-not-found
kubectl delete storageclass local-storage-demo --ignore-not-found
kubectl delete pv manual-pv --ignore-not-found
kubectl get pv    # local-storage-demo로 만든 PV가 Released로 남아 있으면 이름으로 지운다
```
