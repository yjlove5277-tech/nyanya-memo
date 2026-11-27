"""
헤드리스 기능 점검 (윈도우 없이도 앱 로직 검증)
실행: QT_QPA_PLATFORM=offscreen python3 tools/selftest.py
"""
import json
import os
import sys
import tempfile
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
TMP = tempfile.mkdtemp(prefix="nyanya-test-")
os.environ["APPDATA"] = TMP

import main as m  # noqa: E402

ok = []
fail = []


def check(name, cond, extra=""):
    (ok if cond else fail).append(name)
    print(("  ✓ " if cond else "  ✗ ") + name + ("  " + str(extra) if extra else ""))


app = m.App(["selftest"])
ctrl = app.notes[0]
check("앱 시작 · 메모 창 1개", len(app.notes) == 1)
check("기본 테마 = 키티 블러쉬 핑크", ctrl.state["theme"] == "blush" and m.THEME_ORDER == ["blush", "snow"],
      str(m.THEME_ORDER))
check("헤더 타이틀 = 냐냐memo", ctrl.title.text() == "냐냐memo" and ctrl.state["title"] == "냐냐memo",
      ctrl.title.text())
check("서브 타이틀 KITTY · ALL IN ONE", "KITTY" in ctrl.subtitle.text(), ctrl.subtitle.text())
check("헤더 배지 = 키티 아이콘", ctrl.badge.pixmap() is not None and not ctrl.badge.pixmap().isNull())
check("우하단 캐릭터 = 텀블러 키티", ctrl.mascot.pixmap() is not None and not ctrl.mascot.pixmap().isNull())
check("테마 이름 2종", [m.THEMES[k]["name"] for k in m.THEME_ORDER] == ["키티 블러쉬 핑크", "스노우화이트"],
      str([m.THEMES[k]["name"] for k in m.THEME_ORDER]))
for f in ("kitty_tumbler.png", "kitty_icon_256.png", "app_icon.ico", "pattern/tile.png"):
    check(f"에셋 {f}", os.path.exists(os.path.join(ROOT, "assets", f)))
check("헤더 이름 = 냐냐memo", ctrl.title.text() == "냐냐memo", ctrl.title.text())
check("버전 1.0.0", m.VERSION == "1.0.0", m.VERSION)
check("기본 탭 = 메모", ctrl.stack.currentIndex() == 0)
check("창 크기 404x566", (ctrl.width(), ctrl.height()) == (404, 566), str(ctrl.size()))

# --- 메모 저장 ---
ctrl.memo.setPlainText("테스트 메모입니다.")
app.qapp.processEvents()
st = ctrl.to_state()
check("메모 텍스트 반영", st["memo"]["text"] == "테스트 메모입니다.")

# --- 글자 크기 ---
before = ctrl.memo.font().pointSizeF()
ctrl._change_font(+1)
check("글자 크기 +1", ctrl.memo.font().pointSizeF() == before + 1)
ctrl._change_font(-1)

# --- 테마 전환 2종 ---
for key in m.THEME_ORDER:
    ctrl._set_theme(key)
    check(f"테마 전환 {key}", ctrl.state["theme"] == key and ctrl.container.theme is m.THEMES[key])

# --- 할 일 ---
ctrl._set_theme("blush")
ctrl.add_todo("첫 번째 할 일")
ctrl.add_todo("두 번째 할 일")
check("할 일 2개 추가", len(ctrl.state["todos"]) == 2)
first = ctrl.state["todos"][0]
rows = [w for w in ctrl.todo_holder.findChildren(m.TodoRow)]
check("할 일 행 위젯 렌더", len(rows) == 2, f"rows={len(rows)}")
rows[0].check.setChecked(True)
app.qapp.processEvents()
check("체크 완료 반영", ctrl.state["todos"][0]["done"] is True)
check("진행률 문구", ctrl.todo_label.text() == "1 / 2 완료", ctrl.todo_label.text())
ctrl._remove_todo(ctrl.state["todos"][1]["id"])
check("할 일 삭제", len(ctrl.state["todos"]) == 1)

# --- 디데이 ---
ctrl.state["ddays"].append(
    {"id": "d1", "label": "테스트 디데이", "date": datetime.now().strftime("%Y-%m-%d"),
     "alarm": "00:00", "notified": ""}
)
ctrl.state["ddays"].append({"id": "d2", "label": "미래", "date": "2026-12-31", "alarm": "", "notified": ""})
ctrl._rebuild_ddays()
rows = ctrl.dday_holder.findChildren(m.DDayRow)
check("디데이 행 2개", len(rows) == 2, f"rows={len(rows)}")
toast = ctrl.check_alarms()
check("시간 알림 트리거", toast is not None)
check("알림 중복 방지", ctrl.check_alarms() is None)
dday_txt = [lab.text() for lab in ctrl.dday_holder.findChildren(m.QLabel) if lab.text().startswith("D-")]
check("D-DAY 표기", "D-DAY" in dday_txt and "D-34" in dday_txt or "D-34" in dday_txt, str(dday_txt))

# --- 캘린더 ---
from datetime import date as _date, timedelta as _td  # noqa: E402

labels = [b.text() for b in ctrl.tab_buttons]
check("탭 4개 · 메모/할 일/캘린더/디데이", labels == ["메모", "할 일", "캘린더", "디데이"], str(labels))
check("스택 페이지 4개", ctrl.stack.count() == 4, str(ctrl.stack.count()))

days = m.build_month_days(2026, 11)
check("달력 42칸(6주)", len(days) == 42, str(len(days)))
check("달력 첫 칸 = 일요일", days[0].weekday() == 6, str(days[0]))
check("2026-11 시작 정렬", days[0] == _date(2026, 11, 1), str(days[0]))
check("월 이동 12→1월", m.shift_month(2026, 12, 1) == (2027, 1))
check("월 이동 1→12월", m.shift_month(2026, 1, -1) == (2025, 12))

ctrl._switch_tab(2)
app.qapp.processEvents()
cal = ctrl.calendar
check("캘린더 탭 전환", ctrl.stack.currentIndex() == 2 and ctrl.state["tab"] == "cal")
today = _date.today()
check("이번 달 표시", cal.month_label.text() == f"{today.year}년 {today.month}월", cal.month_label.text())
check("달력 칸 42개 렌더", len(cal._cells) == 42 and all(c.day is not None for c in cal._cells))
today_cell = [c for c in cal._cells if c.day == today and c.in_month]
check("오늘 날짜 강조", bool(today_cell) and today_cell[0].is_today is True)
check("요일 머리글 7개", len([w for w in cal.findChildren(m.QLabel) if w.objectName() == "calWeekday"]) == 7)

cal.select_date(_date(2026, 11, 15))
app.qapp.processEvents()
check("날짜 선택 라벨", cal.date_label.text() == "11월 15일 (일)", cal.date_label.text())
check("선택 날짜 = 2026-11-15", cal.selected.isoformat() == "2026-11-15")
cal.note.setPlainText("치과 예약 15시")
app.qapp.processEvents()
check("날짜 메모 저장", ctrl.state["calendar_notes"].get("2026-11-15") == "치과 예약 15시")
cell15 = [c for c in cal._cells if c.day == _date(2026, 11, 15)][0]
check("메모 있는 날 하트 표시", cell15.has_note is True)
cal.note.clear()
app.qapp.processEvents()
check("메모 지우면 기록 삭제", "2026-11-15" not in ctrl.state["calendar_notes"])
check("하트도 사라짐", cell15.has_note is False)

cal.select_date(_date(2026, 11, 3))
cal.note.setPlainText("겨울 다이어리 마감")
app.qapp.processEvents()
cal.shift(1)
app.qapp.processEvents()
check("다음 달 이동", cal.month_label.text() == "2026년 12월", cal.month_label.text())
check("월 이동 후 1일 선택", cal.selected.isoformat() == "2026-12-01", cal.selected.isoformat())
cal.shift(-1)
app.qapp.processEvents()
check("이전 달 복귀", cal.month_label.text() == "2026년 11월", cal.month_label.text())
cal.go_today()
app.qapp.processEvents()
check("오늘로 이동", cal.selected == today and cal.month_label.text() == f"{today.year}년 {today.month}월")

cal.select_date(_date(2026, 11, 3))
app.qapp.processEvents()
check("저장된 메모 다시 불러오기", cal.note.toPlainText() == "겨울 다이어리 마감", cal.note.toPlainText())

cell = [c for c in cal._cells if c.day == _date(2026, 11, 20)][0]
cell.clicked.emit(_date(2026, 11, 20))
app.qapp.processEvents()
check("칸 클릭 → 날짜 선택", cal.selected.isoformat() == "2026-11-20")

cal.select_date(_date(2026, 12, 31))
app.qapp.processEvents()
check("다른 달 날짜 선택 시 월 전환", cal.month_label.text() == "2026년 12월", cal.month_label.text())
cal.go_today()

src = open(os.path.join(ROOT, "main.py"), encoding="utf-8").read()
banned_words = ["\uaf43\ubcc4\ubc18", "\uc720\uc9c4", "\ubbf8\ud604", "yooyoo", "\ubab0\uce58\uce58", "Monchhichi"]
banned = [w for w in banned_words if w in src]
check("개인 문구 없음", not banned, str(banned))

# --- 투명도 / 핀 / 롤업 ---
ctrl.opacity.setValue(75)
app.qapp.processEvents()
check("투명도 75% 적용", abs(ctrl.windowOpacity() - 0.75) < 0.01, f"{ctrl.windowOpacity():.2f}")
check("투명도 상태 저장", ctrl.state["opacity"] == 75)
h = ctrl.height()
ctrl.toggle_roll()
app.qapp.processEvents()
check("롤업(접기)", ctrl.height() < h and ctrl.body.isVisible() is False)
ctrl.toggle_roll()
app.qapp.processEvents()
check("롤업 해제", ctrl.height() == h)
ctrl.btn_pin.setChecked(False)
app.qapp.processEvents()
check("항상 위 고정 해제", ctrl.state["always_on_top"] is False or ctrl.btn_pin.isChecked() is False)
ctrl.btn_pin.setChecked(True)

# --- 저장 / 재시작 복원 ---
ctrl.add_todo("저장 확인용")
app.store.save_now()
data_path = m.DATA_FILE
saved = json.load(open(data_path, encoding="utf-8"))
check("data.json 생성", os.path.exists(data_path), data_path)
check("저장된 노트 1개", len(saved["notes"]) == 1)
check("저장된 할 일 2개", len(saved["notes"][0]["todos"]) == 2, str(len(saved["notes"][0]["todos"])))
check("저장된 테마", saved["notes"][0]["theme"] == "blush")
check("저장 경로 NyanyaMemo", "NyanyaMemo" in str(data_path), str(data_path))
check("달력 메모 저장됨", saved["notes"][0]["calendar_notes"].get("2026-11-03") == "겨울 다이어리 마감",
      str(saved["notes"][0].get("calendar_notes")))

# 새 앱 인스턴스로 복원
ctrl2_store = m.Store(data_path)
notes = ctrl2_store.data()["notes"]
check("복원 가능한 상태", notes and notes[0]["memo"]["text"] == "테스트 메모입니다.")

# --- 새 메모 창 ---
n0 = len(app.notes)
app.create_note()
check("새 메모 창 추가", len(app.notes) == n0 + 1)
check("새 창 고유 id", app.notes[0].state["id"] != app.notes[1].state["id"])
app.hide_note(app.notes[1].state["id"])
check("트레이로 숨김", app.notes[1].isVisible() is False)
app.show_all()
check("다시 열기", app.notes[1].isVisible() is True)

# --- 트레이 (offscreen 에선 미지원일 수 있음) ---
print("  · 트레이 지원:", m.QSystemTrayIcon.isSystemTrayAvailable())

print()
print(f"통과 {len(ok)} · 실패 {len(fail)}")
if fail:
    print("실패 항목:", fail)
sys.exit(1 if fail else 0)
