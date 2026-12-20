"""ex1: 첫 operator - Memo가 생기면 handler 호출, handler 인자(kwargs), 반환값은 status에 저장."""
import kopf


# 1. handler 등록 - Memo 리소스(memos.labs.example.com)가 생성될 때 호출
@kopf.on.create("memos.labs.example.com")
def greet(spec, name, namespace, logger, **kwargs):
    # 2. 인자는 이름으로 골라 받는다 - spec(리소스의 spec), name, logger 등
    # 주의: **kwargs를 빼면 kopf가 넘기는 나머지 인자 때문에 TypeError로 실패하고 60초 뒤 재시도한다
    text = spec.get("text", "")
    logger.info(f"{namespace}/{name}: {text!r}")  # operator 터미널 로그에 [default/ex1-hello] prefix로 찍힌다
    # 주의: kopf 1.45 기본값으로는 logger 출력이 Kubernetes Event로 올라가지 않는다. Event는 ex6의 kopf.info 사용
    # 3. 반환값은 status.<handler 이름>에 저장된다 - kubectl get memo ex1-hello -o jsonpath='{.status}'
    return {"length": len(text)}

# 실행: uv run kopf run -n default --standalone 01-first-handler/ex1.py   (CRD는 먼저 kubectl apply -f manifests/crd.yaml)
# 확인 (다른 터미널):
# kubectl apply -f 01-first-handler/ex1-hello.yaml
# kubectl get memo ex1-hello -o jsonpath='{.status}'             # {"greet":{"length":5}}
# kubectl get memo ex1-hello -o jsonpath='{.metadata.annotations}' # kopf가 남긴 마지막 처리 spec (ex2 diff의 기준)
# 정리: kubectl delete memo ex1-hello
