"""ex3: Deployment 생성, 조회 및 수정, 스케일 조정"""

from kubernetes import client

from config import load_config

NAMESPACE = "default"
DEPLOYMENT_NAME = "ex3-demo-deployment"


def main():
    load_config()
    apps_v1 = client.AppsV1Api()

    # 1. 생성 - kubectl create deployment <name> --image=nginx:1.26
    deployment = client.V1Deployment(
        metadata=client.V1ObjectMeta(name=DEPLOYMENT_NAME),
        spec=client.V1DeploymentSpec(
            replicas=1,
            selector=client.V1LabelSelector(match_labels={"app": DEPLOYMENT_NAME}),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(labels={"app": DEPLOYMENT_NAME}),
                spec=client.V1PodSpec(
                    containers=[client.V1Container(name="nginx", image="nginx:1.26")]
                ),
            ),
        ),
    )
    apps_v1.create_namespaced_deployment(namespace=NAMESPACE, body=deployment)
    print(f"created deployment: {DEPLOYMENT_NAME} (replicas=1, image=nginx:1.26)")

    # 2. 조회 - kubectl get deploy <name> -o yaml
    current = apps_v1.read_namespaced_deployment(name=DEPLOYMENT_NAME, namespace=NAMESPACE)
    print(current.spec.replicas, current.spec.template.spec.containers[0].image)

    # 3. 수정 - kubectl set image deployment/<name> nginx=nginx:latest
    apps_v1.patch_namespaced_deployment(
        name=DEPLOYMENT_NAME,
        namespace=NAMESPACE,
        body={
            "spec": {
                "template": {
                    "spec": {"containers": [{"name": "nginx", "image": "nginx:latest"}]}
                }
            }
        },
    )
    print(f"updated deployment image: {DEPLOYMENT_NAME} -> nginx:latest")

    # 4. 스케일 조정 - kubectl scale deployment <name> --replicas=3
    apps_v1.patch_namespaced_deployment_scale(
        name=DEPLOYMENT_NAME,
        namespace=NAMESPACE,
        body={"spec": {"replicas": 3}},
    )
    print(f"scaled deployment: {DEPLOYMENT_NAME} -> replicas=3")

    # 삭제까지 보고 싶으면 아래 주석을 풀고 실행
    # apps_v1.delete_namespaced_deployment(name=DEPLOYMENT_NAME, namespace=NAMESPACE)
    # print(f"deleted deployment: {DEPLOYMENT_NAME}")


if __name__ == "__main__":
    main()

# 확인:
# kubectl get deploy ex3-demo-deployment -o wide
# kubectl get deploy ex3-demo-deployment -o jsonpath='{.spec.template.spec.containers[0].image}'
# kubectl get rs -l app=ex3-demo-deployment
# kubectl get pods -l app=ex3-demo-deployment
# kubectl delete deploy ex3-demo-deployment   # 코드에서 삭제를 실행하지 않았다면 직접 지우기
