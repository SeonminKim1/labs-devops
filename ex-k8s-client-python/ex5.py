"""ex5: ConfigMap 생성 + Pod 마운트 (env 주입)"""

from kubernetes import client

from config import load_config

NAMESPACE = "default"
CONFIGMAP_NAME = "ex5-demo-config"
POD_NAME = "ex5-demo-pod"


def main():
    load_config()
    v1 = client.CoreV1Api()

    # 1. ConfigMap 생성 - kubectl create configmap <name> --from-literal=GREETING=hello-from-configmap
    config_map = client.V1ConfigMap(
        metadata=client.V1ObjectMeta(name=CONFIGMAP_NAME),
        data={"GREETING": "hello-from-configmap", "APP_MODE": "demo"},
    )
    v1.create_namespaced_config_map(namespace=NAMESPACE, body=config_map)
    print(f"created configmap: {CONFIGMAP_NAME}")

    # 2. Pod 생성 - ConfigMap 전체를 env로 주입 (envFrom)
    pod = client.V1Pod(
        metadata=client.V1ObjectMeta(name=POD_NAME),
        spec=client.V1PodSpec(
            containers=[
                client.V1Container(
                    name="nginx",
                    image="nginx:latest",
                    env_from=[
                        client.V1EnvFromSource(
                            config_map_ref=client.V1ConfigMapEnvSource(name=CONFIGMAP_NAME)
                        )
                    ],
                )
            ]
        ),
    )
    v1.create_namespaced_pod(namespace=NAMESPACE, body=pod)
    print(f"created pod: {POD_NAME}")

    # 정리하고 싶으면 아래 주석을 풀고 실행
    # v1.delete_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
    # v1.delete_namespaced_config_map(name=CONFIGMAP_NAME, namespace=NAMESPACE)


if __name__ == "__main__":
    main()

# 확인:
# kubectl get configmap ex5-demo-config -o yaml
# kubectl exec ex5-demo-pod -- env
# kubectl delete pod ex5-demo-pod configmap ex5-demo-config   # 코드에서 삭제를 실행하지 않았다면 직접 지우기
