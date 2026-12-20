# ex8: ex7 operator를 이미지로 만든다. 빌드 context는 ex-kopf/ (07의 ex7.py와 uv.lock을 쓰기 위해)
# 빌드: docker build -f 08-deploy/Dockerfile -t ex8-operator:0.1 .
FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim
WORKDIR /app

# 1. 의존성 먼저 설치 - 코드만 바뀌면 이 layer는 캐시를 재사용한다
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project
ENV PATH="/app/.venv/bin:$PATH"

# 2. operator 코드
COPY 07-reconcile-timer-daemon/ex7.py ./

# 3. 실행 옵션(--standalone, -n 등)은 deployment.yaml의 args에서 넘긴다
ENTRYPOINT ["kopf", "run", "ex7.py"]
