# 이윤정 — B2C 서비스 기획 포트폴리오

고객의 문제, 서비스 기획 결정, 실제 이용 흐름, 본인의 기여와 성과를 중심으로 구성한 정적 포트폴리오입니다.

로컬 작업 폴더: `/Users/idongju/dev/이윤정`

## 미리보기

```sh
python3 scripts/build.py
python3 -m http.server 4175 --bind 127.0.0.1 --directory site
```

http://127.0.0.1:4175 에서 확인합니다.

## 구조

- `scripts/project_catalog.py`: 원문 13페이지의 16개 프로젝트. 한국타이어 3개, 제주항공 13개를 분리해 관리합니다.
- `scripts/build.py`: 홈·16개 상세 페이지·경력 요약·출처·404 등 20개 정적 페이지 생성. 외부 패키지가 필요 없습니다.
- `site/assets/capabilities.css`: 회사별 역량 카드, 프로젝트의 네 단계 구성, 반응형 레이아웃.
- `site/assets/capabilities.js`: 데스크톱 호버·클릭, 모바일 탭, 키보드 탐색, 앵커 이동, 스크롤 등장 및 진행 표시. 모션 축소 설정을 지원합니다.
- `scripts/project_media.py`와 `site/assets/projects/catalog.json`: 16개 프로젝트의 32개 이미지 배치와 출처·캡션을 관리합니다. 기본 빌드에 포함되므로 페이지를 다시 생성해도 이미지가 유지됩니다.
- `site/assets/project-media.css`, `project-media.js`: 원본 비율을 보존하는 큰 갤러리와 이미지 확대 보기. 포스터·제품·서비스 화면별 레이아웃을 적용합니다.
- `site/resume.html`: 16개 전체 프로젝트의 인쇄 / PDF 저장용 경력 요약.
- `site/credits.html`: 공식 로고·사진·서체·자료 출처 및 성과 해석 기준.
- `research/`: 비공개 로컬 검토 자료 및 이전 버전 백업. Git에서 제외됩니다.

첫 화면은 한국타이어 → 제주항공 순서입니다. 역량별 관련 프로젝트로 바로 이동하거나 전체 사례를 순서대로 읽을 수 있습니다. 모든 사례와 경력 요약은 **역량 → 프로젝트 → 성과 → 인사이트** 순서를 따릅니다. 뮤직을 한국타이어의 첫 사례로 배치했고, 자전거 케이스 도입과 후속 리뉴얼, 쿠폰과 알림톡을 각각 별도 프로젝트로 구분했습니다.

이전 `home_v3.py`, `content_updates.py`, 기존 CSS/JS는 이전 디자인 참조용이며 현재 생성 과정과 페이지에서 사용하지 않습니다.

## GitHub Pages

사용자가 지정한 GitHub 계정과 신규 저장소에 연결합니다. 아직 원격 계정/저장소를 설정하지 않았습니다.

1. 아래 파일을 포함해 새 저장소로 업로드합니다. 원본 경력기술서 PDF와 `research/`는 올리지 않습니다.
2. 저장소 Settings → Pages → Source를 GitHub Actions로 선택합니다.
3. `.github/workflows/pages.yml`은 `site/` 변경을 포함한 main push 또는 수동 실행 때 완성된 정적 파일만 업로드합니다.
4. 주소는 `https://<ACCOUNT>.github.io/<REPOSITORY>/`입니다. 내부 자원은 상대경로라 계정·저장소 이름 변경에도 동작합니다.

의존성 설치, 테스트 행렬, 브라우저 설치, 별도 번들 빌드 없이 배포하는 단일 작업입니다. 실제 계정이 확인되기 전에는 원격 저장소 생성/푸시/배포를 하지 않습니다.

## 콘텐츠 관리

프로젝트 내용은 `scripts/project_catalog.py`를 수정한 뒤 `python3 scripts/build.py`를 실행합니다. CSS/JS는 `site/assets/`에서 수정합니다.
연락처는 전달받지 않아 임의로 넣지 않았습니다. 공개할 이메일을 확인한 뒤 연락 링크를 추가할 수 있습니다.
개인 역할과 수치는 제공된 경력기술서 기준입니다. 이미지는 당시 행사·출시 자료, 현재 공식 서비스 자료, 검토 업체의 공개 예시를 캡션에서 구분합니다. 이미지 수정은 `site/assets/projects/catalog.json`에서 하며, 원본 자료 준비 스크립트는 로컬 `research/media-source/prepare_media.py`에 보관합니다.

사진·회사 자료의 권리는 원 권리자에게 있고, SUIT와 Figtree 폰트는 각각 `SUIT-LICENSE.txt`, `FIGTREE-LICENSE.txt`를 따릅니다. 회사 표시는 공식 로고 원본을 사용합니다. 이 저장소에 외부 자료의 재배포 권리를 포괄적으로 부여하는 라이선스를 붙이지 않습니다.
