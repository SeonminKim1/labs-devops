"""ex6: Secret 생성 + Pod 마운트 (volume)"""

from kubernetes import client

from config import load_config

NAMESPACE = "default"
SECRET_NAME = "ex6-demo-secret"
POD_NAME = "ex6-demo-pod"
MOUNT_PATH = "/etc/secret"


def main():
    load_config()
    v1 = client.CoreV1Api()

    # 1. Secret 생성 - kubectl create secret generic <name> --from-literal=password=hunter2
    secret = client.V1Secret(
        metadata=client.V1ObjectMeta(name=SECRET_NAME),
        string_data={"password": "hunter2"},
    )
    v1.create_namespaced_secret(namespace=NAMESPACE, body=secret)
    print(f"created secret: {SECRET_NAME}")

    # 2. Pod 생성 - Secret을 volume으로 마운트
    pod = client.V1Pod(
        metadata=client.V1ObjectMeta(name=POD_NAME),
        spec=client.V1PodSpec(
            containers=[
                client.V1Container(
                    name="nginx",
                    image="nginx:latest",
                    volume_mounts=[
                        client.V1VolumeMount(name="secret-volume", mount_path=MOUNT_PATH)
                    ],
                )
            ],
            volumes=[
                client.V1Volume(
                    name="secret-volume",
                    secret=client.V1SecretVolumeSource(secret_name=SECRET_NAME),
                )
            ],
        ),
    )
    v1.create_namespaced_pod(namespace=NAMESPACE, body=pod)
    print(f"created pod: {POD_NAME}")

    # 정리하고 싶으면 아래 주석을 풀고 실행
    # v1.delete_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
    # v1.delete_namespaced_secret(name=SECRET_NAME, namespace=NAMESPACE)


if __name__ == "__main__":
    main()

# 확인:
# kubectl get secret ex6-demo-secret -o yaml
# kubectl exec ex6-demo-pod -- ls /etc/secret
# kubectl exec ex6-demo-pod -- cat /etc/secret/password
# kubectl delete pod ex6-demo-pod secret ex6-demo-secret   # 코드에서 삭제를 실행하지 않았다면 직접 지우기
