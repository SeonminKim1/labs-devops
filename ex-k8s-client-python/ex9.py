"""ex9: PersistentVolumeClaim 생성 + Pod 마운트"""
from kubernetes import client
from config import load_config

NAMESPACE = "default"
PVC_NAME = "ex9-demo-pvc"
POD_NAME = "ex9-demo-pod"
MOUNT_PATH = "/data"

def main():
    load_config()
    v1 = client.CoreV1Api()

    # 1. PVC 생성 - kubectl apply -f pvc.yaml (minikube 기본 StorageClass 사용)
    pvc = client.V1PersistentVolumeClaim(
        metadata=client.V1ObjectMeta(name=PVC_NAME),
        spec=client.V1PersistentVolumeClaimSpec(
            access_modes=["ReadWriteOnce"],
            resources=client.V1VolumeResourceRequirements(requests={"storage": "1Gi"}),
        ),
    )
    v1.create_namespaced_persistent_volume_claim(namespace=NAMESPACE, body=pvc)
    print(f"created pvc: {PVC_NAME}")

    # 2. Pod 생성 - PVC를 volume으로 마운트
    pod = client.V1Pod(
        metadata=client.V1ObjectMeta(name=POD_NAME),
        spec=client.V1PodSpec(
            containers=[
                client.V1Container(
                    name="nginx",
                    image="nginx:latest",
                    volume_mounts=[
                        client.V1VolumeMount(name="data-volume", mount_path=MOUNT_PATH)
                    ],
                )
            ],
            volumes=[
                client.V1Volume(
                    name="data-volume",
                    persistent_volume_claim=client.V1PersistentVolumeClaimVolumeSource(
                        claim_name=PVC_NAME
                    ),
                )
            ],
        ),
    )
    v1.create_namespaced_pod(namespace=NAMESPACE, body=pod)
    print(f"created pod: {POD_NAME} (mounted {PVC_NAME} at {MOUNT_PATH})")

    # 정리하고 싶으면 아래 주석을 풀고 실행
    # v1.delete_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
    # v1.delete_namespaced_persistent_volume_claim(name=PVC_NAME, namespace=NAMESPACE)


if __name__ == "__main__":
    main()

# 확인:
# kubectl get pvc ex9-demo-pvc
# kubectl get pv
# kubectl exec ex9-demo-pod -- df -h /data
# kubectl delete pod ex9-demo-pod pvc ex9-demo-pvc   # 코드에서 삭제를 실행하지 않았다면 직접 지우기
