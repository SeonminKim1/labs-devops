# etcd 백업과 복원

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
