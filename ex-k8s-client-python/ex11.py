"""ex11: Watch API 이벤트 감시 (mini operator/controller 패턴)

Controller: 패턴/메커니즘 이름 (watch + reconcile 루프).
Deployment/ReplicaSet 같은 표준 리소스는 이미 내장 컨트롤러가 이 방식으로 관리해준다.

Operator: 사용자가 직접 만들어서 클러스터에 추가로 배포하는 "커스텀 컨트롤러".
아래와 같은 경우에 직접 watch+reconcile을 즉 새로운 controller를 직접 작성해야 한다:
  - CRD(커스텀 리소스) - 내장 컨트롤러가 없는 대상이라 직접 관리해야 함
  - 외부 시스템과의 연동 - DB 레코드 생성/삭제, 외부 API 호출, 클라우드 리소스
    프로비저닝 등 클러스터 "밖"에서 해야 하는 조치
  - 여러 표준 리소스를 가로질러 반응해야 하는 커스텀 자동화(알림, 챗옵스, 자체 오토스케일링 등)

이 예제는 이해를 돕기 위해 가장 단순한 대상(Pod)으로 watch+reconcile의 형태만 보여준다.
"""

from kubernetes import client, watch
from config import load_config

NAMESPACE = "default"
POD_NAME = "ex11-demo-pod"
LABEL_SELECTOR = "app=ex11-demo"

def desired_pod():
    """오퍼레이터가 유지하려는 '원하는 상태(desired state)'"""
    return client.V1Pod(
        metadata=client.V1ObjectMeta(name=POD_NAME, labels={"app": "ex11-demo"}),
        spec=client.V1PodSpec(
            containers=[
                client.V1Container(
                    name="busybox",
                    image="busybox:latest",
                    command=[
                        "sh", "-c",
                        'i=0; while true; do echo "tick $i"; i=$((i+1)); sleep 1; done',
                    ],
                )
            ]
        ),
    )


def reconcile(v1, pod, seen_running):
    """관찰된(observed) 상태와 원하는(desired) 상태의 차이를 보고 조치한다 - 컨트롤러의 핵심 루프"""
    name = pod.metadata.name
    phase = pod.status.phase

    # 잘 진행중
    if phase == "Running" and name not in seen_running:
        seen_running.add(name)

    # 실패나, 안 떳을 경우 -> 재실행
    elif phase in ("Failed", "Unknown"):
        # 원하는 상태(Running)가 깨졌으면 재생성 - 실제 컨트롤러가 하는 복구 동작
        print(f"[reconcile] {name} is {phase} -> recreating")
        v1.delete_namespaced_pod(name=name, namespace=NAMESPACE)
        v1.create_namespaced_pod(namespace=NAMESPACE, body=desired_pod())


def main():
    load_config()
    v1 = client.CoreV1Api()

    # 1. 원하는 상태 생성 - kubectl run <name> --image=busybox -- sh -c "..."
    v1.create_namespaced_pod(namespace=NAMESPACE, body=desired_pod())
    print(f"created pod: {POD_NAME}")

    # 2. watch 루프 - 상태 변화가 생길 때마다 reconcile 호출 (아래 예제는 30초 후 종료됨)
    # 실제에서는 Deployment로 계속 떠있으면서 연결이 끊기면(그때마다) 재연결하고 조치하게됨.
    seen_running = set()
    w = watch.Watch()
    for event in w.stream(
        v1.list_namespaced_pod,
        namespace=NAMESPACE,
        label_selector=LABEL_SELECTOR,
        timeout_seconds=30, # 이번 예제에서만 쓰는 옵션
    ):
        pod = event["object"]
        print(f"[watch] {event['type']} {pod.metadata.name} phase={pod.status.phase}")
        # 복구 조치
        reconcile(v1, pod, seen_running)
        if pod.metadata.name in seen_running:
            w.stop()

if __name__ == "__main__":
    main()
