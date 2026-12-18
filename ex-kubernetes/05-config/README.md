# 05-config

```bash
kubectl -n ex-k8s apply -f 05-config/1-configmap-secret.yaml
kubectl -n ex-k8s exec config-demo -- env                        # 방식 1: 환경 변수
kubectl -n ex-k8s exec config-demo -- cat /etc/config/APP_COLOR  # 방식 2: 파일

# Secret은 암호화가 아니라 base64 인코딩이라 누구나 되돌릴 수 있다
kubectl -n ex-k8s get secret my-secretconfig -o jsonpath='{.data.DB_PW}' | base64 -d

kubectl -n ex-k8s apply -f 05-config/1-config-fail.yaml
kubectl -n ex-k8s describe pod config-fail                       # configmap "no-such-configmap" not found
```

## YAML 없이 명령으로 만들기

```bash
kubectl create configmap <이름> --from-literal=APP_COLOR=darkblue --from-literal=APP_OTHER=disregard
kubectl create secret generic <이름> --from-literal=DB_NAME=darkblue --from-literal=DB_PW=disregard   # [원본] geneirc (오타)
kubectl create configmap <이름> --from-env-file=<파일>   # 파일의 KEY=VALUE 한 줄이 key 하나
kubectl create configmap <이름> --from-file=<파일>       # 파일 전체가 key 하나
```

끝에 `--dry-run=client -o yaml`을 붙이면 만들지 않고 YAML만 출력한다.
