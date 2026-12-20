"""ex6: 결과를 사용자에게 보이기 - patch.status, Event(kopf.info/warn), 필드 단위 handler, labels·when 필터."""
import kopf

MEMO = "memos.labs.example.com"


@kopf.on.create(MEMO)
def create(spec, body, patch, **kwargs):
    # 1. patch.status - status 필드를 직접 적는다 (반환값은 status.<handler 이름> 아래에만 들어감, ex1)
    #    kubectl get memo ex6-memo -o jsonpath='{.status}'
    patch.status["phase"] = "Ready"
    # 2. Event - kubectl describe memo / kubectl get events 에 보인다 (logger와 달리 클러스터에 남음)
    #    주의: 반대로 operator 터미널 로그에는 안 찍힌다
    kopf.info(body, reason="Created", message=f"text={spec.get('text')!r}")
    if not spec.get("text"):
        kopf.warn(body, reason="EmptyText", message="spec.text is empty")  # Events의 Type이 Warning


# 3. field - 지정한 필드가 바뀔 때만 호출. old/new/diff도 그 필드 기준 (spec.count만 바꾸면 안 불림)
@kopf.on.update(MEMO, field="spec.text")
def text_changed(old, new, body, patch, **kwargs):
    patch.status["phase"] = "Changed"
    kopf.info(body, reason="TextChanged", message=f"{old!r} -> {new!r}")


# 4. labels 필터 - 이 label이 붙은 리소스에만 호출
@kopf.on.create(MEMO, labels={"tier": "important"})
def important(name, logger, **kwargs):
    logger.info(f"important memo {name}")


# 5. when 필터 - 함수가 True일 때만 호출 (인자는 handler와 같은 kwargs)
#    주의: field handler라도 when 안의 old/new는 필드 값이 아니라 리소스 전체다 → spec에서 직접 꺼낸다
#    when에서 예외가 나면 handler 재시도가 아니라 그 리소스 처리 전체가 멈췄다 재개되길 반복한다(로그에 Throttling)
@kopf.on.update(MEMO, field="spec.count", when=lambda spec, **_: spec.get("count", 0) > 10)
def too_many(new, body, **kwargs):
    kopf.warn(body, reason="TooMany", message=f"count={new}")

# 실행: uv run kopf run -n default --standalone 06-status-event-filter/ex6.py
# 확인 (다른 터미널):
# kubectl apply -f 06-status-event-filter/ex6-memo.yaml -f 06-status-event-filter/ex6-empty.yaml   # important는 ex6-memo만 (로그)
# kubectl get memo ex6-memo -o jsonpath='{.status}'                     # 1. {"phase":"Ready"} (반환값 없는 handler는 status에 안 남음)
# kubectl describe memo ex6-empty | sed -n '/Events/,$p'                # 2. Normal Created + Warning EmptyText (ex6-memo엔 없음)
# kubectl patch memo ex6-memo --type merge -p '{"spec":{"text":"bye"}}' # 3. phase Changed, Event TextChanged
# kubectl describe memo ex6-memo
# kubectl patch memo ex6-memo --type merge -p '{"spec":{"count":5}}'    # 3·5. 아무 handler도 안 불림 (text 안 바뀜, 10 이하)
# kubectl describe memo ex6-memo
# kubectl patch memo ex6-memo --type merge -p '{"spec":{"count":20}}'   # 5. Warning TooMany
# kubectl describe memo ex6-memo
# kubectl get events --field-selector involvedObject.name=ex6-memo
# 정리: kubectl delete memo ex6-memo ex6-empty
