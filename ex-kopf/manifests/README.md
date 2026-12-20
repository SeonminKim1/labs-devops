# manifests

모든 예제가 쓰는 CRD와 선언 파일 key 설명. `ex-kopf/`에서 `kubectl apply -f manifests/crd.yaml`로 먼저 등록한다.

- `crd.yaml`: `Memo`라는 타입을 정의 (클래스)
- 각 예제 폴더의 `ex*.yaml`: 그 타입으로 만드는 실제 리소스 (인스턴스)

## 공통 key

| key | 의미 |
|---|---|
| `apiVersion` | 어느 API의 몇 버전인지. `<그룹>/<버전>` |
| `kind` | 리소스 종류 |
| `metadata` | 리소스를 식별하는 정보 (`name`, `namespace`, `labels` 등) |
| `spec` | 사용자가 적는 원하는 상태. 안의 key는 `kind`마다 다르다 |
| `status` | operator가 적는 처리 결과. 파일에는 적지 않는다 |

## `crd.yaml`의 `spec`

| key | 의미 |
|---|---|
| `group` | 타입이 속할 API 그룹. 이름이 겹치지 않게 도메인 형식을 쓴다 |
| `scope` | `Namespaced`(Pod처럼 네임스페이스에 속함) 또는 `Cluster`(Node처럼 클러스터 전체) |
| `names.plural` | 복수형. API URL과 CRD 이름에 쓰인다 |
| `names.singular` | 단수형. `kubectl get memo` |
| `names.kind` | YAML의 `kind`에 적는 이름 |
| `names.shortNames` | 줄임말. `kubectl get mm` |
| `versions[].name` | 버전 이름 |
| `versions[].served` | 이 버전으로 API 요청을 받을지 |
| `versions[].storage` | 저장에 쓰는 버전인지. 여러 버전 중 하나만 `true` |
| `versions[].schema.openAPIV3Schema` | 허용할 필드와 타입. 타입이 틀리면 거부된다 |
| `type` / `properties` | 값의 타입 / `object` 안에 둘 수 있는 필드 목록 |
| `x-kubernetes-preserve-unknown-fields` | `properties`에 없는 필드도 버리지 않고 저장 |

## CRD와 Memo의 연결

| `crd.yaml` | Memo 파일 |
|---|---|
| `group` + `versions[].name` | `apiVersion: labs.example.com/v1` |
| `names.kind` | `kind: Memo` |
| `schema`의 `text`, `count` | `spec`에 적을 수 있는 필드 |
