"""ex3: finalizer(삭제 전 정리 훅) - delete handler가 삭제를 붙잡는 원리, operator가 꺼져 있으면 삭제가 멈춘다."""
import kopf


# 1. on.delete가 있으면 kopf가 리소스에 finalizer를 붙인다
#    kubectl get memo ex3-memo -o jsonpath='{.metadata.finalizers}'  # ["kopf.zalando.org/KopfFinalizerMarker"]
# 2. kubectl delete → API 서버는 바로 지우지 않고 metadata.deletionTimestamp만 찍는다
#    kopf가 handler를 실행하고 finalizer를 떼면 그제서야 실제로 삭제된다
@kopf.on.delete("memos.labs.example.com")
# @kopf.on.delete("memos.labs.example.com", optional=True)  # 4. 위 줄 대신 이걸 켜고 다시 실행
def cleanup(name, logger, **kwargs):
    logger.info(f"cleanup {name}")

# 3. 주의: operator가 꺼져 있으면 finalizer를 뗄 주체가 없어 삭제가 멈춘다 (kubectl delete가 계속 대기)
#    operator를 다시 켜면 밀린 cleanup이 실행되고 삭제가 마무리된다
#    operator를 영영 안 켤 거라면 finalizer를 직접 떼서 강제 삭제 (cleanup은 실행되지 않음):
#    kubectl patch memo ex3-memo --type merge -p '{"metadata":{"finalizers":null}}'
#
# 4. optional=True - finalizer를 붙이지 않아 삭제가 막히지 않는다
#    주의: 대신 다른 finalizer가 없으면 cleanup이 불리지 않는다 (operator가 켜져 있어도 리소스가 즉시 사라짐)
#    → 정리를 꼭 해야 하면 optional 없이, 실패해도 괜찮은 정리만 optional=True

# 실행: uv run kopf run -n default --standalone 03-finalizer/ex3.py
# 확인 (다른 터미널):
# kubectl apply -f 03-finalizer/ex3-memo.yaml
# kubectl get memo ex3-memo -o jsonpath='{.metadata.finalizers}'          # 1. finalizer 확인
# (operator Ctrl+C) → kubectl delete memo ex3-memo --wait=false            # 3. 삭제 요청만 접수
# kubectl get memo ex3-memo -o jsonpath='{.metadata.deletionTimestamp}'  #    시각이 찍힌 채 남아 있음
# (operator 재시작) → 로그에 cleanup ex3-memo, kubectl get memo ex3-memo → NotFound
