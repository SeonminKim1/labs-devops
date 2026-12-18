# 07-network

| 종류 | 어디서 접속하나 |
|---|---|
| Service ClusterIP | 클러스터 안 |
| Service NodePort | `<노드 IP>:<30000~32767>` |
| Service LoadBalancer | 클라우드의 로드 밸런서 주소 |
| Ingress | 도메인과 경로 (HTTP) |

## Service

```bash
kubectl -n ex-k8s apply -f 07-network/1-service.yaml
kubectl -n ex-k8s get endpointslice -l kubernetes.io/service-name=hello    # 연결된 Pod IP 2개

# 클러스터 안에서 이름으로 접속. 다른 네임스페이스에서는 hello.ex-k8s (전체 이름: hello.ex-k8s.svc.cluster.local)
kubectl -n ex-k8s run tmp --rm -i --restart=Never --image=busybox:1.36 -- wget -qO- http://hello

# NodePort. k3d의 노드는 컨테이너라 그 안에서 확인 (예: k3d-k8s-lab-server-0)
docker exec <k3d 노드 이름> wget -qO- http://localhost:30080

kubectl -n ex-k8s apply -f 07-network/1-service-fail.yaml
kubectl -n ex-k8s get endpointslice -l kubernetes.io/service-name=hello-fail   # ENDPOINTS가 <unset> → selector부터 확인
```

## Ingress

`localhost:8080`은 k3d 클러스터를 만들 때 `-p "8080:80@loadbalancer"`로 연결한 포트다. 다르면 바꿔서 실행한다.

```bash
kubectl -n ex-k8s apply -f 07-network/2-ingress-a-backend.yaml -f 07-network/2-ingress-b-rule.yaml
curl -H 'Host: example.com' localhost:8080/web     # web-service
curl -H 'Host: example.com' localhost:8080/api     # api-service
curl -H 'Host: example.com' localhost:8080/other   # 404 (규칙 없음)
```

도메인을 실제로 등록하지 않고 `Host` 헤더로 흉내 낸다.

## NetworkPolicy

```bash
kubectl -n ex-k8s apply -f 07-network/3-networkpolicy-a-pods.yaml
kubectl -n ex-k8s exec other -- wget -qO- -T 3 http://internal:8080     # 정책 전: 성공

kubectl -n ex-k8s apply -f 07-network/3-networkpolicy-b-policy.yaml                # 적용까지 몇 초 걸릴 수 있다
kubectl -n ex-k8s exec backend -- wget -qO- -T 3 http://internal:8080   # 성공 (ingress 허용)
kubectl -n ex-k8s exec other -- wget -qO- -T 3 http://internal:8080     # 차단
kubectl -n ex-k8s exec internal -- wget -qO- -T 3 http://payroll:8080   # 성공 (egress 허용)
kubectl -n ex-k8s exec internal -- wget -qO- -T 3 http://other:8080     # 차단
kubectl -n ex-k8s exec other -- wget -qO- -T 3 http://payroll:8080      # 성공 (정책은 internal에만 적용)
```
