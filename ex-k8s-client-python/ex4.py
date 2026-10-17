"""ex4: Service 생성 + Deployment 연결"""

from kubernetes import client

from config import load_config

NAMESPACE = "default"
APP_LABEL = "ex4-demo"
DEPLOYMENT_NAME = "ex4-demo-deployment"
SERVICE_NAME = "ex4-demo-service"


def main():
    load_config()
    core_v1 = client.CoreV1Api()
    apps_v1 = client.AppsV1Api()

    # 1. Deployment 생성 - kubectl create deployment <name> --image=nginx --replicas=2
    deployment = client.V1Deployment(
        metadata=client.V1ObjectMeta(name=DEPLOYMENT_NAME),
        spec=client.V1DeploymentSpec(
            replicas=2,
            selector=client.V1LabelSelector(match_labels={"app": APP_LABEL}),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(labels={"app": APP_LABEL}),
                spec=client.V1PodSpec(
                    containers=[
                        client.V1Container(
                            name="nginx",
                            image="nginx:latest",
                            ports=[client.V1ContainerPort(container_port=80)],
                        )
                    ]
                ),
            ),
        ),
    )
    apps_v1.create_namespaced_deployment(namespace=NAMESPACE, body=deployment)
    print(f"created deployment: {DEPLOYMENT_NAME}")

    # 2. Service 생성 - 같은 label 셀렉터(app=ex4-demo)로 위 Deployment의 Pod들과 연결
    # kubectl expose deployment <name> --port=80
    service = client.V1Service(
        metadata=client.V1ObjectMeta(name=SERVICE_NAME),
        spec=client.V1ServiceSpec(
            selector={"app": APP_LABEL},
            ports=[client.V1ServicePort(port=80, target_port=80)],
        ),
    )
    core_v1.create_namespaced_service(namespace=NAMESPACE, body=service)
    print(f"created service: {SERVICE_NAME} -> app={APP_LABEL}")

    # 정리하고 싶으면 아래 주석을 풀고 실행
    # core_v1.delete_namespaced_service(name=SERVICE_NAME, namespace=NAMESPACE)
    # apps_v1.delete_namespaced_deployment(name=DEPLOYMENT_NAME, namespace=NAMESPACE)


if __name__ == "__main__":
    main()

# 확인:
# kubectl get deploy ex4-demo-deployment
# kubectl get svc ex4-demo-service
# kubectl get endpoints ex4-demo-service
# kubectl delete svc ex4-demo-service deploy ex4-demo-deployment   # 코드에서 삭제를 실행하지 않았다면 직접 지우기
