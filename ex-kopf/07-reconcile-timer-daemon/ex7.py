"""ex7: 계속 맞추기(reconcile) - @kopf.timer로 ConfigMap을 주기적으로 원하는 상태로 되돌리고, @kopf.daemon으로 리소스마다 백그라운드 작업을 돌린다."""
import kopf
from kubernetes import client, config
from kubernetes.client.exceptions import ApiException


def core_v1():
    # 클러스터 안 Pod로 실행되면(ex8) ServiceAccount 토큰으로, 아니면 ~/.kube/config로 접속
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()
    return client.CoreV1Api()


MEMO = "memos.labs.example.com"


# 1. timer - 리소스마다 interval초 간격으로 호출. Memo에 변화가 없어도 계속 돈다
#    create handler 없이 timer 하나가 생성·수정·복구를 다 맡는다
@kopf.timer(MEMO, interval=10)
def reconcile(name, namespace, spec, body, logger, **kwargs):
    api = core_v1()
    want = {"metadata": {"name": f"{name}-cm"}, "data": {"text": spec.get("text", "")}}
    kopf.adopt(want, owner=body)  # ex5

    # 2. 현재 상태를 읽어 원하는 상태와 비교 → 없으면 만들고, 다르면 고치고, 같으면 아무것도 안 한다
    try:
        cm = api.read_namespaced_config_map(want["metadata"]["name"], namespace)
    except ApiException as e:
        if e.status != 404:
            raise
        api.create_namespaced_config_map(namespace, want)
        kopf.info(body, reason="Created", message=f"{name}-cm created")  # ex6
        return
    if cm.data != want["data"]:
        api.patch_namespaced_config_map(want["metadata"]["name"], namespace, want)
        kopf.info(body, reason="Drift", message=f"{name}-cm {cm.data} -> {want['data']}")
    # 주의: 이벤트 handler(ex5)와 달리 최대 interval초 늦게 반응한다. 즉시 반응도 필요하면 on.update 등을 함께 둔다


# 3. daemon - 리소스마다 하나씩, 리소스가 있는 동안 계속 실행되는 작업
#    stopped: 리소스가 삭제되거나 operator가 멈출 때 켜지는 신호
#    주의: daemon은 async def로 쓴다. sync(def)면 스레드에서 돌아, 삭제 때 kopf가 즉시 종료를 확인하지 못하면
#          60초 뒤에 다시 확인한다 → 삭제가 1분 가까이 멈출 수 있다 (ex8 클러스터 안에서 실제로 발생)
@kopf.daemon(MEMO)
async def heartbeat(name, stopped, logger, **kwargs):
    while not stopped:
        logger.info(f"{name} alive")
        # stopped.wait(초): 기다리다가 신호가 오면 즉시 깬다
        # 주의: sync daemon에서 time.sleep으로 기다리면 신호에 안 깬다 (time.sleep(30)이면 삭제가 60초 넘게 대기)
        await stopped.wait(15)
    logger.info(f"{name} daemon stopped")

# 4. daemon이 있으면 kopf가 finalizer를 붙인다 (daemon을 멈춘 뒤에 삭제되도록, ex3)

# 실행: uv run kopf run -n default --standalone 07-reconcile-timer-daemon/ex7.py
# 확인 (다른 터미널):
# kubectl apply -f 07-reconcile-timer-daemon/ex7-memo.yaml
# kubectl get cm ex7-memo-cm -o jsonpath='{.data}'                           # 1. 곧 생성됨 {"text":"hello"}
# kubectl delete cm ex7-memo-cm; sleep 10; kubectl get cm ex7-memo-cm         # 2. 다시 생겨 있음
# kubectl patch cm ex7-memo-cm --type merge -p '{"data":{"text":"hacked"}}'   # 2. 손으로 바꾸면
# sleep 10; kubectl get cm ex7-memo-cm -o jsonpath='{.data}'                  #    다시 {"text":"hello"}
# kubectl describe memo ex7-memo | sed -n '/Events/,$p'                       #    Created, Drift 기록
# kubectl get memo ex7-memo -o jsonpath='{.metadata.finalizers}'              # 4.
# kubectl delete memo ex7-memo                                                # 3. 로그에 daemon stopped
