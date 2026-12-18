# 도구 설치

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
