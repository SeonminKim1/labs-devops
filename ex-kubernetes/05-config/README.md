# 05-config: 설정값과 비밀값

## ConfigMap, Secret

파일: [`1-configmap-secret.yaml`](1-configmap-secret.yaml), [`1-config-fail.yaml`](1-config-fail.yaml)

```bash
kubectl apply -f 05-config/1-configmap-secret.yaml
kubectl exec config-demo -- env                         # 방식 1: 환경 변수
kubectl exec config-demo -- cat /etc/config/APP_COLOR   # 방식 2: 파일

# Secret은 암호화가 아니라 base64 인코딩이라 누구나 되돌릴 수 있다
kubectl get secret my-secretconfig -o jsonpath='{.data.DB_PW}' | base64 -d

kubectl apply -f 05-config/1-config-fail.yaml
kubectl describe pod config-fail   # configmap "no-such-configmap" not found
```

## YAML 없이 명령으로 만들기

```bash
kubectl create configmap <이름> --from-literal=APP_COLOR=darkblue --from-literal=APP_OTHER=disregard
kubectl create secret generic <이름> --from-literal=DB_NAME=darkblue --from-literal=DB_PW=disregard
kubectl create configmap <이름> --from-env-file=<파일>   # 파일의 KEY=VALUE 한 줄이 key 하나
kubectl create configmap <이름> --from-file=<파일>       # 파일 전체가 key 하나
```

사설 이미지 저장소의 로그인 정보도 Secret으로 만들고, Pod의 `spec.imagePullSecrets`에 이름을 적는다.

```bash
kubectl create secret docker-registry <이름> --docker-server=<주소> \
  --docker-username=<계정> --docker-password=<비밀번호>
```

끝에 `--dry-run=client -o yaml`을 붙이면 만들지 않고 YAML만 출력한다.
