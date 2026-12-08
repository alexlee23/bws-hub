"""네트워크 없이 실제 응답 샘플(tests/fixtures)로 수집기를 검사한다.
실행: python -m unittest discover tests
"""
import json, os, sys, tempfile, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import collect  # noqa: E402

FX = os.path.join(HERE, "fixtures")


def fake_fetch(url, tries=3):
    if "/esearch.fcgi" in url:
        name = "esearch.json"
    elif "/efetch.fcgi" in url:
        name = "efetch.xml"
    else:
        name = "news.xml"
    with open(os.path.join(FX, name), "rb") as f:
        return f.read()


class CollectTest(unittest.TestCase):
    def run_once(self, d):
        with mock.patch.object(collect, "fetch", fake_fetch), \
             mock.patch.object(collect, "DATA", d), \
             mock.patch.object(collect.time, "sleep", lambda s: None):
            collect.main()
        with open(os.path.join(d, "papers.json"), encoding="utf-8") as f:
            papers = json.load(f)
        with open(os.path.join(d, "news.json"), encoding="utf-8") as f:
            news = json.load(f)
        return papers, news

    def test_collect_and_dedupe(self):
        with tempfile.TemporaryDirectory() as d:
            papers, news = self.run_once(d)
            self.assertGreater(papers["count"], 0)
            p = papers["items"][0]
            for k in ("pmid", "title", "journal", "url", "abstract", "authors", "korea"):
                self.assertIn(k, p)
            self.assertTrue(p["title"])
            # 같은 논문이 여러 주제에 걸리면 한 번만 저장하고 태그를 합친다
            self.assertEqual(len({x["id"] for x in papers["items"]}), papers["count"])
            self.assertEqual(sorted(p["tags"]), ["11p15", "bws", "epigenome-editing"])
            # 관련 없는 뉴스(제목에 키워드 없음)는 걸러지고, 관련 뉴스는 남는다
            titles = [x["title"] for x in news["items"]]
            self.assertTrue(all("Obituary" not in t for t in titles))
            self.assertTrue(any("Beckwith" in t for t in titles))
            # 두 번째 실행에서는 새 항목이 없어야 한다
            before = papers["count"]
            papers2, _ = self.run_once(d)
            self.assertEqual(papers2["count"], before)


if __name__ == "__main__":
    unittest.main()
