# 09-crd: 사용자 정의 리소스 타입

CRD(Custom Resource Definition, 사용자 정의 리소스 타입)로 `Book`이라는 타입을 만들고 단계별로 바꿔 본다.

- CRD: 타입 정의 (클래스) → `*-crd.yaml`
- 커스텀 리소스: 그 타입으로 만든 실제 리소스 (인스턴스) → `*-book.yaml`

모든 예제가 같은 CRD(`books.labs.example.com`)를 수정하므로 1번부터 순서대로 실행한다.
key 설명은 [`ex-kopf/manifests/README.md`](../../ex-kopf/manifests/README.md) 참고.

## 1. 타입 등록하고 리소스 만들기

파일: [`1-crd.yaml`](1-crd.yaml), [`1-book.yaml`](1-book.yaml)

```bash
kubectl apply -f 09-crd/1-book.yaml   # 실패: no matches for kind "Book" (아직 없는 타입)
kubectl apply -f 09-crd/1-crd.yaml    # 타입 등록
kubectl wait --for=condition=established crd/books.labs.example.com
kubectl apply -f 09-crd/1-book.yaml   # 이제 성공
kubectl get book
kubectl explain book.spec             # 스키마가 문서로도 보인다
```

스키마와 다른 값을 넣으면:

```bash
kubectl patch book book-1 --type merge -p '{"spec":{"pages":"abc"}}'    # 거부: 타입이 integer가 아님
kubectl patch book book-1 --type merge -p '{"spec":{"author":"kim"}}'   # 경고만 나오고 author는 버려짐(pruning)
kubectl get book book-1 -o jsonpath='{.spec}'                           # {"pages":100,"title":"hello"}
```

## 2. 검증 규칙과 기본값

파일: [`2-crd.yaml`](2-crd.yaml), [`2-book.yaml`](2-book.yaml), [`2-book-fail.yaml`](2-book-fail.yaml)

`required`, `minLength`, `minimum`, `enum`, `default`를 추가한다.

```bash
kubectl apply -f 09-crd/2-crd.yaml
kubectl apply -f 09-crd/2-book.yaml
kubectl get book book-2 -o jsonpath='{.spec}'   # 적지 않은 genre가 "etc"로 채워짐
kubectl apply -f 09-crd/2-book-fail.yaml        # 거부: genre, pages, title 오류 3개
```

## 3. status 분리와 출력 컬럼

파일: [`3-crd.yaml`](3-crd.yaml), [`3-book.yaml`](3-book.yaml)

`spec`은 사용자가 적는 원하는 상태, `status`는 operator가 적는 처리 결과다.
`subresources.status`를 켜면 일반 수정으로는 `status`가 바뀌지 않는다.

```bash
kubectl apply -f 09-crd/3-crd.yaml
kubectl apply -f 09-crd/3-book.yaml
kubectl patch book book-3 --type merge -p '{"status":{"phase":"Ready"}}'                        # no change (무시됨)
kubectl patch book book-3 --subresource=status --type merge -p '{"status":{"phase":"Ready"}}'   # 반영됨
kubectl get book                                                                                # TITLE, PHASE 컬럼
```

## 4. 중첩 객체, 배열, 맵

파일: [`4-crd.yaml`](4-crd.yaml), [`4-book.yaml`](4-book.yaml), [`4-book-fail.yaml`](4-book-fail.yaml)

```bash
kubectl apply -f 09-crd/4-crd.yaml
kubectl apply -f 09-crd/4-book.yaml
kubectl get book book-4 -o jsonpath='{.spec}'
kubectl explain book.spec.author            # 중첩된 필드도 문서로 보인다
kubectl apply -f 09-crd/4-book-fail.yaml    # 거부: author.name 누락, prices.krw 타입 오류 등
```

## 5. CEL로 검증하기

파일: [`5-crd.yaml`](5-crd.yaml), [`5-book.yaml`](5-book.yaml)

`minimum`, `enum`은 필드 하나만 검사한다. 필드끼리 비교하거나 수정을 막으려면 CEL(검증 표현식)을 쓴다.

```bash
kubectl apply -f 09-crd/5-crd.yaml
kubectl apply -f 09-crd/5-book.yaml
kubectl patch book book-5 --type merge -p '{"spec":{"borrowed":2}}'    # 성공: 2 <= 3
kubectl patch book book-5 --type merge -p '{"spec":{"borrowed":5}}'    # 거부: borrowed가 copies보다 큼
kubectl patch book book-5 --type merge -p '{"spec":{"title":"bye"}}'   # 거부: title은 수정 금지
```

## 6. 여러 버전

파일: [`6-crd.yaml`](6-crd.yaml), [`6-book.yaml`](6-book.yaml)

`v2`를 추가하고 `v1`도 당분간 함께 제공한다. 같은 리소스를 두 버전으로 읽을 수 있다.

```bash
kubectl apply -f 09-crd/6-crd.yaml
kubectl apply -f 09-crd/6-book.yaml
kubectl get books.v2.labs.example.com book-6 -o yaml
kubectl get books.v1.labs.example.com book-6 -o yaml   # 사용 중단 경고, v1에 없는 publisher는 안 보임
kubectl get crd books.labs.example.com -o jsonpath='{.status.storedVersions}'   # ["v1","v2"]
```

주의: `storedVersions`에 `v1`이 있으면 `v1`로 저장된 리소스가 남아 있을 수 있어, CRD에서 `v1`을 지울 수 없다.

## 정리

```bash
kubectl delete crd books.labs.example.com   # 주의: CRD를 지우면 모든 네임스페이스의 Book도 함께 삭제된다
```
