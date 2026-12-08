"""PubMed 논문과 Google 뉴스 RSS를 모아 data/*.json 으로 저장합니다. 표준 라이브러리만 사용."""
import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
NOW = datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")
UA = {"User-Agent": "bws-hub-collector/1.0"}
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
PUBMED_QUERY = ('("Beckwith-Wiedemann syndrome"[tiab]) OR ("11p15"[tiab] AND methylation[tiab]) '
                'OR ("epigenome editing"[tiab] AND imprinting[tiab])')
NEWS_QUERIES = ["벡위드 비데만 증후군", "Beckwith-Wiedemann syndrome", "epigenome editing imprinting"]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def pubmed(n=30):
    q = urllib.parse.urlencode({"db": "pubmed", "term": PUBMED_QUERY, "retmax": n, "sort": "pub_date", "retmode": "json"})
    ids = json.loads(get(EUTILS + "esearch.fcgi?" + q))["esearchresult"]["idlist"]
    if not ids:
        return []
    s = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids), "retmode": "json"})
    res = json.loads(get(EUTILS + "esummary.fcgi?" + s))["result"]
    return [{"pmid": i, "title": res[i].get("title", ""), "journal": res[i].get("source", ""),
             "date": res[i].get("pubdate", "")} for i in ids if i in res]


def news():
    items, seen = [], set()
    for q in NEWS_QUERIES:
        ko = any("가" <= c <= "힣" for c in q)
        params = {"q": q, "hl": "ko" if ko else "en", "gl": "KR" if ko else "US", "ceid": "KR:ko" if ko else "US:en"}
        try:
            root = ET.fromstring(get("https://news.google.com/rss/search?" + urllib.parse.urlencode(params)))
        except Exception as e:
            print("news fail", q, e)
            continue
        for it in root.iter("item"):
            t = it.findtext("title", "")
            if t in seen:
                continue
            seen.add(t)
            items.append({"title": t, "link": it.findtext("link", ""), "date": it.findtext("pubDate", "")[:16]})
    return items[:30]


def save(path, items):
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"updated": NOW, "items": items}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    for path, fn in (("data/papers.json", pubmed), ("data/news.json", news)):
        try:
            save(path, fn())
        except Exception as e:  # 한쪽이 실패해도 기존 파일은 그대로 둡니다
            print("fail", path, e)
    print("done", NOW)
