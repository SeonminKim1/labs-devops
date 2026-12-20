"""ex2: 생애주기 - create/update/delete handler, diff·old·new, operator 재시작 시 resume."""
import kopf

MEMO = "memos.labs.example.com"


# 1. 생성 - 리소스당 한 번 (성공하면 다시 안 불림)
@kopf.on.create(MEMO)
def created(name, logger, **kwargs):
    logger.info(f"create {name}")


# 2. 수정 - diff: (op, 경로, 이전값, 새값) 튜플들, old/new: 수정 전후 리소스 전체
#    spec 변경 → [('change', ('spec', 'text'), 'a', 'b'), ...]
#    label 변경도 호출된다 → [('add', ('metadata',), None, {'labels': {...}})]
#    status 변경은 호출되지 않는다 (kopf는 spec·labels·annotations만 비교)
@kopf.on.update(MEMO)
def updated(name, diff, old, new, logger, **kwargs):
    logger.info(f"update {name}: diff={list(diff)}")
    logger.info(f"  old.spec={old.get('spec')} new.spec={new.get('spec')}")


# 3. 재개 - operator가 (재)시작할 때 이미 있던 리소스마다 호출
#    operator가 꺼져 있던 동안의 변화는 재시작 후 따라잡는다:
#    - 꺼진 사이 수정된 리소스 → update(diff는 마지막 처리 시점 기준) + resume
#    - 꺼진 사이 생성된 리소스 → create만 (resume은 안 불림)
@kopf.on.resume(MEMO)
def resumed(name, logger, **kwargs):
    logger.info(f"resume {name}")


# 4. 삭제 - 리소스가 지워지기 직전에 호출
#    on.delete가 있으면 kopf가 생성 시점에 finalizer를 붙여 삭제를 붙잡아 둔다 (→ ex3)
@kopf.on.delete(MEMO)
def deleted(name, logger, **kwargs):
    logger.info(f"delete {name}")

# 실행: uv run kopf run -n default --standalone 02-lifecycle/ex2.py
# 확인 (다른 터미널, 각 명령 후 operator 로그 확인):
# kubectl apply -f 02-lifecycle/ex2-memo.yaml
# kubectl patch memo ex2-memo --type merge -p '{"spec":{"text":"b","count":2}}'   # update
# kubectl label memo ex2-memo color=red                                           # update (metadata)
# kubectl patch memo ex2-memo --type merge -p '{"status":{"x":1}}'                # 반응 없음
# (operator Ctrl+C) → kubectl patch memo ex2-memo --type merge -p '{"spec":{"text":"c"}}' → operator 재시작
#                                                                                 # update(b→c) + resume
# kubectl delete memo ex2-memo                                                    # delete
