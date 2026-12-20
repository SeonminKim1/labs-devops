# labs-devops

DevOps & Infra 학습 및 실습 코드 모음

## 폴더 구조

### 예제 (`ex-*`)
- `ex-gitaction/` — GitHub Actions를 활용한 CI/CD 실습
- `ex-k8s-client-python/` — 공식 Kubernetes Python client를 이용한 클러스터 제어 실습 (네임스페이스/Pod/Deployment/Service/ConfigMap/Secret/RBAC/PVC/CRD/Watch API 등)
- `ex-kopf/` — kopf(Kubernetes Operator Pythonic Framework)로 operator 기본 동작 실습 (handler 생애주기/finalizer/재시도/하위 리소스/status·Event/timer·daemon reconcile/클러스터 배포·RBAC)
- `ex-kubernetes/` — YAML과 kubectl로 Kubernetes 기본 명령과 리소스 실습 (Pod/스케줄링/볼륨/Deployment/Job/HPA/ConfigMap/RBAC/Service/Ingress/NetworkPolicy/Kustomize/CRD 등)
- `ex-minio/` — On-premise Object Storage인 MinIO의 버킷 생성, 오브젝트 업로드/다운로드 실습

### 미니 프로그램 (`program-*`)
- `program-docker-python-sdk/` — Docker Python SDK를 활용한 AI Serving 컨테이너 상태 관리 POC (Routing Service / Inference Service, Docker in Docker)

### 문서 (`docs/`)
- `docs/` — Kubernetes, ELK Stack, 컨테이너 시스템 및 오케스트레이션 관련 학습 자료 (jupyter notebook, .md, 이미지)
