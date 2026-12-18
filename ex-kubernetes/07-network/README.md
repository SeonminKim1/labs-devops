# 07-network: 접속과 방화벽

| 종류 | 어디서 접속하나 |
|---|---|
| Service ClusterIP | 클러스터 안 |
| Service NodePort | `<노드 IP>:<30000~32767>` |
| Service LoadBalancer | 클라우드의 로드 밸런서 주소 |
| Ingress | 도메인과 경로 (HTTP) |

## Service

파일: [`1-service.yaml`](1-service.yaml), [`1-service-fail.yaml`](1-service-fail.yaml)

```bash
kubectl apply -f 07-network/1-service.yaml
kubectl get endpointslice -l kubernetes.io/service-name=hello   # 연결된 Pod IP 2개

# 클러스터 안에서 이름으로 접속
# 다른 네임스페이스에서는 hello.ex-k8s (전체 이름: hello.ex-k8s.svc.cluster.local)
kubectl run tmp --rm -i --restart=Never --image=busybox:1.36 -- wget -qO- http://hello

# NodePort. k3d의 노드는 컨테이너라 그 안에서 확인 (예: k3d-k8s-lab-server-0)
docker exec <k3d 노드 이름> wget -qO- http://localhost:30080

kubectl apply -f 07-network/1-service-fail.yaml
# ENDPOINTS가 <unset> → selector가 맞는지부터 확인
kubectl get endpointslice -l kubernetes.io/service-name=hello-fail
```

## Ingress

파일: [`2-ingress-a-backend.yaml`](2-ingress-a-backend.yaml), [`2-ingress-b-rule.yaml`](2-ingress-b-rule.yaml)

`localhost:8080`은 k3d 클러스터를 만들 때 `-p "8080:80@loadbalancer"`로 연결한 포트다. 다르면 바꿔서 실행한다.

```bash
kubectl apply -f 07-network/2-ingress-a-backend.yaml -f 07-network/2-ingress-b-rule.yaml
curl -H 'Host: example.com' localhost:8080/web     # web-service
curl -H 'Host: example.com' localhost:8080/api     # api-service
curl -H 'Host: example.com' localhost:8080/other   # 404 (규칙 없음)
```

도메인을 실제로 등록하지 않고 `Host` 헤더로 흉내 낸다.

## NetworkPolicy

파일: [`3-networkpolicy-a-pods.yaml`](3-networkpolicy-a-pods.yaml), [`3-networkpolicy-b-policy.yaml`](3-networkpolicy-b-policy.yaml)

```bash
kubectl apply -f 07-network/3-networkpolicy-a-pods.yaml
kubectl exec other -- wget -qO- -T 3 http://internal:8080   # 정책 전: 성공

kubectl apply -f 07-network/3-networkpolicy-b-policy.yaml     # 적용까지 몇 초 걸릴 수 있다
kubectl exec backend -- wget -qO- -T 3 http://internal:8080   # 성공 (ingress 허용)
kubectl exec other -- wget -qO- -T 3 http://internal:8080     # 차단
kubectl exec internal -- wget -qO- -T 3 http://payroll:8080   # 성공 (egress 허용)
kubectl exec internal -- wget -qO- -T 3 http://other:8080     # 차단
kubectl exec other -- wget -qO- -T 3 http://payroll:8080      # 성공 (정책은 internal에만 적용)
```
