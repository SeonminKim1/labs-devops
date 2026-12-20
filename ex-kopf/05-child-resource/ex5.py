"""ex5: 하위 리소스 - Memo가 생기면 ConfigMap을 만들고 kopf.adopt로 소유 관계를 맺어, Memo를 지우면 함께 지워지게 한다."""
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


def configmap(name, spec):
    # Memo의 spec을 그대로 옮긴 ConfigMap 선언 (namespace는 2에서 adopt가 채운다)
    return {"metadata": {"name": f"{name}-cm"}, "data": {"text": spec.get("text", "")}}


@kopf.on.create(MEMO)
def create_cm(name, namespace, spec, body, logger, **kwargs):
    # 1. 만들 리소스를 dict로 선언
    cm = configmap(name, spec)
    # 2. adopt - ownerReferences(소유자 정보)에 이 Memo를 넣고, namespace를 Memo와 같게 맞춘다
    #    kubectl get cm ex5-memo-cm -o jsonpath='{.metadata.ownerReferences}'
    kopf.adopt(cm, owner=body)
    try:
        core_v1().create_namespaced_config_map(namespace, cm)
    except ApiException as e:
        # 3. 주의: handler가 재시도되면(ex4) 이미 만들어진 ConfigMap 때문에 409 Conflict가 난다 → 있으면 덮어쓰기(멱등)
        if e.status != 409:
            raise
        core_v1().replace_namespaced_config_map(cm["metadata"]["name"], namespace, cm)
    logger.info(f"configmap {cm['metadata']['name']} ready")
    return {"configmap": cm["metadata"]["name"]}


# 4. spec이 바뀌면 ConfigMap도 맞춰 바꾼다
@kopf.on.update(MEMO)
def update_cm(name, namespace, spec, logger, **kwargs):
    cm = configmap(name, spec)
    core_v1().patch_namespaced_config_map(cm["metadata"]["name"], namespace, cm)
    logger.info(f"configmap {cm['metadata']['name']} updated")

# 5. 삭제 handler는 없다 - Memo가 지워지면 Kubernetes GC가 ownerReferences를 보고 ConfigMap도 지운다
#    → on.delete가 없으니 finalizer도 안 붙고(ex3), operator가 꺼져 있어도 삭제가 멈추지 않는다
# 주의: 하위 리소스를 손으로 지우거나 고쳐도 이 operator는 모른다 (이벤트는 Memo에만 반응) → ex7에서 해결

# 실행: uv run kopf run -n default --standalone 05-child-resource/ex5.py
# 확인 (다른 터미널):
# kubectl apply -f 05-child-resource/ex5-memo.yaml
# kubectl get cm ex5-memo-cm -o jsonpath='{.data}'                          # 1. {"text":"hello"}
# kubectl get cm ex5-memo-cm -o jsonpath='{.metadata.ownerReferences}'      # 2. kind Memo, name ex5-memo
# kubectl patch memo ex5-memo --type merge -p '{"spec":{"text":"bye"}}'
# kubectl get cm ex5-memo-cm -o jsonpath='{.data}'                          # 4. {"text":"bye"}
# kubectl delete memo ex5-memo && kubectl get cm ex5-memo-cm               # 5. 잠시 뒤 NotFound
