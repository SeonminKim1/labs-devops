# YAML 기초

## YAML 문법

```yaml
# 값: 문자열, 숫자, 참/거짓
appName: my-nginx
version: "1.25"    # 따옴표가 없으면 숫자로 읽힌다
port: 80
enabled: true

# 목록: -로 시작
fruits:
  - apple
  - banana

# 객체의 목록 (Kubernetes에서 가장 흔한 형태)
containers:
  - name: nginx
    image: nginx:latest
  - name: redis
    image: redis:alpine

# 중첩
metadata:
  name: my-deployment
  labels:
    app: web
    env: prod
```

들여쓰기에는 탭을 쓸 수 없다. 한 파일에 리소스를 여러 개 적을 때는 `---`로 나눈다.

## command와 args

Docker와 이름이 달라 헷갈리기 쉽다.

| Dockerfile | Kubernetes |
|---|---|
| `ENTRYPOINT` | `command` |
| `CMD` | `args` |

```yaml
# ENTRYPOINT ["python", "app.py"], CMD ["--color", "red"]인 이미지에서 색만 바꾸기
containers:
  - name: simple-webapp
    image: kodekloud/webapp-color
    # [원본] command: ["--color", "green"]   → ENTRYPOINT까지 덮어써 실행되지 않는다
    args: ["--color", "green"]
```
