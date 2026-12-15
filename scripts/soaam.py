"""한국백혈병소아암협회(childhoodcancer.or.kr) 공지 → '지원·행사 소식' 뉴스 게시.

입원키트, 치료비·가발·쉼터 지원, 공연·캠프 초대처럼 환우 가족에게 바로 쓸모 있는 공고를
골라 kord.py 와 같은 모양의 항목으로 만든다. (사이트는 아임웹 게시판이라 목록·본문 구조가 다르다)
BWS 아이는 윌름스 종양·간모세포종 같은 소아암 감시 대상이라, 진단을 받은 가족에게 특히 해당된다.
"""
import html
import re

import kord

SOURCE = "한국백혈병소아암협회"
BOARD_URL = "https://childhoodcancer.or.kr/notice/"
MIN_SCORE = 3

# 제목에 있으면 제외 (운영·후원 공지)
EXCLUDE = ("기부금", "모집 완료 보고", "결산", "채용", "후원자", "감사보고", "정관", "이사회", "총회", "현장실습", "자원봉사자")

# 아임웹 게시판 분류 → kord 종류
CATEGORY_KIND = {"신청": "apply", "모집": "apply", "상시접수": "apply", "선정": "result", "결과": "result"}
SKIP_CATEGORIES = ("지원현황",)  # 매달 치료비 지원 내역 공지

# 가족에게 특히 쓸모 있는 단어 (kord.FAMILY_WORDS 에 더해)
EXTRA_WORDS = ("입원키트", "키트", "꾸러미", "가발", "헌혈증", "보금자리", "공연", "초대", "장학", "학습", "복교")


def _clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


ROW = re.compile(r'<ul\b[^>]*\bclass="li_body[^"]*"[^>]*>(.*?)</ul>', re.S)
# 브라우저가 다시 쓴 HTML 과 서버 원본은 속성 순서가 다를 수 있어 순서에 기대지 않는다
TITLE_A = re.compile(r'<a\b([^>]*\bclass="[^"]*list_text_title[^"]*"[^>]*)>(.*?)</a>', re.S)
HREF_IDX = re.compile(r'href="[^"]*?idx=(\d+)')
CATEGORY = re.compile(r'<li\b[^>]*\bclass="category[^"]*"[^>]*>.*?<em\b[^>]*>(.*?)</em>', re.S)
TIME = re.compile(r'<li\b[^>]*\bclass="time"[^>]*>(.*?)</li>', re.S)
READ = re.compile(r'<li\b[^>]*\bclass="read"[^>]*>(.*?)</li>', re.S)


def parse_list(page):
    out = []
    for row in ROW.findall(page):
        m = TITLE_A.search(row)
        idx = HREF_IDX.search(m.group(1)) if m else None
        if not idx:
            continue
        cat = CATEGORY.search(row)
        t = TIME.search(row)
        tt = re.search(r'title="([\d\- :]+)"', t.group(0)) if t else None
        d = re.search(r"\d{4}-\d{2}-\d{2}", (tt.group(1) if tt else "") or (_clean(t.group(1)) if t else ""))
        v = re.findall(r"\d+", _clean(READ.search(row).group(1))) if READ.search(row) else []
        out.append({
            "idx": idx.group(1),
            "title": _clean(m.group(2)),
            "category": _clean(cat.group(1)) if cat else "",
            "date": d.group(0) if d else "",
            "views": int(v[-1]) if v else 0,
        })
    return out


def _inner_div(page, start_tag):
    """start_tag 로 시작하는 div 안쪽 HTML (중첩 div 를 세어 닫는 태그를 찾는다)"""
    i = page.find(start_tag)
    if i < 0:
        return ""
    pos, depth = i + len(start_tag), 1
    for m in re.finditer(r"<(/?)div\b[^>]*>", page[pos:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return page[pos:pos + m.start()]
    return page[pos:]


def parse_detail(page):
    m = re.search(r'<div\b[^>]*\bclass="[^"]*\bboard_txt_area\b[^"]*"[^>]*>', page)
    body = _inner_div(page, m.group(0)) if m else ""
    if not _clean(body):
        # 서버가 주는 원본 HTML 에는 본문이 없고(브라우저에서 그림), 대신 description 메타에 본문 글이 통째로 들어 있다
        dm = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', page)
        if dm:
            txt = html.unescape(dm.group(1))
            txt = re.sub(r"\s*([∎■□◆◇●○◎▶►※]|[①-⑩]|(?<=\s)-\s)", r"\n\1", txt)
            forms = []
            for u in re.findall(r'https://(?:docs\.google\.com/forms|forms\.gle|naver\.me|form\.naver\.com)[^"\'\s<>\\]+', page):
                u = html.unescape(u)
                if u not in forms:
                    forms.append(u)
            files = [{"name": "신청 링크" if len(forms) == 1 else f"신청 링크 {i + 1}", "url": u} for i, u in enumerate(forms[:3])]
            return [x.strip() for x in txt.split("\n") if x.strip()], files
    links = [(html.unescape(u), _clean(t)) for u, t in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', body, re.S)]
    body = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>", "\n", body)
    lines = [_clean(x) for x in body.split("\n")]
    lines = [x for x in lines if x]
    # 본문 안 '신청하기' 같은 버튼 링크는 첨부처럼 보여 준다
    files = [{"name": t, "url": u} for u, t in links if t and u.startswith("http") and len(t) < 40][:6]
    return lines, files


def classify(row, text=""):
    title = row["title"]
    kind, label, score = kord.classify(title, text)
    ck = CATEGORY_KIND.get(row.get("category", ""))
    if ck and ck != kind:
        base = {k: b for k, _, b, _ in kord.KINDS}[ck]
        label = {k: lb for k, lb, _, _ in kord.KINDS}[ck]
        score += base - {k: b for k, _, b, _ in kord.KINDS}.get(kind, kord.DEFAULT_KIND[2])
        kind = ck
    if any(w in (title + " " + text) for w in EXTRA_WORDS):
        score += 2
    if "마감" in title[:6]:  # '[마감] …' 은 이미 끝난 공고
        score -= 2
    return kind, label, score


def tips(text, kind):
    out = []
    if "소아암" in text or "희귀혈액" in text:
        out.append("소아암·희귀혈액질환 진단을 받은 아이가 대상입니다. BWS 아이가 윌름스 종양·간모세포종 등을 진단받았다면 해당될 수 있어요.")
    if "진단서" in text:
        out.append("진단서(최초 진단일 표시)가 필요합니다. 미리 발급받아 두세요.")
    if "상시" in text:
        out.append("연중 상시 접수입니다. 진단 후 기간 제한(예: 1년 이내)이 있는지 확인하세요.")
    if "경인" in text:
        out.append("경기·인천 거주자는 경인지회로 신청하는 경우가 있습니다.")
    return out + kord.tips(text, kind)


def title_deadline(title, posted):
    """'[~12/13] …' 처럼 제목에 적힌 마감일 → YYYY-MM-DD"""
    m = re.search(r"~\s*(\d{1,2})\s*[/.]\s*(\d{1,2})", title)
    if not m or not posted:
        return ""
    y, mo, d = int(posted[:4]), int(m.group(1)), int(m.group(2))
    if mo < int(posted[5:7]):  # 12월 글에 '~1/10' 이면 다음 해
        y += 1
    try:
        return f"{y:04d}-{mo:02d}-{d:02d}" if 1 <= mo <= 12 and 1 <= d <= 31 else ""
    except ValueError:
        return ""


def build(row, detail_page):
    lines, files = parse_detail(detail_page)
    text = " ".join(lines)
    kind, label, score = classify(row, text)
    fields = kord.extract_fields(lines)
    name = re.sub(r"^\s*\[[^\]]*\]\s*", "", row["title"])
    return {
        "id": f"soaam:{row['idx']}",
        "source": SOURCE,
        "source_key": "soaam",
        "board": "notice",
        "board_name": "공지사항",
        "title": row["title"],
        "headline": name,
        "lead": f"{SOURCE}가 「{name}」 {kord.LEAD[kind]}.",
        "kind": kind,
        "kind_label": label,
        "score": score,
        "hot": score >= 5,
        "date": row["date"],
        "deadline": kord.deadline_of(fields) or title_deadline(row["title"], row["date"]),
        "fields": fields,
        "tips": tips(text, kind),
        "files": files,
        "url": f"{BOARD_URL}?bmode=view&idx={row['idx']}",
        "tags": [kind],
        "slug": f"soaam-{row['idx']}",
    }


def collect(fetch, known_ids=(), max_new=15, since="2026-01-01"):
    out, errors = [], []
    try:
        page = fetch(BOARD_URL).decode("utf-8", "replace")
        rows = parse_list(page)
    except Exception as e:
        return [], [f"{SOURCE}: {e}"]
    print(f"{SOURCE} 목록 {len(rows)}건")
    if not rows:  # 사이트 모양이 바뀌었을 때 알아챌 수 있게
        return [], [f"{SOURCE}: 목록을 읽지 못함 (페이지 {len(page)}자, li_body {page.count('li_body')}개, idx= {page.count('idx=')}개): "
                    + re.sub(r"\s+", " ", page[page.find("li_body"):page.find("li_body") + 1200])]
    for r in rows:
        rid = f"soaam:{r['idx']}"
        if (rid in known_ids or any(w in r["title"] for w in EXCLUDE) or r["category"] in SKIP_CATEGORIES
                or (r["date"] and r["date"] < since)):
            continue
        if len(out) >= max_new:
            break
        try:
            page = fetch(f"{BOARD_URL}?bmode=view&idx={r['idx']}").decode("utf-8", "replace")
            if not parse_detail(page)[0]:  # 본문을 못 찾으면 저장하지 않고 다음 날 다시 시도
                errors.append(f"{SOURCE} {r['idx']}: 본문을 찾지 못함 (페이지 {len(page)}자)")
                continue
            item = build(r, page)
        except Exception as e:
            errors.append(f"{SOURCE} {r['idx']}: {e}")
            continue
        if item["score"] >= MIN_SCORE:
            out.append(item)
    return out, errors
