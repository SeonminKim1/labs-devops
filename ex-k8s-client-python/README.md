# CLAUDE.md

## Project state

This is a learning/example repository for the official [kubernetes Python client](https://github.com/kubernetes-client/python). It currently consists of flat, standalone example scripts (e.g. `ex1.py`) at the repo root — there is no package structure, build system, test suite, or linter configured yet. There is no `requirements.txt` or `pyproject.toml`; dependencies are installed directly into `.venv`.

## Environment

- Python 3.9.6, virtualenv at `.venv/`.
- Key dependency: `kubernetes==35.0.0` (pulls in `PyYAML`, `urllib3`).
- Run scripts with the venv interpreter directly: `.venv/bin/python ex1.py` (or `source .venv/bin/activate` first).
- Scripts connect to whatever cluster is active in the local kubeconfig (`~/.kube/config` / current `kubectl` context) via `kubernetes.config.load_kube_config()`. Check `kubectl config current-context` before running a script that creates/deletes cluster resources, since examples act on the live cluster — there is no mocking or dry-run layer.

## 예제 개요
1. 클러스터 연결 & 네임스페이스 생성, 목록 조회
2. Pod 목록 조회, 생성/삭제
3. Deployment 생성 조회 및 수  스케일 조정
4. Service 생성 + Deployment 연결
5. ConfigMap 생성 + Pod 마운트
6. Secret 생성 + Pod 마운트
7. YAML 매니페스트 로드해서 적용
8. ServiceAccount 생성 + RBAC(Role/RoleBinding) 부여 
9. PersistentVolumeClaim 생성 + Pod 마운트
10. CRD 다루기
11. Watch API 이벤트 감시 (mini operator/controller 패턴)
