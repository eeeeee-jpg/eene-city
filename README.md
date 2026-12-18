# eene-city

1인칭 가상 도시 포트폴리오 사이트.

## 설치

의존성 버전은 적어두지 않았다. 내가 적은 버전이 실제로 없으면 설치가 깨지기
때문에, 아래 명령으로 현재 버전을 받는 쪽이 안전하다.

```bash
pnpm install
```

2026-12-17에 받은 버전이 `package.json`에 고정돼 있다.

Node 22. `.nvmrc`에 박아뒀다.

`pnpm assets`는 KTX-Software 4.x의 `ktx`가 PATH에 있어야 돈다.
Windows는 [GitHub 릴리스](https://github.com/KhronosGroup/KTX-Software/releases)의
설치 파일을 쓴다. 설치 후 터미널을 새로 연다.

## 명령

| 명령          | 하는 일                                                    |
| ------------- | ---------------------------------------------------------- |
| `pnpm dev`    | 개발 서버                                                  |
| `pnpm check`  | 타입, 린트, 포맷, 테스트, 예산을 한 번에                   |
| `pnpm budget` | 용량 예산만 검사                                           |
| `pnpm assets` | assets-src의 glb를 meshopt + KTX2로 변환해 public에 떨군다 |

## 공간 하나 단독으로 열기

```
pnpm dev
# http://localhost:5173/?sandbox=cafe
```

전체 도시를 띄우지 않고 공간 하나만 확인할 수 있다. 여럿이 동시에 작업할 때
이게 있어야 충돌이 줄어든다.

## 공간을 하나 맡았다면

1. `src/spaces/contract.ts` 를 읽는다
2. `src/spaces/<공간>/SPEC.md` 를 읽는다
3. `src/core/` 는 읽기만 한다. 고쳐야 할 것 같으면 멈추고 계약 변경을 요청한다
4. `src/sandbox/pages/<공간>.tsx` 를 같이 만든다
5. `pnpm check` 가 통과해야 완료다

규칙 전체는 `CLAUDE.md` 에 있다.
