# 🐱 냐냐memo (NYANYA MEMO)

키티 일러스트를 그대로 누끼 떠서 만든 **윈도우 데스크톱 올인원 메모지**입니다.
메모 · 할 일 · 캘린더 · 디데이를 한 창에서 쓰고, 바탕화면 어디에나 띄워 둘 수 있어요.

![메모 모드](preview_memo_mode.png)

## ✨ 기능

| 구분 | 내용 |
| --- | --- |
| 창 | 프레임리스 · 둥근 모서리 · 반투명, 헤더 드래그 이동, 우하단 그립으로 크기 조절, 접기(롤업) |
| 헤더 | 키티 배지 · **냐냐memo** · 📌 항상 위 고정 · 투명도 슬라이더(60~100%) · 새 메모(+) · 접기 · 닫기(트레이로) |
| 메모 | 자유 입력, 글자 크기 A-/A+, 테마 2종(키티 블러쉬 핑크 / 스노우화이트), 복사·붙여넣기 |
| 할 일 | 항목 추가·삭제, 체크하면 취소선, 상단에 `3 / 5 완료` 진행률 바 |
| 캘린더 | 월간 달력(6주), 이전/다음 달, 오늘 강조, 토·일 색상 구분, 날짜 클릭 → 그 날의 메모 입력·자동 저장, 메모가 있는 날에 하트 표시 |
| 디데이 | D-Day 자동 계산(D-3 / D-DAY / D+2), 날짜 + 시간 알림 → 정한 시간에 키티 알림 팝업 |
| 저장 | `%APPDATA%\NyanyaMemo\data.json` — 입력은 750ms 디바운스, 구조 변경·드래그·테마 변경은 즉시 저장 |
| 트레이 | 아이콘 더블클릭으로 복원, 우클릭 메뉴(열기 / 새 메모 / 종료), 닫아도 트레이에 남음 |
| 다중 창 | `+` 버튼으로 메모 창을 여러 개 띄우고 각각 따로 저장 |

### 색상
- 블러쉬 핑크 `#FBD5E2` · `#FCE7EE`
- 순백 `#FFFFFF`
- 포인트 체리레드 `#D01E3C` · `#E8445F` · 리본 `#F83B4F`
- 텍스트 다크 코코아 `#3A2424`

> 누런 버터·아이보리 톤은 쓰지 않았습니다.

## 🖼 미리보기

| | |
| --- | --- |
| 기본 메모 모드 | `preview_memo_mode.png` |
| 할 일 + 캘린더 테마 비교 | `preview_checklist_mode.png` |
| 노트북 바탕화면에 띄운 모습 | `preview_desktop_feel.png` |
| 블로그 썸네일 (1000×1000) | `blog_thumb_nyanya_memo.png` |
| 실행 가이드 (1200×900) | `blog_guide_nyanya_memo.png` |

## 🚀 실행 (개발)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## 📦 윈도우 .exe 빌드

### 1) GitHub Actions (권장)
이 저장소를 GitHub에 올리면 `.github/workflows/build-exe.yml` 이 자동으로 빌드합니다.

- **main 브랜치에 push** → Actions Artifact `NyanyaMemo-windows` 에서 내려받기
- **`v1.0.0` 태그 push** 또는 **Actions 탭에서 Run workflow** → GitHub Release 에 `.exe` 첨부
- 결과 파일 이름은 영문 고정: **`NyanyaMemo-windows-x64.exe`**

### 2) 내 PC에서 직접 빌드

```bat
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed ^
  --icon=assets/app_icon.ico ^
  --add-data "assets;assets" ^
  --name "NyanyaMemo-windows-x64" main.py
```

빌드 결과: `dist\NyanyaMemo-windows-x64.exe`

## 🖼 에셋 다시 만들기

```bash
python tools/cutout_character.py   # 일러스트 누끼 → assets/kitty_tumbler.png · 아이콘 · app_icon.ico
python tools/draw_patterns.py      # 하트·리본 패턴 타일 → assets/pattern/
QT_QPA_PLATFORM=offscreen python tools/render_previews.py   # 미리보기 3장
QT_QPA_PLATFORM=offscreen python tools/render_blog_images.py # 블로그 이미지 2장
QT_QPA_PLATFORM=offscreen python tools/selftest.py           # 헤드리스 기능 점검
```

누끼 원본은 `tools/source/kitty_tumbler.png` 입니다. (흰 배경 일러스트)

## 📁 구조

```
main.py                     앱 전체 (PySide6 단일 파일)
assets/kitty_tumbler.png    누끼 캐릭터 (위젯 우하단)
assets/kitty_icon_256.png   헤더·트레이·알림 아이콘
assets/app_icon.ico         윈도우 아이콘 (16~256)
assets/pattern/tile.png     배경 하트 패턴 타일
tools/                      누끼·패턴·미리보기·블로그 이미지·셀프테스트 스크립트
.github/workflows/          윈도우 exe 자동 빌드
```
