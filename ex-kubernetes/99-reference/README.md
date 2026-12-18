# 99-reference

노트의 코드 중 로컬(k3d)에서 그대로 실행하기 어려운 것을 모은 참고 자료.

## 주의

- **실행해서 검증하지 않았다.** `00`~`08`과 달리 따라 하면 바로 되는 예제가 아니다
- 로컬에서는 실행되지 않을 수 있다. 대부분 kubeadm으로 만든 클러스터나 별도 설치가 필요하다
- `<...>`는 환경에 맞게 채울 값이다
- 폴더째로 `kubectl apply -f 99-reference/` 하지 않는다
- `2-kubeadm.md`의 초기화와 `3-etcd-backup.md`의 복원은 클러스터 데이터를 지우거나 바꾼다

## 목차

| 파일 | 내용 | 필요한 환경 |
|---|---|---|
| [`1-vm-utm.md`](1-vm-utm.md) | Mac에서 Ubuntu VM 네트워크와 SSH 구성 | UTM |
| [`2-kubeadm.md`](2-kubeadm.md) | 클러스터 구축, CNI 설치, 초기화 | Linux 서버나 VM |
| [`3-etcd-backup.md`](3-etcd-backup.md) | etcd 백업과 복원 | kubeadm 클러스터 |
| [`4-control-plane.md`](4-control-plane.md) | 주요 경로, admission plugin, 노드 점검 | kubeadm 클러스터 |
| [`4-kube-apiserver.yaml`](4-kube-apiserver.yaml) | API 서버 옵션별 설명 | 읽기용 |
| [`5-access.md`](5-access.md) | kubeconfig 명령, 인증서 발급(CSR), API 직접 호출 | 일부는 k3d에서도 가능 |
| [`5-kubeconfig.yaml`](5-kubeconfig.yaml) | kubeconfig 파일 구조 | 읽기용 |
| [`6-custom-scheduler.md`](6-custom-scheduler.md) | 스케줄러 추가, 다중 프로필 | 스케줄러 배포와 RBAC |
| [`7-gateway-api.yaml`](7-gateway-api.yaml) | GatewayClass, Gateway, HTTPRoute | Gateway API CRD와 컨트롤러 |
| [`8-helm.md`](8-helm.md) | Helm 명령과 차트 구조 | Helm 설치 |
| [`9-tools.md`](9-tools.md) | 자동완성, kubectx, crictl, calicoctl 설치 | 도구마다 다름 |
