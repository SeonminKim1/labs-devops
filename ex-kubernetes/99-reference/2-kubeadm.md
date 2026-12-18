# kubeadm으로 클러스터 구축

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
# 다른 이름으로도 API 서버에 접속하려면 --apiserver-cert-extra-sans=<이름> 추가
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
kubectl delete pod <Pod> -n kube-system --force --grace-period=0   # 지워지지 않고 남은 Pod 강제 삭제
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
