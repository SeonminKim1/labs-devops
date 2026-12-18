# 02-scheduling

주의: 노드의 label과 taint를 바꾼다. 특히 taint는 그 노드에 새로 배치되는 **모든** Pod에 영향을 주므로 끝나면 되돌린다.

```bash
NODE=$(kubectl get nodes -o jsonpath='{.items[0].metadata.name}')
```

## nodeAffinity

```bash
kubectl -n ex-k8s apply -f 02-scheduling/1-node-affinity.yaml
kubectl -n ex-k8s get pod node-affinity-demo            # Pending (조건에 맞는 노드 없음)
kubectl label node $NODE disktype=ssd gpu=true cpu-cores=16
kubectl -n ex-k8s get pod node-affinity-demo            # Running
kubectl label node $NODE disktype- gpu- cpu-cores-      # 되돌리기. 이미 배치된 Pod는 그대로 (IgnoredDuringExecution)
```

## taint, toleration

taint는 노드가 Pod를 밀어내는 표시이고, toleration은 그 표시를 견딘다는 선언이다.

```bash
kubectl taint node $NODE spray=mortein:NoSchedule
kubectl -n ex-k8s apply -f 02-scheduling/2-toleration.yaml
kubectl -n ex-k8s get pod with-toleration without-toleration   # Running / Pending
kubectl taint node $NODE spray=mortein:NoSchedule-             # 끝의 -가 제거. 이제 둘 다 Running
```

운영 중인 노드의 taint를 교체할 때는 그 사이 새 Pod가 배치되지 않게 `kubectl cordon <노드>` → 교체 → `kubectl uncordon <노드>` 순서로 한다.

## PriorityClass

```bash
kubectl -n ex-k8s apply -f 02-scheduling/3-priority-class.yaml
kubectl -n ex-k8s get pod priority-demo -o jsonpath='{.spec.priority}'   # 1000000
```
