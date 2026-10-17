"""ex8: ServiceAccount 생성 + RBAC(Role/RoleBinding) 부여"""
from kubernetes import client
from config import load_config

NAMESPACE = "default"
SERVICE_ACCOUNT_NAME = "ex8-demo-sa"
ROLE_NAME = "ex8-demo-role"
ROLE_BINDING_NAME = "ex8-demo-rolebinding"
POD_NAME = "ex8-demo-pod"

def main():
    load_config()
    core_v1 = client.CoreV1Api()
    rbac_v1 = client.RbacAuthorizationV1Api()

    # 1. ServiceAccount 생성 - kubectl create serviceaccount <name>
    sa = client.V1ServiceAccount(metadata=client.V1ObjectMeta(name=SERVICE_ACCOUNT_NAME))
    core_v1.create_namespaced_service_account(namespace=NAMESPACE, body=sa)
    print(f"created serviceaccount: {SERVICE_ACCOUNT_NAME}")

    # 2. Role 생성 - pods에 대한 get/list/watch 권한만 부여
    role = client.V1Role(
        metadata=client.V1ObjectMeta(name=ROLE_NAME),
        rules=[
            client.V1PolicyRule(
                api_groups=[""],
                resources=["pods"],
                verbs=["get", "list", "watch"],
            )
        ],
    )
    rbac_v1.create_namespaced_role(namespace=NAMESPACE, body=role)
    print(f"created role: {ROLE_NAME}")

    # 3. RoleBinding 생성 - Role을 ServiceAccount에 연결
    role_binding = client.V1RoleBinding(
        metadata=client.V1ObjectMeta(name=ROLE_BINDING_NAME),
        subjects=[
            client.RbacV1Subject(
                kind="ServiceAccount", name=SERVICE_ACCOUNT_NAME, namespace=NAMESPACE
            )
        ],
        role_ref=client.V1RoleRef(
            api_group="rbac.authorization.k8s.io", kind="Role", name=ROLE_NAME
        ),
    )
    rbac_v1.create_namespaced_role_binding(namespace=NAMESPACE, body=role_binding)
    print(f"created rolebinding: {ROLE_BINDING_NAME}")

    # 4. 해당 ServiceAccount를 쓰는 Pod 생성
    pod = client.V1Pod(
        metadata=client.V1ObjectMeta(name=POD_NAME),
        spec=client.V1PodSpec(
            service_account_name=SERVICE_ACCOUNT_NAME,
            containers=[client.V1Container(name="nginx", image="nginx:latest")],
        ),
    )
    core_v1.create_namespaced_pod(namespace=NAMESPACE, body=pod)
    print(f"created pod: {POD_NAME} (serviceAccount={SERVICE_ACCOUNT_NAME})")

    # 정리하고 싶으면 아래 주석을 풀고 실행
    # core_v1.delete_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
    # rbac_v1.delete_namespaced_role_binding(name=ROLE_BINDING_NAME, namespace=NAMESPACE)
    # rbac_v1.delete_namespaced_role(name=ROLE_NAME, namespace=NAMESPACE)
    # core_v1.delete_namespaced_service_account(name=SERVICE_ACCOUNT_NAME, namespace=NAMESPACE)


if __name__ == "__main__":
    main()

# 확인:
# kubectl get sa ex8-demo-sa
# kubectl get role ex8-demo-role
# kubectl get rolebinding ex8-demo-rolebinding
# kubectl auth can-i list pods --as=system:serviceaccount:default:ex8-demo-sa
# kubectl auth can-i delete pods --as=system:serviceaccount:default:ex8-demo-sa   # 권한 없어서 no가 나와야 정상
# kubectl delete pod ex8-demo-pod; kubectl delete rolebinding ex8-demo-rolebinding; kubectl delete role ex8-demo-role; kubectl delete sa ex8-demo-sa   # 코드에서 삭제를 실행하지 않았다면 직접 지우기
