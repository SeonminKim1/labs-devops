"""ex10: CRD 다루기 (CustomObjectsApi)"""

import time
from kubernetes import client
from config import load_config

GROUP = "example.com"
VERSION = "v1"
PLURAL = "widgets"
KIND = "Widget"
NAMESPACE = "default"
CRD_NAME = f"{PLURAL}.{GROUP}"


def main():
    load_config()
    ext_v1 = client.ApiextensionsV1Api()
    custom_api = client.CustomObjectsApi()

    # 1. CRD 등록 - kubectl apply -f widget-crd.yaml
    crd = client.V1CustomResourceDefinition(
        metadata=client.V1ObjectMeta(name=CRD_NAME),
        spec=client.V1CustomResourceDefinitionSpec(
            group=GROUP,
            names=client.V1CustomResourceDefinitionNames(
                plural=PLURAL, singular="widget", kind=KIND, list_kind="WidgetList"
            ),
            scope="Namespaced",
            versions=[
                client.V1CustomResourceDefinitionVersion(
                    name=VERSION,
                    served=True,
                    storage=True,
                    schema=client.V1CustomResourceValidation(
                        open_apiv3_schema=client.V1JSONSchemaProps(
                            type="object",
                            properties={
                                "spec": client.V1JSONSchemaProps(
                                    type="object",
                                    x_kubernetes_preserve_unknown_fields=True,
                                )
                            },
                        )
                    ),
                )
            ],
        ),
    )
    ext_v1.create_custom_resource_definition(body=crd)
    print(f"created CRD: {CRD_NAME}")

    # CRD가 API 서버에 등록되는 데 약간 시간이 걸림
    time.sleep(3)

    # 2. 커스텀 리소스 생성 - kubectl apply -f my-widget.yaml
    widget = {
        "apiVersion": f"{GROUP}/{VERSION}",
        "kind": KIND,
        "metadata": {"name": "ex10-demo-widget"},
        "spec": {"size": "large", "color": "blue"},
    }
    custom_api.create_namespaced_custom_object(
        group=GROUP, version=VERSION, namespace=NAMESPACE, plural=PLURAL, body=widget,
    )
    print("created custom object: ex10-demo-widget")

    # 3. 조회 - kubectl get widgets
    widgets = custom_api.list_namespaced_custom_object(
        group=GROUP, version=VERSION, namespace=NAMESPACE, plural=PLURAL,
    )
    for item in widgets["items"]:
        print(item["metadata"]["name"], item["spec"])

    # 정리하고 싶으면 아래 주석을 풀고 실행
    # custom_api.delete_namespaced_custom_object(
    #     group=GROUP, version=VERSION, namespace=NAMESPACE, plural=PLURAL, name="ex10-demo-widget"
    # )
    # ext_v1.delete_custom_resource_definition(name=CRD_NAME)


if __name__ == "__main__":
    main()

# 확인:
# kubectl get crd widgets.example.com
# kubectl get widgets
# kubectl get widget ex10-demo-widget -o yaml
# kubectl delete widget ex10-demo-widget   # 코드에서 삭제를 실행하지 않았다면 직접 지우기
# kubectl delete crd widgets.example.com
