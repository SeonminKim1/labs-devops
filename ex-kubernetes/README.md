# ex-kubernetes

YAML과 `kubectl`로 Kubernetes 기본 리소스를 실행해 보는 예제 모음.
개인 학습 노트의 코드 중 k3d에서 확인할 수 있는 것을 골라 고쳤다.

학습 순서: `ex-kubernetes` → [`ex-crd`](../ex-crd/) → [`ex-kopf`](../ex-kopf/)

## 목차

| 폴더 | 내용 |
|---|---|
| [`00-basics`](00-basics/) | `kubectl` 기본 명령: 생성, 조회, 접속, 수정, 고장 원인 찾기 |
| [`01-pod`](01-pod/) | init/sidecar 컨테이너, probe, securityContext |
| [`02-scheduling`](02-scheduling/) | nodeAffinity, taint/toleration, PriorityClass |
| [`03-storage`](03-storage/) | emptyDir, hostPath, PV/PVC, StorageClass |
| [`04-workload`](04-workload/) | Deployment(롤백), DaemonSet, StatefulSet, Job, CronJob, HPA |
| [`05-config`](05-config/) | ConfigMap, Secret |
| [`06-policy`](06-policy/) | ResourceQuota, LimitRange, RBAC, ServiceAccount |
| [`07-network`](07-network/) | Service, Ingress, NetworkPolicy |
| [`08-kustomize`](08-kustomize/) | base/overlay, patch, transformer |
| [`99-reference`](99-reference/) | k3d에서 실행하지 않는 코드 모음: 클러스터 구축, etcd, Helm, Gateway API 등 |

## 실행

```bash
kubectl config current-context    # 실습용 클러스터가 맞는지 확인
kubectl create namespace ex-k8s   # 처음 한 번
```

명령은 `ex-kubernetes/`에서 실행한다. 파일 앞 번호는 읽는 순서이고, 번호가 같으면 같은 주제다.
`a`, `b`, `c`가 붙은 파일은 그 순서대로 적용해야 한다. `*-fail.yaml`은 일부러 실패시키는 예제라 오류가 나야 정상이다.

## 주석 표시

| 표시 | 의미 |
|---|---|
| `[원본]` | 노트에 있던 코드. 바꾼 이유를 `→` 뒤에 적었다 |
| `[추가]` | 노트에 없었지만 실행에 필요해서, 또는 비교용으로 넣은 것 |
| `[k3d]` | k3d(k3s)에 의존하는 설정. 다른 클러스터에서는 바꿔야 한다 |

들여쓰기와 설명 주석을 다듬은 것은 따로 표시하지 않았다.

## k3d에 의존하는 부분

k3d는 k3s를 Docker 컨테이너 안에서 실행한다. 단일 노드 k3s v1.35.5에서 확인했다.

| 파일 | k3d에서는 | 다른 클러스터에서는 |
|---|---|---|
| `03-storage/4-storageclass.yaml` | `rancher.io/local-path` | 환경에 맞는 provisioner (AWS는 `ebs.csi.aws.com`) |
| `03-storage/3-pv-pvc.yaml` | 기본 StorageClass가 있어 `storageClassName: manual`로 구분 | 기본 StorageClass가 있으면 동일 |
| `03-storage/2-hostpath.yaml` | 노드가 Docker 컨테이너라 `docker exec`로 확인 | 해당 노드에 접속해 확인 |
| `04-workload/6-hpa.yaml` | metrics-server 기본 설치 | 없으면 직접 설치 |
| `04-workload/3-statefulset.yaml` | 기본 StorageClass `local-path` 사용 | 기본 StorageClass가 없으면 `storageClassName` 지정 |
| `07-network/1-service.yaml` | NodePort가 Mac에 열려 있지 않아 노드 컨테이너 안에서 확인 | `<노드 IP>:30080`으로 접속 |
| `07-network/2-ingress-b-rule.yaml` | Traefik 기본 설치, `ingressClassName: traefik` | 설치한 컨트롤러의 이름 (예: `nginx`) |
| `07-network/3-networkpolicy-b-policy.yaml` | k3s에 내장된 기능이 정책을 적용 | 지원하는 CNI 필요 (Calico 등. Flannel만으로는 적용 안 됨) |

## 노트에서 실행 예제로 만들지 않은 것

- kubeadm 설치, etcd 백업, admission plugin, Gateway API, 추가 스케줄러, Helm 등의 코드는 [`99-reference`](99-reference/)에 있다 (실행 검증 안 함)
- CRD는 [`ex-crd`](../ex-crd/)에서 다룬다
- 개념 설명과 그림은 옮기지 않았다

## 전체 정리

```bash
kubectl delete namespace ex-k8s team-a dev-ns --ignore-not-found
# 아래는 네임스페이스에 속하지 않아 따로 지운다
kubectl delete priorityclass high-priority --ignore-not-found
kubectl delete storageclass local-storage-demo --ignore-not-found
kubectl delete pv manual-pv --ignore-not-found
kubectl get pv   # local-storage-demo로 만들어진 PV가 Released로 남아 있으면 이름으로 지운다
```
