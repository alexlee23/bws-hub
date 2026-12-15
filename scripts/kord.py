"""한국희귀·난치성질환연합회(KORD) 공지 → 'BWS 가족을 위한 지원·행사 소식' 뉴스 게시.

매일 밤 KORD 게시판 목록을 읽고, 환우 가족에게 쓸모 있는 공고(의료비·생계비 지원,
행사·캠프, 설문, 정책 변화)만 골라 data/support.json 에 쌓고,
사이트(Astro)가 빌드할 때 공고마다 /support/<게시판>-<번호>/ 뉴스 게시글을 만든다. 원문 링크는 항상 붙인다.

본문은 통째로 복사하지 않고 핵심 항목(대상·기간·지원내역·문의 등)만 뽑아 요약한다.
고르는 기준은 아래 설정값만 고치면 바뀐다.
"""
import html
import json
import os
import re
from datetime import date

BASE = "https://www.kord.or.kr/bbs/board.php"

# 읽을 게시판: (게시판 코드, 이름, 이 점수 이상만 게시)
BOARDS = [
    ("0601", "공지사항", 2),
    ("0604", "복지뉴스", 2),
    ("0605", "유관기관소식", 4),  # 식약처 뉴스레터 등이 많아 문턱을 높인다
]

# 제목에 있으면 무조건 제외 (운영·행정 공지)
EXCLUDE = ("기부금 영수증", "선거", "공익위반", "후원 내역", "후원내역", "재정", "결산",
           "감사보고", "채용", "구인", "뉴스레터", "안심패밀리", "정기총회", "이사회")

# 공고 종류: (종류, 표시 이름, 기본 점수, 제목 키워드)
KINDS = [
    ("result", "선정 결과", 1, ("선정결과", "결과 안내", "결과안내", "결과 발표")),
    ("apply", "신청·모집", 3, ("신청 안내", "신청안내", "모집", "신청", "참여자", "공모", "초대", "참가")),
    ("survey", "설문·조사", 2, ("조사", "설문")),
    ("policy", "정책·제도", 2, ("공동성명", "성명", "촉구", "본인부담", "산정특례", "제도", "시행", "통계")),
]
DEFAULT_KIND = ("info", "정보", 1)

# BWS 가족에게 특히 쓸모 있는 단어 (제목+본문). 하나라도 있으면 +2
FAMILY_WORDS = ("의료비", "생계비", "교통비", "수술비", "재활", "쉼터", "숙소", "숙박", "캠프",
                "페스티벌", "여행", "글램핑", "소아", "어린이", "아동", "가족", "보호자", "형제",
                "장학", "특수식이", "심리", "상담", "돌봄", "교육", "산정특례", "본인부담")
BWS_WORDS = ("벡위드", "베크위드", "베크위트", "벡위트", "beckwith", "비데만", "과성장", "반신비대", "11p15")

# 본문에서 뽑아 게시글 표에 보여줄 항목 (표시 이름, 찾을 이름들)
FIELDS = [
    ("대상", ("신청대상", "신청 대상", "참여 대상", "참여대상", "지원 대상자", "지원대상", "지원 대상", "모집대상", "모집 대상", "조사대상", "조사 대상", "대상")),
    ("지원 내용", ("지원내역", "지원 내역", "지원내용", "지원 내용", "지원금액", "혜택", "주요 조사내용")),
    ("일시", ("일시", "행사일시", "진행일정", "진행 일정", "일정")),
    ("장소", ("장소",)),
    ("신청 기간", ("신청기간", "신청 기간", "접수기간", "접수 기간", "모집기간", "모집 기간", "조사기간", "조사 기간", "공모기간")),
    ("지원 기간", ("지원기간", "지원 기간")),
    ("신청 방법", ("신청방법", "신청 방법", "조사방법", "조사 방법", "접수방법", "접수 방법")),
    ("결과 발표", ("선정결과 공지예정일", "선정결과 발표", "결과 발표", "발표일")),
    ("문의", ("문의", "문 의")),
]


# ---------- 목록·본문 읽기 (그누보드 basic 스킨) ----------

def _clean(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
LINK = re.compile(r'<td class="td_subject">.*?<a href="([^"]*wr_id=(\d+)[^"]*)"[^>]*>(.*?)</a>(.*?)</td>', re.S)
DATE = re.compile(r'<td class="td_datetime[^"]*">\s*([\d-]+)\s*</td>')
NUM = re.compile(r'<td class="td_num[^"]*">\s*(\S*?)\s*</td>', re.S)


def parse_list(page, board):
    """게시판 목록 HTML → [{wr_id, title, date, views, popular, pinned}]"""
    out = []
    for row in ROW.findall(page):
        m = LINK.search(row)
        if not m:
            continue
        nums = NUM.findall(row)
        d = DATE.search(row)
        views = nums[-1] if nums else ""
        out.append({
            "board": board,
            "wr_id": m.group(2),
            "title": _clean(m.group(3)),
            "date": d.group(1) if d else "",
            "views": int(views) if views.isdigit() else 0,
            "popular": "인기" in m.group(4),
            "pinned": "공지" in (nums[0] if nums else "") or "notice" in row[:200],
        })
    return out


def parse_detail(page):
    """게시글 HTML → (본문 줄 목록, 첨부파일 [{name, url}], 작성 시각)"""
    m = re.search(r'<div id="bo_v_con">(.*?)</div>\s*(?:<!--|</section>|<div id="bo_v_)', page, re.S)
    body = m.group(1) if m else ""
    body = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</tr>", "\n", body)
    lines = [_clean(x) for x in body.split("\n")]
    lines = [x for x in lines if x and not re.fullmatch(r"[=\-\s]*(아\s*래)?[=\-\s]*", x)]
    files = []
    for fm in re.finditer(r'<a href="([^"]*download\.php[^"]*)"[^>]*>(.*?)</a>', page, re.S):
        name = _clean(re.sub(r"\(\s*[\d.]+\s*[KMG]?\s*\)", "", _clean(fm.group(2))))
        files.append({"name": name, "url": html.unescape(fm.group(1))})
    dt = re.search(r"작성일[^\d]*(\d{2,4}-\d{2}-\d{2}(?: \d{2}:\d{2})?)", _clean(page))
    return lines, files, (dt.group(1) if dt else "")


def _is_label(line):
    head = re.sub(r"^[\s\d.)①-⑩▪•·∎■□◆◇●○◎▶►\-*※]+", "", line)
    return any(head.startswith(n) for _, names in FIELDS for n in names) or len(head) <= 8


def extract_fields(lines):
    """'3. 참여 대상: …', '▪ 신청기간 : …' 같은 줄에서 항목 값을 뽑는다."""
    found = {}
    for i, line in enumerate(lines):
        head = re.sub(r"^[\s\d.)①-⑩▪•·∎■□◆◇●○◎▶►\-*※]+", "", line)
        for label, names in FIELDS:
            if label in found:
                continue
            for n in names:
                if head.startswith(n):
                    val = head[len(n):].lstrip(" :：").strip()
                    if not val and i + 1 < len(lines):  # '6. 신청 방법' 다음 줄에 값이 있는 경우
                        val = re.sub(r"^[\s\d.)①-⑩▪•·∎■□◆◇●○◎▶►\-*]+", "", lines[i + 1]).strip()
                        nxt = lines[i + 2] if i + 2 < len(lines) else ""
                        # 값이 두 줄로 나뉜 경우 ('…받은 자 중' / '최근 1년 이내…') 이어 붙인다
                        if nxt and not re.match(r"^[\s\d.)①-⑩▪•·∎■□◆◇●○◎▶►\-*※]", nxt) and not _is_label(nxt) and len(val) < 80:
                            val = f"{val} {nxt}"
                    if val:
                        found[label] = val[:160]
                    break
    return found


DATE_PAT = re.compile(r"(20\d{2})\s*[.년\-/]\s*(\d{1,2})\s*[.월\-/]\s*(\d{1,2})")


def deadline_of(fields):
    """신청 기간의 마지막 날짜 (YYYY-MM-DD). 없으면 ''"""
    for key in ("신청 기간",):
        ds = DATE_PAT.findall(fields.get(key, ""))
        if ds:
            y, m, d = ds[-1]
            try:
                return date(int(y), int(m), int(d)).isoformat()
            except ValueError:
                pass
    return ""


# ---------- 고르기 ----------

def classify(title, text=""):
    t = title.replace(" ", "")
    for kind, label, base, words in KINDS:
        if any(w.replace(" ", "") in t for w in words):
            break
    else:
        kind, label, base = DEFAULT_KIND
    score = base
    hay = (title + " " + text).lower()
    if any(w in hay for w in FAMILY_WORDS):
        score += 2
    if any(w in hay for w in BWS_WORDS):
        score += 5
    return kind, label, score


def excluded(title):
    return any(w in title for w in EXCLUDE)


LEAD = {
    "apply": "신청을 받고 있습니다",
    "result": "선정 결과를 발표했습니다",
    "survey": "참여자를 찾고 있습니다",
    "policy": "관련 소식을 알렸습니다",
    "info": "안내 자료를 올렸습니다",
}


def tips(text, kind):
    """보호자가 놓치기 쉬운 점을 짧게 덧붙인다."""
    out = []
    if any(w in text.lower() for w in BWS_WORDS):
        out.append("본문에 BWS(베크위트-비데만 증후군) 환우회가 언급되어 있습니다." if kind != "result"
                   else "BWS(베크위트-비데만 증후군) 환우회가 선정 명단에 있습니다. 환우회 공지를 확인하세요.")
    if "가입 단체" in text or "가입단체" in text:
        out.append("연합회 가입 단체(환우회) 대표를 통해 신청하는 사업입니다. 환우회 운영진에게 먼저 물어보세요.")
    if "한 가정" in text and "1명" in text:
        out.append("한 가정에서 1명만 신청할 수 있습니다.")
    if "대상질환" in text or "대상 질환" in text:
        out.append("희귀질환자 의료비 지원사업 대상 질환인지 먼저 확인하세요 (질병관리청 희귀질환 헬프라인).")
    if "등기" in text:
        out.append("등기우편으로만 접수합니다. 마감일 발송분까지 인정되는지 원문에서 확인하세요.")
    if kind == "result":
        out.append("신청하셨다면 원문 첨부파일에서 선정 명단과 이후 절차를 확인하세요.")
    return out


def build(item, detail_page):
    lines, files, written = parse_detail(detail_page)
    text = " ".join(lines)
    kind, label, score = classify(item["title"], text)
    if item.get("popular"):
        score += 1
    fields = extract_fields(lines)
    name = re.sub(r"^\s*\[[^\]]*\]\s*", "", item["title"])  # 앞의 [신청 안내] 떼기
    return {
        "id": f"kord:{item['board']}:{item['wr_id']}",
        "source": "한국희귀·난치성질환연합회",
        "source_key": "kord",
        "board": item["board"],
        "board_name": dict((b, n) for b, n, _ in BOARDS).get(item["board"], ""),
        "title": item["title"],
        "headline": name,
        "lead": f"한국희귀·난치성질환연합회가 「{name}」 {LEAD[kind]}.",
        "kind": kind,
        "kind_label": label,
        "score": score,
        "hot": score >= 5,
        "date": item["date"] or written[:10],
        "deadline": deadline_of(fields),
        "fields": fields,
        "tips": tips(text, kind),
        "files": files[:8],
        "url": f"{BASE}?bo_table={item['board']}&wr_id={item['wr_id']}",
        "tags": [kind],
        "slug": f"{item['board']}-{item['wr_id']}",
    }


def collect(fetch, known_ids=(), max_new=15, since="2026-01-01"):
    """fetch(url)->bytes 를 받아 새 공고만 읽는다. 이미 있는 글은 본문을 다시 받지 않는다."""
    out, errors = [], []
    for board, _, min_score in BOARDS:
        try:
            rows = parse_list(fetch(f"{BASE}?bo_table={board}").decode("utf-8", "replace"), board)
        except Exception as e:
            errors.append(f"KORD {board}: {e}")
            continue
        for r in rows:
            rid = f"kord:{board}:{r['wr_id']}"
            if rid in known_ids or excluded(r["title"]) or (r["date"] and r["date"] < since):
                continue
            _, _, pre = classify(r["title"])
            if pre + 2 + 5 < min_score:  # 본문을 봐도 문턱을 못 넘으면 건너뛴다
                continue
            if len(out) >= max_new:
                break
            try:
                item = build(r, fetch(f"{BASE}?bo_table={board}&wr_id={r['wr_id']}").decode("utf-8", "replace"))
            except Exception as e:
                errors.append(f"KORD {board}/{r['wr_id']}: {e}")
                continue
            if item["score"] >= min_score:
                out.append(item)
    return out, errors


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f).get("items", [])
