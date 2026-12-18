# 컨트롤 플레인과 노드 관리

## 주요 경로

| 경로 | 내용 |
|---|---|
| `/etc/kubernetes/manifests/` | static pod 정의. 파일을 고치면 kubelet이 자동으로 재시작 |
| `/etc/kubernetes/pki/` | 클러스터 인증서. etcd용은 `pki/etcd/`에 따로 있다 |
| `/etc/kubernetes/*.conf` | admin, kubelet, scheduler 등의 kubeconfig |
| `/var/lib/kubelet/config.yaml` | kubelet 설정 (`staticPodPath`, `clusterDNS`, `cgroupDriver`) |
| `~/.kube/config` | kubectl 접속 정보 |

API 서버가 etcd 인증 오류로 안 뜨면 `kube-apiserver.yaml`의 CA 경로를 확인한다.

```yaml
# [원본] - --etcd-cafile=/etc/kubernetes/pki/ca.crt   → etcd는 CA가 따로 있다
- --etcd-cafile=/etc/kubernetes/pki/etcd/ca.crt
- --etcd-certfile=/etc/kubernetes/pki/apiserver-etcd-client.crt
- --etcd-keyfile=/etc/kubernetes/pki/apiserver-etcd-client.key
```

## Admission

```bash
# kube-apiserver.yaml의 옵션. 기존 플러그인은 유지하고 추가한다
#   - --enable-admission-plugins=NodeRestriction,NamespaceLifecycle,AlwaysPullImages
#   - --disable-admission-plugins=DefaultStorageClass
ps -ef | grep kube-apiserver | grep enable-admission-plugins

kubectl get mutatingwebhookconfigurations      # 요청을 바꾸는 webhook
kubectl get validatingwebhookconfigurations    # 요청을 검사해 거부하는 webhook
kubectl get validatingwebhookconfigurations <이름> -o yaml    # 어떤 요청을 검사하는지
kubectl delete validatingwebhookconfiguration <이름>
```

## 노드 점검

```bash
kubectl drain <노드> --ignore-daemonsets   # [원본] --ignore-daemonset. Pod를 다른 노드로 옮기고 배치 중지
# 점검 후
kubectl uncordon <노드>
```

`cordon`은 기존 Pod는 두고 새 배치만 막는다. `drain`은 `cordon`을 포함한다.

API 서버 옵션별 설명은 [`4-kube-apiserver.yaml`](4-kube-apiserver.yaml)에 있다.
