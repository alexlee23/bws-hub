"""BWS 연구 소식 자동 수집기 (표준 라이브러리만 사용).

PubMed E-utilities와 Google 뉴스 RSS에서 새 항목을 가져와
data/papers.json, data/news.json 에 누적 저장한다. 이미 있는 항목은 건너뛴다.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import kord
import soaam

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
UA = "bws-research-collector/1.0"

# 주제별 검색어. 사이트에서 tag 로 필터링할 수 있다.
PUBMED_TOPICS = {
    "bws": '"Beckwith-Wiedemann Syndrome"[MeSH] OR "Beckwith-Wiedemann"[tiab]',
    "11p15": '("11p15"[tiab] OR "11p15.5"[tiab]) AND (methylation[tiab] OR imprinting[tiab])',
    "epigenome-editing": '("epigenome editing"[tiab] OR "epigenetic editing"[tiab] OR dCas9-DNMT3A[tiab] OR dCas9-TET1[tiab]) AND (imprinting[tiab] OR imprinted[tiab] OR methylation[tiab])',
}
NEWS_TOPICS = {
    "bws": ('"Beckwith-Wiedemann"', "en"),
    "bws-ko": ('벡위드 비데만 OR 베크위드-비데만', "ko"),
    "11p15": ('"11p15" methylation', "en"),
    "epigenome-editing": ('"epigenome editing" OR "epigenetic editing"', "en"),
}
PUBMED_DAYS = int(os.environ.get("PUBMED_DAYS", "30"))   # 최근 N일 발표분
PUBMED_MAX = int(os.environ.get("PUBMED_MAX", "50"))     # 주제당 최대 건수
NCBI_API_KEY = os.environ.get("NCBI_API_KEY", "")        # 있으면 속도 제한 완화
KEEP_MAX = 2000                                           # 파일당 최대 보관 개수
# 구글 뉴스는 엉뚱한 기사(부고, 잡지 등)가 섞이므로 제목에 이 단어가 있을 때만 남긴다
NEWS_KEYWORDS = ("beckwith", "wiedemann", "비데만", "11p15", "epigen", "imprint",
                 "methylation", "후성유전", "메틸화", "각인", "희귀질환", "rare disease")


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as e:  # 네트워크 오류는 재시도
            if i == tries - 1:
                raise
            print(f"  재시도 {i + 1}: {e}", file=sys.stderr)
            time.sleep(3 * (i + 1))


def eutils(name, **params):
    params.update(tool="bws-research-collector")
    if NCBI_API_KEY:
        params["api_key"] = NCBI_API_KEY
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/{name}.fcgi?" + urllib.parse.urlencode(params)
    time.sleep(0.4)  # 키 없을 때 초당 3회 제한
    return fetch(url)


def text(el, path, default=""):
    found = el.find(path)
    return "".join(found.itertext()).strip() if found is not None else default


def pubmed(tag, term):
    ids = json.loads(eutils("esearch", db="pubmed", term=term, retmode="json",
                            retmax=PUBMED_MAX, sort="pub_date",
                            datetype="edat", reldate=PUBMED_DAYS))["esearchresult"]["idlist"]
    if not ids:
        return []
    root = ET.fromstring(eutils("efetch", db="pubmed", id=",".join(ids), retmode="xml"))
    out = []
    for art in root.findall("PubmedArticle"):
        pmid = text(art, ".//MedlineCitation/PMID")
        a = art.find(".//Article")
        authors = []
        for au in a.findall(".//AuthorList/Author"):
            name = " ".join(x for x in (text(au, "LastName"), text(au, "Initials")) if x) or text(au, "CollectiveName")
            if name:
                authors.append(name)
        affs = {text(x, ".") for x in a.findall(".//AffiliationInfo/Affiliation")}
        abstract = "\n".join(
            (f"{p.get('Label')}: " if p.get("Label") else "") + "".join(p.itertext()).strip()
            for p in a.findall(".//Abstract/AbstractText"))
        pd = a.find(".//Journal/JournalIssue/PubDate")
        pubdate = " ".join(x for x in (text(pd, "Year") or text(pd, "MedlineDate"), text(pd, "Month"), text(pd, "Day")) if x) if pd is not None else ""
        doi = next((text(x, ".") for x in art.findall(".//ArticleIdList/ArticleId") if x.get("IdType") == "doi"), "")
        out.append({
            "id": f"pmid:{pmid}",
            "pmid": pmid,
            "title": text(a, "ArticleTitle"),
            "journal": text(a, ".//Journal/Title"),
            "pubdate": pubdate,
            "date": pubdate,  # 사이트 화면용
            "authors": authors[:10] + (["et al."] if len(authors) > 10 else []),
            "korea": any("korea" in s.lower() for s in affs),  # 국내 연구진 표시
            "abstract": abstract,
            "doi": doi,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            "tags": [tag],
        })
    return out


def google_news(tag, query, lang):
    hl, gl, ceid = ("ko", "KR", "KR:ko") if lang == "ko" else ("en-US", "US", "US:en")
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": f"{query} when:30d", "hl": hl, "gl": gl, "ceid": ceid})
    root = ET.fromstring(fetch(url))
    out = []
    for it in root.findall("./channel/item"):
        link = text(it, "link")
        if not any(k in text(it, "title").lower() for k in NEWS_KEYWORDS):
            continue
        try:
            published = parsedate_to_datetime(text(it, "pubDate")).astimezone(timezone.utc).isoformat()
        except Exception:
            published = ""
        out.append({
            "id": "news:" + (text(it, "guid") or link),
            "title": text(it, "title"),
            "source": text(it, "source"),
            "published": published,
            "lang": lang,
            "url": link,
            "link": link,  # 사이트 화면용
            "date": published[:10],
            "tags": [tag],
        })
    return out


def merge(path, new_items, sort_key):
    old = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            old = json.load(f).get("items", [])
    by_id = {x["id"]: x for x in old}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    added = 0
    for item in new_items:
        cur = by_id.get(item["id"])
        if cur:  # 이미 있으면 태그만 합친다
            cur["tags"] = sorted(set(cur.get("tags", [])) | set(item["tags"]))
            continue
        item["collected"] = now
        by_id[item["id"]] = item
        added += 1
    items = sorted(by_id.values(), key=lambda x: (x.get(sort_key) or "", x["collected"]), reverse=True)[:KEEP_MAX]
    if added or not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"updated": now, "count": len(items), "items": items}, f, ensure_ascii=False, indent=1)
            f.write("\n")
    return added


def main():
    os.makedirs(DATA, exist_ok=True)
    papers, news, errors = [], [], []
    for tag, term in PUBMED_TOPICS.items():
        try:
            got = pubmed(tag, term)
            print(f"PubMed [{tag}] {len(got)}건")
            papers += got
        except Exception as e:
            errors.append(f"PubMed {tag}: {e}")
    for tag, (q, lang) in NEWS_TOPICS.items():
        try:
            got = google_news(tag, q, lang)
            print(f"뉴스 [{tag}] {len(got)}건")
            news += got
        except Exception as e:
            errors.append(f"뉴스 {tag}: {e}")
    # 환우 단체 지원·행사 공고 → 뉴스 게시글. 한국희귀·난치성질환연합회 (사이트 빌드 때 페이지가 만들어짐)
    support_path = os.path.join(DATA, "support.json")
    known = {x["id"] for x in kord.load(support_path)}
    support, kerr = kord.collect(fetch, known)
    errors += kerr
    # 한국백혈병소아암협회 (입원키트·치료비·가발·공연 초대 등)
    more, serr = soaam.collect(fetch, known)
    support += more
    errors += serr
    ns = merge(support_path, support, "date")
    # collected 를 정렬 보조키로 쓰므로 pubdate 는 문자열 그대로 둔다
    np = merge(os.path.join(DATA, "papers.json"), papers, "collected")
    nn = merge(os.path.join(DATA, "news.json"), news, "published")
    print(f"새 논문 {np}건, 새 뉴스 {nn}건, 새 지원·행사 소식 {ns}건")
    for e in errors:
        print("오류:", e, file=sys.stderr)
    # 전부 실패했을 때만 실패로 처리 (일부 실패는 다음 날 다시 시도)
    if errors and not papers and not news and not support:
        sys.exit(1)


if __name__ == "__main__":
    main()
