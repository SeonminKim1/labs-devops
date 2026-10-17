"""ex2: Pod 목록 조회, 생성/삭제"""

from kubernetes import client
from config import load_config

NAMESPACE = "default"
POD_NAME = "nginx"

def main():
    load_config()
    v1 = client.CoreV1Api()

    # 1. kubectl get pods -A
    pods1 = v1.list_pod_for_all_namespaces()
    print(pods1.items[0]) # V1Pod 객체
    print(pods1.items[0].metadata.name) # core-dns
    print(pods1.items[0].kind)
    print(pods1.items[0].spec.node_name) # control-plane
    print(pods1.items[0].status.phase) # Running

    # 2. 조회 - kubectl get pods -n default
    pods2 = v1.list_namespaced_pod(namespace='kube-system')
    print(("NAMESPACE", "NAME", "PHASE"))
    for pod in pods2.items:
        print(f"{pod.metadata.namespace}\t{pod.metadata.name}\t{pod.status.phase}")

    # 3. 생성 - kubectl run <name> --image=nginx
    pod = client.V1Pod(
        metadata=client.V1ObjectMeta(name=POD_NAME),
        spec=client.V1PodSpec(
            containers=[
                client.V1Container(
                    name="nginx",
                    image="nginx:latest",
                    env=[
                        client.V1EnvVar(name="GREETING", value="hello-from-python-client"),
                        client.V1EnvVar(name="POD_NAME", value=POD_NAME),
                    ],
                )
            ]
        ),
    )
    v1.create_namespaced_pod(namespace=NAMESPACE, body=pod)
    print(f"created pod: {POD_NAME}")

    # 4. 삭제 - kubectl delete pod <name>
    v1.delete_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
    print(f"deleted pod: {POD_NAME}")


if __name__ == "__main__":
    main()

# 확인:
# kubectl get pods -n default
# kubectl get pod ex2-demo-pod -o wide
# kubectl run <name> --image=nginx
# kubectl delete pod ex2-demo-pod
