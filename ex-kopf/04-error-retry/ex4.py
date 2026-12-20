"""ex4: 에러와 재시도 - TemporaryError(잠시 후 재시도), PermanentError(포기), 예상 못한 예외, retries/backoff."""
import kopf


# 1. retries: 최대 시도 횟수(TemporaryError도 포함), backoff: 일반 예외 뒤 재시도 간격(초). 지정 안 하면 무한 재시도 + 60초 간격
@kopf.on.create("memos.labs.example.com", retries=3, backoff=5)
def check(spec, retry, logger, **kwargs):
    # 2. retry: 몇 번째 재시도인지 (첫 실행은 0)
    logger.info(f"try #{retry}")
    count = spec.get("count", 1)

    # 3. PermanentError - 고쳐질 수 없는 오류. 재시도하지 않고 바로 포기
    if count < 0:
        raise kopf.PermanentError(f"count must be >= 0, got {count}")

    # 4. TemporaryError - 지금은 안 되지만 곧 될 오류 (예: 아직 준비 안 된 외부 리소스). delay초 뒤 재시도
    if spec.get("text") == "flaky" and retry < 2:
        raise kopf.TemporaryError("not ready yet", delay=3)

    # 5. 그 밖의 예외(여기선 count=0일 때 ZeroDivisionError)도 backoff초 뒤 재시도
    #    주의: retries를 안 주면 영원히 재시도한다. 버그성 예외가 무한 반복되지 않게 retries를 거는 게 좋다
    logger.info(f"per_item: {100 // count}")
    return {"per_item": 100 // count}

# 6. 주의: 재시도 = handler가 여러 번 실행된다. 외부에 뭔가를 만드는 handler는 두 번 실행돼도 문제없게(멱등) 짠다 (→ ex5)
# 재시도 중에는 진행 상황(retries, message, delayed)이 annotation kopf.zalando.org/<handler 이름>에 남고, 끝나면 지워진다
# 주의: 최종 실패는 operator 로그에만 남는다 (status·Event에 안 남음). 사용자에게 보이게 하려면 ex6의 kopf.warn/patch.status

# 실행: uv run kopf run -n default --standalone 04-error-retry/ex4.py
# 확인 (다른 터미널, 각 명령 후 operator 로그 확인):
# kubectl apply -f 04-error-retry/ex4-flaky.yaml   # 4. try #0, #1 → TemporaryError, try #2 성공
# kubectl get memo ex4-flaky -o jsonpath='{.status}'  # 약 6초 뒤(2번 재시도 후) {"check":{"per_item":100}}, 그 전엔 빈 값
#                                                    # status는 yaml이 아니라 operator가 클러스터의 Memo에 쓴다
# kubectl apply -f 04-error-retry/ex4-bad.yaml     # 3. try #0에서 바로 포기
# kubectl apply -f 04-error-retry/ex4-crash.yaml   # 5. ZeroDivisionError, 5초 간격으로 3번 시도 후 포기
# kubectl get memo ex4-crash -o jsonpath='{.metadata.annotations.kopf\.zalando\.org/check}'  # 재시도 중(15초 안)에만 보임
# 정리: kubectl delete memo ex4-flaky ex4-bad ex4-crash
