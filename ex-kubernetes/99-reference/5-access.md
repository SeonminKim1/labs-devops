# 클러스터 접속과 인증

## kubeconfig

파일 구조는 [`5-kubeconfig.yaml`](5-kubeconfig.yaml)에 있다.

```bash
kubectl config view
kubectl config get-contexts
kubectl config use-context <이름>
kubectl config --kubeconfig=<파일> get-contexts    # 다른 파일 사용
```

`kubectx`, `kubens`를 설치하면 클러스터와 네임스페이스를 더 짧게 바꿀 수 있다.

## 인증서 발급 (CSR)

```bash
cat <이름>.csr | base64 -w 0              # CSR 오브젝트의 spec.request에 넣을 값 (Mac은 base64만)
kubectl get csr                           # Pending
kubectl certificate approve <CSR 이름>    # 거절은 deny
kubectl get csr <CSR 이름> -o jsonpath='{.status.certificate}' | base64 -d
```

서명은 controller-manager가 `--cluster-signing-cert-file`, `--cluster-signing-key-file`의 CA로 한다.

## API 직접 호출

`kubectl` 없이 API 서버를 호출하는 방법.

```bash
# [원본] 줄 끝에 \가 빠져 있고, -k는 서버 인증서 검증을 끄므로 --cacert와 함께 쓸 필요가 없다
curl https://<API 서버>:6443 --key admin.key --cert admin.crt --cacert ca.crt

kubectl proxy                                # 인증을 대신 처리해 준다
curl localhost:8001/api/v1/namespaces        # 다른 터미널에서
```
