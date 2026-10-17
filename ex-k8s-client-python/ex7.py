"""ex7: YAML 매니페스트 로드해서 적용"""

from pathlib import Path

from kubernetes import client, utils

from config import load_config

MANIFEST_PATH = Path(__file__).parent / "manifests" / "ex7-demo.yaml"


def main():
    load_config()
    k8s_client = client.ApiClient()

    # 1. YAML 파일을 그대로 읽어서 적용 - kubectl apply -f manifests/ex7-demo.yaml
    utils.create_from_yaml(k8s_client, str(MANIFEST_PATH), namespace="default")
    print(f"applied manifest: {MANIFEST_PATH.name}")


if __name__ == "__main__":
    main()

# 확인:
# kubectl get pod ex7-demo-pod -o wide
# kubectl delete pod ex7-demo-pod   # 코드에서 삭제를 실행하지 않았다면 직접 지우기
