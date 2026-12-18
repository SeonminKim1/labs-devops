# Helm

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
