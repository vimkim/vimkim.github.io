<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="vimkim.dev 정적 CV 사이트 및 1페이지 PDF 빌드 파이프라인">
  </picture>
</p>

<p align="center"><a href="./README.md">English</a> · <strong>한국어</strong></p>

`vimkim.dev`는 GitHub Pages에서 운영하는 정적 개인 CV 사이트입니다. `index.html`과 `style.css`로 웹 이력서를 렌더링하고, Pandoc과 XeLaTeX으로 `Daehyun-Kim-CV.md`에서 1페이지 A4 및 Letter PDF를 생성합니다.

## 동작 방식

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/how-it-works-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/how-it-works-light.svg">
    <img src="./assets/readme/how-it-works-light.svg" width="100%" alt="vimkim.dev 빌드 및 배포 흐름 다이어그램">
  </picture>
</p>

`index.html`과 `style.css`는 기본 라이트 팔레트로 웹 CV를 띄우고, 방문자가 버튼을 눌렀을 때만 `localStorage`에 다크 모드를 저장합니다. `just pdf`는 `Daehyun-Kim-CV.md`와 `cv-pdf.tex`를 컴파일해 A4, Letter, 기본 PDF 파일을 만듭니다. 사이트 구조와 동작 원리는 [`/architecture`](https://vimkim.dev/architecture/) 설명 페이지에 정리되어 있습니다.

## 빠른 시작

```sh
just --choose
just serve
just pdf
```

## 사용법과 구조

`just`를 입력하면 공개 레시피 목록이 나오고, `just --choose`로 원하는 작업을 골라 실행할 수 있습니다.

| 레시피 | 용도 | 출력 또는 바인딩 |
|---|---|---|
| `just serve` | 모든 인터페이스에서 정적 사이트 미리보기 실행 | `0.0.0.0:8775` (`HOST`, `PORT` 재정의 가능) |
| `just serve-dev2` | dev2 호스트 IP에서 정적 사이트 미리보기 실행 | `192.168.4.2:8775` |
| `just pdf` | 1페이지 PDF 이력서 전체 재생성 | `Daehyun-Kim-CV-a4.pdf`, `Daehyun-Kim-CV-letter.pdf`, `Daehyun-Kim-CV.pdf` |
| `just docs` | Archify 아키텍처 설명 페이지 빌드 | `docs/architecture.html`, `architecture/index.html` |
| `just readme-diagrams` | README용 라이트/다크 SVG 내보내기 | `assets/readme/how-it-works-{light,dark}.svg` |
| `just check` | Playwright 테마, 레이아웃, 에셋 검증 실행 | 실패 시 0이 아닌 종료 코드 반환 |
| `just publish` | `origin/master`에서 GitHub Pages 수동 배포 실행 | `pages.yml` (`workflow_dispatch`) 트리거 |

주요 파일 구성:

- `index.html`, `style.css`: 웹 CV 마크업, 인쇄 스타일, `:root[data-theme="dark"]` 색상 토큰.
- `Daehyun-Kim-CV.md`, `cv-pdf.tex`: PDF 이력서 Markdown 원문과 XeLaTeX 레이아웃 설정.
- `docs/architecture.archify.md`, `architecture/index.html`: Archify 설명 페이지 소스와 라이트 기본 출력물.
- `utils/`: `justfile` 레시피가 호출하는 보조 스크립트(`build-docs.sh`, `build-readme-diagrams.sh`, `check-site.py`).

## 개발과 검증

원격 저장소에 푸시하기 전에 로컬에서 검증 스크립트를 실행하고 파생 파일을 다시 생성합니다.

```sh
just check
just docs
just readme-diagrams
```

`just check`는 브라우저가 다크 모드를 선호하더라도 `/`와 `/architecture/`가 라이트 테마로 열리는지 확인합니다. 또한 다크 모드 토글이 새로고침 후에도 유지되는지, `390px` 모바일 너비에서 가로 스크롤이 없는지, README 에셋 정합성이 맞는지 함께 검사합니다.
