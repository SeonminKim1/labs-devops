"""공용 kubeconfig 로딩 헬퍼 (모든 exN.py가 여기서 CoreV1Api를 가져온다)"""

from kubernetes import client, config


def load_config():
    config.load_kube_config()
