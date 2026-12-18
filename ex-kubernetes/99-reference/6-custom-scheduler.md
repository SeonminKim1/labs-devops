# 추가 스케줄러

```yaml
# Pod에서 사용할 스케줄러 지정
spec:
  schedulerName: my-custom-scheduler
---
# 방법 1: 스케줄러를 Deployment로 하나 더 띄운다 (RBAC 권한이 있는 ServiceAccount 필요)
spec:
  serviceAccountName: my-scheduler-sa
  containers:
    - name: scheduler
      image: registry.k8s.io/kube-scheduler:<클러스터와 같은 버전>
      command:
        - kube-scheduler
        - --config=/etc/kubernetes/scheduler/scheduler-config.yaml
        - --secure-port=10260  # 기본 스케줄러(10259)와 겹치지 않게
---
# 방법 2: 스케줄러 하나에 프로필을 여러 개 둔다 (위 --config 파일)
apiVersion: kubescheduler.config.k8s.io/v1
kind: KubeSchedulerConfiguration
leaderElection:
  leaderElect: true
  resourceName: my-custom-scheduler
profiles:
  - schedulerName: fast-scheduler
    plugins:
      score:
        disabled:
          - name: NodeResourcesBalancedAllocation
  - schedulerName: my-custom-scheduler
```
