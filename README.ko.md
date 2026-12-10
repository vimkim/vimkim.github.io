<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="vimkim.dev 한영 이력서 사이트 및 Typst PDF 빌드 파이프라인">
  </picture>
</p>

<p align="center"><a href="./README.md">English</a> · <strong>한국어</strong></p>

`vimkim.dev`는 GitHub Pages에서 운영하는 한영 정적 이력서 사이트입니다. `uv` 기반 Python 프로젝트로 구성되어 있으며, Pydantic으로 검증된 단일 소스 `data/cv.yaml`에서 `/` (`index.html`), `/ko/` (`ko/index.html`), 그리고 4종의 Typst PDF(영문 1페이지 US Letter 이력서 + 기본본, 국문 2페이지 A4 경력기술서 + 기본본)를 생성합니다.

## 동작 방식

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/how-it-works-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/how-it-works-light.svg">
    <img src="./assets/readme/how-it-works-light.svg" width="100%" alt="vimkim.dev 단일 소스 빌드 및 배포 흐름 다이어그램">
  </picture>
</p>

`src/cv_builder/build.py`는 `data/cv.yaml`을 검증한 뒤 `templates/index.html.j2`와 `style.css`로 영문/국문 HTML 페이지를 렌더링하고, `templates/cv.typ`을 Typst로 컴파일해 영문 US Letter·국문 A4 PDF와 기본 PDF 파일을 만듭니다. `/`와 `/ko/` 모두 기본적으로 라이트 테마로 열리며 사용자가 버튼을 눌렀을 때만 `localStorage`에 다크 모드를 저장합니다. 상세한 구조는 [`/architecture`](https://vimkim.dev/architecture/) 설명 페이지에서 확인할 수 있습니다.

## 빠른 시작

```sh
uv sync
just build
just serve
```

## 사용법과 구조

`just`를 입력하면 공개 레시피 목록이 나오고, `just --choose`로 원하는 작업을 골라 실행할 수 있습니다.

| 레시피 | 용도 | 출력 또는 바인딩 |
|---|---|---|
| `just serve` | 모든 인터페이스에서 정적 사이트 미리보기 실행 | `0.0.0.0:8775` (`HOST`, `PORT` 재정의 가능) |
| `just serve-dev2` | dev2 호스트 IP에서 정적 사이트 미리보기 실행 | `192.168.4.2:8775` |
| `just build` | 한영 HTML 페이지 및 전체 PDF 빌드 | `index.html`, `ko/index.html`, `Daehyun-Kim-CV*.pdf` |
| `just web` | 영문 및 국문 HTML 페이지만 빌드 | `index.html`, `ko/index.html` |
| `just pdf` | 영문 1p Letter·국문 2p A4 PDF 컴파일 | `Daehyun-Kim-CV-letter.pdf`, `Daehyun-Kim-CV-ko-a4.pdf`, 기본 PDF |
| `just docs` | Archify 아키텍처 설명 페이지 빌드 | `docs/architecture.html`, `architecture/index.html` |
| `just readme-diagrams` | README용 라이트/다크 SVG 내보내기 | `assets/readme/how-it-works-{light,dark}.svg` |
| `just check` | Playwright 및 pypdf 검증 실행 | 실패 시 0이 아닌 종료 코드 반환 |
| `just publish` | `origin/main`에서 GitHub Pages 수동 배포 실행 | `pages.yml` (`workflow_dispatch`) 트리거 |

주요 파일 구성:

- `data/cv.yaml`: 영문 및 국문 이력서 콘텐츠 단일 원본 데이터.
- `src/cv_builder/`: Pydantic 스키마(`schema.py`) 및 Jinja2/Typst 빌드 CLI(`build.py`).
- `templates/index.html.j2`, `style.css`: Precision Technical Monograph 웹 템플릿과 테마 토큰.
- `templates/cv.typ`: 영문 1페이지 US Letter 및 국문 2페이지 A4 레이아웃을 지원하는 Typst PDF 템플릿.
- `docs/architecture.archify.md`, `architecture/index.html`: Archify 설명 페이지 소스와 라이트 기본 출력물.
- `utils/`: `justfile` 레시피가 호출하는 보조 스크립트(`build-docs.sh`, `build-readme-diagrams.sh`, `check-site.py`, `publish.sh`).

## 개발과 검증

원격 저장소에 푸시하기 전에 로컬에서 전체 빌드, 검증 스크립트, 문서 생성기를 실행합니다.

```sh
just build
just check
just docs
just readme-diagrams
```

`just check`는 브라우저가 다크 모드를 선호하더라도 `/`, `/ko/`, `/architecture/`가 라이트 테마로 열리는지 확인합니다. 또한 다크 모드 토글이 새로고침과 언어 전환 후에도 유지되는지, `390px` 모바일 너비에서 가로 스크롤이 없는지, 영문 PDF가 1페이지이고 국문 PDF가 2페이지인지, README 에셋 정합성이 맞는지 함께 검사합니다.

로컬 Typst PDF 빌드(`just pdf` / `just build`)는 로컬에 설치된 `Pretendard`와 `IBM Plex Mono` 폰트를 사용하며, 해당 폰트가 없는 환경에서는 `Noto Sans CJK KR`과 `Source Code Pro`로 자동 폴백됩니다.
