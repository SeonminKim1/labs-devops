# 99-reference

노트의 코드 중 k3d에서 그대로 실행하기 어려운 것을 모은 참고 자료. **실행해서 검증하지 않았다.**
`<...>`는 환경에 맞게 채울 값이다. 노트에 있던 토큰, IP, 계정명은 뺐다.

- [클러스터 구축 (kubeadm)](#클러스터-구축-kubeadm) · [CNI](#cni) · [클러스터 초기화](#클러스터-초기화)
- [etcd 백업과 복원](#etcd-백업과-복원) · [주요 경로](#주요-경로) · [노드 점검](#노드-점검)
- [kubeconfig](#kubeconfig) · [인증서 발급 (CSR)](#인증서-발급-csr) · [Admission](#admission)
- [추가 스케줄러](#추가-스케줄러) · [Gateway API](#gateway-api) · [Helm](#helm) · [command와 args](#command와-args)
- [VM 준비 (UTM)](#vm-준비-utm) · [도구 설치](#도구-설치) · [API 직접 호출](#api-직접-호출) · [YAML 문법](#yaml-문법)
- [`kube-apiserver.yaml`](kube-apiserver.yaml): API 서버 옵션별 설명 (읽기용)

## 클러스터 구축 (kubeadm)

```bash
##### 모든 노드
cat <<EOF | sudo tee /etc/sysctl.d/k8s.conf
net.ipv4.ip_forward = 1
EOF
sudo sysctl --system

sudo apt-get update && sudo apt-get install -y apt-transport-https ca-certificates curl gpg
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.35/deb/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.35/deb/ /' | sudo tee /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
sudo apt-get install -y kubelet=1.35.0-1.1 kubeadm=1.35.0-1.1 kubectl=1.35.0-1.1
# 버전을 잘못 설치했을 때: 위 명령에 --allow-downgrades --allow-change-held-packages 추가

##### 마스터 노드
# [원본] --service-cidrs   → 올바른 이름은 --service-cidr
sudo kubeadm init \
  --apiserver-advertise-address=<마스터 IP> \
  --pod-network-cidr=10.244.0.0/16 \
  --service-cidr=172.20.0.0/16

mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config

##### 워커 노드
sudo kubeadm join <마스터 IP>:6443 --token <토큰> --discovery-token-ca-cert-hash sha256:<해시>
# 토큰이 만료됐으면 마스터에서 새 join 명령 출력: kubeadm token create --print-join-command
```

## CNI

Pod 간 통신을 담당하는 플러그인. 하나만 설치한다. `Network` 대역은 `--pod-network-cidr`와 같아야 한다.

```bash
# Flannel: 받아서 대역과 인터페이스를 확인한 뒤 적용
wget https://github.com/flannel-io/flannel/releases/latest/download/kube-flannel.yml
#   net-conf.json의 "Network": "10.244.0.0/16"
#   args에 추가: - --iface=<노드 간 통신용 인터페이스>
kubectl apply -f kube-flannel.yml

# Calico
curl -O https://raw.githubusercontent.com/projectcalico/calico/v3.32.1/manifests/calico.yaml
kubectl apply -f calico.yaml
```

Calico가 다른 네트워크 카드를 고르면 `calico.yaml`에서 지정한다.

```yaml
- name: IP
  value: "autodetect"
- name: IP_AUTODETECTION_METHOD
  value: "interface=<인터페이스>"
```

```bash
kubectl calico node status                # 노드 간 연결 상태 (calicoctl을 kubectl 플러그인으로 설치한 경우)
kubectl calico ipam show --show-blocks    # 노드별 IP 사용량
```

## 클러스터 초기화

주의: 클러스터의 모든 데이터가 지워진다.

```bash
kubectl delete -f calico.yaml
kubectl delete node <워커 노드>
sudo kubeadm reset -f                      # 모든 노드에서
rm -rf $HOME/.kube                         # 마스터에서. 다른 클러스터 접속 정보도 함께 지워진다
sudo ip link delete cali0; sudo ip link delete tunl0   # 남은 Calico 인터페이스
```

노드에 IP가 여러 개일 때:

```bash
# /etc/default/kubelet
KUBELET_EXTRA_ARGS="--node-ip=<노드 IP>"
sudo systemctl daemon-reload && sudo systemctl restart kubelet

ip route show                              # 어느 인터페이스가 우선인지
# /etc/netplan/50-cloud-init.yaml: 숫자가 낮을수록 우선
#   dhcp4-overrides:
#     route-metric: 50
sudo netplan apply
```

## etcd 백업과 복원

```bash
# 백업. [원본]은 \ 뒤에 주석이 있어 명령이 끊긴다 → 주석을 위로 옮김
# --cacert: etcd CA 인증서, --cert: 클라이언트 인증서, --key: 개인키
etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /opt/snapshot-pre-boot.db

# 1. API 서버 중지: 복원 중 데이터가 들어오지 않게 static pod 파일을 치운다
mv /etc/kubernetes/manifests/kube-apiserver.yaml /tmp/
# 2. 새 디렉터리에 복원
etcdutl snapshot restore /opt/snapshot-pre-boot.db --data-dir /var/lib/etcd-from-backup
# 3. etcd가 새 디렉터리를 보게 수정: volumes의 hostPath /var/lib/etcd → /var/lib/etcd-from-backup
vi /etc/kubernetes/manifests/etcd.yaml
# 4. API 서버 재시작
mv /tmp/kube-apiserver.yaml /etc/kubernetes/manifests/
# 5. controller-manager, scheduler 파일도 /tmp로 뺐다가 되돌려 재시작한 뒤
systemctl restart kubelet
# 6. 확인
watch crictl ps
kubectl get nodes; kubectl get pods -A
```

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

## 노드 점검

```bash
kubectl drain <노드> --ignore-daemonsets   # [원본] --ignore-daemonset. Pod를 다른 노드로 옮기고 배치 중지
# 점검 후
kubectl uncordon <노드>
```

`cordon`은 기존 Pod는 두고 새 배치만 막는다. `drain`은 `cordon`을 포함한다.

## kubeconfig

```yaml
apiVersion: v1
kind: Config
clusters:  # 어디에
  - name: production-cluster
    cluster:
      server: https://<API 서버>:6443
      certificate-authority-data: <CA 인증서 base64>
users:  # 누구로
  - name: dev-admin
    user:
      client-certificate-data: <인증서 base64>
      client-key-data: <개인키 base64>
contexts:  # 어떤 조합으로
  - name: prod-dev-context
    context:
      cluster: production-cluster
      user: dev-admin
      namespace: default
current-context: prod-dev-context
```

```bash
kubectl config view
kubectl config get-contexts
kubectl config use-context <이름>
kubectl config --kubeconfig=<파일> get-contexts    # 다른 파일 사용
```

`kubectx`, `kubens`를 설치하면 클러스터와 네임스페이스를 더 짧게 바꿀 수 있다.

## 인증서 발급 (CSR)

```bash
cat <이름>.csr | base64 -w 0              # CSR 오브젝트의 spec.request에 넣을 값 (Mac은 base64만)
kubectl get csr                           # Pending
kubectl certificate approve <CSR 이름>    # 거절은 deny
kubectl get csr <CSR 이름> -o jsonpath='{.status.certificate}' | base64 -d
```

서명은 controller-manager가 `--cluster-signing-cert-file`, `--cluster-signing-key-file`의 CA로 한다.

## Admission

```bash
# kube-apiserver.yaml의 옵션. 기존 플러그인은 유지하고 추가한다
#   - --enable-admission-plugins=NodeRestriction,NamespaceLifecycle,AlwaysPullImages
#   - --disable-admission-plugins=DefaultStorageClass
ps -ef | grep kube-apiserver | grep enable-admission-plugins

kubectl get mutatingwebhookconfigurations      # 요청을 바꾸는 webhook
kubectl get validatingwebhookconfigurations    # 요청을 검사해 거부하는 webhook
```

## 추가 스케줄러

```yaml
# Pod에서 사용할 스케줄러 지정
spec:
  schedulerName: my-custom-scheduler
---
# 방법 1: 스케줄러를 Deployment로 하나 더 띄운다 (RBAC 권한이 있는 ServiceAccount 필요)
spec:
  serviceAccountName: my-scheduler-sa
  containers:
    - name: scheduler
      image: registry.k8s.io/kube-scheduler:<클러스터와 같은 버전>
      command:
        - kube-scheduler
        - --config=/etc/kubernetes/scheduler/scheduler-config.yaml
        - --secure-port=10260  # 기본 스케줄러(10259)와 겹치지 않게
---
# 방법 2: 스케줄러 하나에 프로필을 여러 개 둔다 (위 --config 파일)
apiVersion: kubescheduler.config.k8s.io/v1
kind: KubeSchedulerConfiguration
leaderElection:
  leaderElect: true
  resourceName: my-custom-scheduler
profiles:
  - schedulerName: fast-scheduler
    plugins:
      score:
        disabled:
          - name: NodeResourcesBalancedAllocation
  - schedulerName: my-custom-scheduler
```

## Gateway API

Ingress의 후속. 역할별로 리소스가 나뉜다. CRD와 이를 지원하는 컨트롤러가 필요하다.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: GatewayClass  # 인프라 제공자: 어떤 컨트롤러를 쓸지
metadata:
  name: eg-gatewayclass
spec:
  controllerName: example.com/gateway-controller
---
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway  # 클러스터 관리자: 어떤 포트를 열지
metadata:
  name: prod-gateway
  namespace: prod  # [추가] 아래 parentRefs와 일치해야 한다
spec:
  gatewayClassName: eg-gatewayclass
  listeners:
    - name: http
      protocol: HTTP
      port: 80
      allowedRoutes:
        namespaces:
          from: All
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute  # 개발자: 어떤 요청을 어디로 보낼지
metadata:
  name: web-app-route
  namespace: default
spec:
  parentRefs:
    - name: prod-gateway
      namespace: prod
      sectionName: http
  hostnames: ["example.com"]
  rules:
    - matches:
        - path: {type: PathPrefix, value: /pay}
      backendRefs:  # 80:20으로 나눠 보낸다
        - {name: pay-service-v1, port: 8080, weight: 80}
        - {name: pay-service-v2, port: 8080, weight: 20}
    - matches:
        - path: {type: PathPrefix, value: /api}
      backendRefs:
        - {name: api-service, port: 80}
```

## Helm

YAML 묶음을 변수가 있는 템플릿(chart)으로 관리한다. 설치된 것을 release라고 한다.

```
mychart/
├── Chart.yaml
├── values.yaml      변수에 들어갈 값
└── templates/       변수가 들어 있는 YAML
```

```bash
# 저장소
helm repo add <이름> <url> && helm repo update
helm search repo <검색어>                      # 추가한 저장소에서. 공개 저장소 전체는 helm search hub

# 설치와 운영
helm install my-release bitnami/nginx --namespace web --create-namespace --set replicaCount=3
helm upgrade my-release bitnami/nginx --namespace web --set replicaCount=5
helm list -A
helm history my-release -n web
helm rollback my-release <revision> -n web
helm uninstall my-release -n web

# 차트 만들기
helm create <차트 이름>
helm lint <폴더>
helm template <이름> <차트>                    # 설치하지 않고 YAML만 출력
helm package <폴더>
```

## command와 args

Docker와 이름이 달라 헷갈리기 쉽다.

| Dockerfile | Kubernetes |
|---|---|
| `ENTRYPOINT` | `command` |
| `CMD` | `args` |

```yaml
# ENTRYPOINT ["python", "app.py"], CMD ["--color", "red"]인 이미지에서 색만 바꾸기
containers:
  - name: simple-webapp
    image: kodekloud/webapp-color
    # [원본] command: ["--color", "green"]   → ENTRYPOINT까지 덮어써 실행되지 않는다
    args: ["--color", "green"]
```

## VM 준비 (UTM)

Mac에서 Ubuntu VM 3대(마스터 1, 워커 2)로 클러스터를 만들 때의 네트워크 구성.

- 공유 네트워크(NAT): VM끼리, 그리고 VM에서 인터넷으로 통신. Wi-Fi가 바뀌어도 VM의 IP가 유지된다
- 에뮬레이트 VLAN: Mac에서 SSH로 접속. VM마다 포트포워딩 설정 (22 → 2220, 2221, 2222)

```bash
# VM 안에서: SSH 서버 설치
sudo apt update && sudo apt install -y openssh-server
sudo systemctl enable --now ssh
sudo systemctl status ssh

sudo nano /etc/netplan/50-cloud-init.yaml    # SSH용 인터페이스에 dhcp4: true
sudo netplan apply

# Mac에서: 포트로 VM을 구분해 접속
ssh -p 2220 <계정>@127.0.0.1                  # 마스터
ssh -p 2221 <계정>@127.0.0.1                  # 워커 1
```

## 도구 설치

```bash
# kubectl 자동완성 (zsh)
echo "source <(kubectl completion zsh)" >> ~/.zshrc && source ~/.zshrc

# kubectx(클러스터 전환), kubens(네임스페이스 전환)
# [원본] git clonehttps://...   → 띄어쓰기 누락
sudo git clone https://github.com/ahmetb/kubectx /opt/kubectx
sudo ln -s /opt/kubectx/kubectx /usr/local/bin/kubectx
sudo ln -s /opt/kubectx/kubens /usr/local/bin/kubens
kubectx <클러스터>; kubens <네임스페이스>       # -를 넣으면 직전 값으로

# crictl: 노드에서 컨테이너를 직접 확인 (containerd에는 docker 명령이 없다)
VERSION=v1.36.0
wget https://github.com/kubernetes-sigs/cri-tools/releases/download/$VERSION/crictl-$VERSION-linux-arm64.tar.gz
sudo tar zxvf crictl-$VERSION-linux-arm64.tar.gz -C /usr/local/bin && rm -f crictl-$VERSION-linux-arm64.tar.gz
sudo crictl ps
sudo crictl images
sudo crictl rmi <이미지>

# calicoctl을 kubectl 플러그인으로 설치
# [원본] curl -L https://github.com -o kubectl-calico   → 주소가 잘려 있어 릴리스 주소 형식으로 채움
curl -L https://github.com/projectcalico/calico/releases/download/<버전>/calicoctl-linux-arm64 -o kubectl-calico
chmod +x kubectl-calico && sudo mv kubectl-calico /usr/local/bin/
```

## API 직접 호출

`kubectl` 없이 API 서버를 호출하는 방법.

```bash
# [원본] 줄 끝에 \가 빠져 있고, -k는 서버 인증서 검증을 끄므로 --cacert와 함께 쓸 필요가 없다
curl https://<API 서버>:6443 --key admin.key --cert admin.crt --cacert ca.crt

kubectl proxy                                # 인증을 대신 처리해 준다
curl localhost:8001/api/v1/namespaces        # 다른 터미널에서
```

## YAML 문법

```yaml
# 값: 문자열, 숫자, 참/거짓
appName: my-nginx
version: "1.25"    # 따옴표가 없으면 숫자로 읽힌다
port: 80
enabled: true

# 목록: -로 시작
fruits:
  - apple
  - banana

# 객체의 목록 (Kubernetes에서 가장 흔한 형태)
containers:
  - name: nginx
    image: nginx:latest
  - name: redis
    image: redis:alpine

# 중첩
metadata:
  name: my-deployment
  labels:
    app: web
    env: prod
```

들여쓰기에는 탭을 쓸 수 없다. 한 파일에 리소스를 여러 개 적을 때는 `---`로 나눈다.
