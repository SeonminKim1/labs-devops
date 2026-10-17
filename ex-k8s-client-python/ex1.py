"""ex1: 클러스터 연결 & 네임스페이스 생성, 목록 조회"""
from config import load_config
from kubernetes import client


def main():
    # 0. config 로드 - 현재바라보고 있는 클러스터 환경
    load_config()
    v1 = client.CoreV1Api()

    # 1. kubectl create namespace <namespace 이름>
    ns1 = v1.create_namespace(body=client.V1Namespace(metadata=client.V1ObjectMeta(name="ns1")))
    ns2 = v1.create_namespace(body=client.V1Namespace(metadata=client.V1ObjectMeta(name="ns2")))
    print(ns1.metadata.name, ns2.metadata.name)

    # 2. kubectl get ns
    ns_list = v1.list_namespace()
    print(ns_list)

if __name__ == "__main__":
    main()

# 확인:
# kubectl get ns ns1 ns2
# kubectl get pods -A
# kubectl get pods -n kube-system
