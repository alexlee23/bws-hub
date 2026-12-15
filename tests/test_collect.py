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
    if "childhoodcancer.or.kr" in url:
        name = "soaam_detail.html" if "idx=" in url else "soaam_list.html"
    elif "kord.or.kr" in url:
        # 공지사항 목록만 샘플이 있고, 다른 게시판은 빈 목록. 본문은 모두 같은 샘플을 쓴다.
        if "wr_id=" in url:
            name = "kord_detail.html"
        elif "bo_table=0601" in url:
            name = "kord_list.html"
        else:
            return b"<html></html>"
    elif "/esearch.fcgi" in url:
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
             mock.patch.object(collect, "ROOT", os.path.dirname(d)), \
             mock.patch.object(collect.time, "sleep", lambda s: None):
            collect.main()
        with open(os.path.join(d, "papers.json"), encoding="utf-8") as f:
            papers = json.load(f)
        with open(os.path.join(d, "news.json"), encoding="utf-8") as f:
            news = json.load(f)
        return papers, news

    def test_collect_and_dedupe(self):
        with tempfile.TemporaryDirectory() as root:
            d = os.path.join(root, "data")
            os.makedirs(d)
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


    def test_kord_support_posts(self):
        with tempfile.TemporaryDirectory() as root:
            d = os.path.join(root, "data")
            os.makedirs(d)
            self.run_once(d)
            with open(os.path.join(d, "support.json"), encoding="utf-8") as f:
                sup = json.load(f)
            ids = [x["id"] for x in sup["items"]]
            # 운영 공지(기부금 영수증, 선거 등)는 빠지고 지원·행사 공고는 들어간다
            self.assertNotIn("kord:0601:1718", ids)
            self.assertNotIn("kord:0601:1663", ids)
            self.assertIn("kord:0601:1721", ids)
            it = next(x for x in sup["items"] if x["id"] == "kord:0601:1722")
            self.assertEqual(it["deadline"], "2026-12-04")
            self.assertIn("대상", it["fields"])
            self.assertTrue(it["url"].startswith("https://www.kord.or.kr/"))
            self.assertTrue(it["tips"])
            self.assertEqual(it["slug"], "0601-1722")
            # 두 번째 실행: 이미 있는 글은 다시 받지 않는다
            calls = []
            def counting(url, tries=3):
                calls.append(url)
                return fake_fetch(url)
            with mock.patch.object(collect, "fetch", counting), \
                 mock.patch.object(collect, "DATA", d), \
                 mock.patch.object(collect, "ROOT", root), \
                 mock.patch.object(collect.time, "sleep", lambda s: None):
                collect.main()
            self.assertFalse([u for u in calls if "kord" in u and "wr_id=" in u])

    def test_soaam_support(self):
        with tempfile.TemporaryDirectory() as root:
            d = os.path.join(root, "data")
            os.makedirs(d)
            self.run_once(d)
            with open(os.path.join(d, "support.json"), encoding="utf-8") as f:
                items = {x["id"]: x for x in json.load(f)["items"]}
            kit = items["soaam:148714939"]  # 입원키트 (상시)
            self.assertEqual(kit["kind"], "apply")
            self.assertEqual(kit["source"], "한국백혈병소아암협회")
            self.assertIn("최근 1년 이내", kit["fields"]["대상"])  # 두 줄로 나뉜 값 이어 붙이기
            self.assertEqual(kit["slug"], "soaam-148714939")
            self.assertTrue(kit["url"].startswith("https://childhoodcancer.or.kr/notice/"))
            self.assertTrue(any("신청하기" == f["name"] for f in kit["files"]))
            # 운영 공지·지원 내역·학생 실습 모집은 빠진다
            for skip in ("soaam:177026761", "soaam:175986480", "soaam:175690318"):
                self.assertNotIn(skip, items)

    def test_soaam_title_deadline(self):
        import soaam
        self.assertEqual(soaam.title_deadline("[~12/13] 월간캔서캔", "2026-12-03"), "2026-12-13")
        self.assertEqual(soaam.title_deadline("[~1/10] 겨울 캠프", "2026-12-20"), "2027-01-10")
        self.assertEqual(soaam.title_deadline("입원키트 (상시)", "2026-01-28"), "")

    def test_kord_classify(self):
        import kord
        self.assertTrue(kord.excluded("2026년 기부금 영수증 발급 안내"))
        self.assertEqual(kord.classify("[신청 안내] 의료비 지원사업")[0], "apply")
        self.assertEqual(kord.classify("[선정결과 안내] 글램핑 프로그램")[0], "result")
        self.assertGreaterEqual(kord.classify("벡위드-비데만 증후군 가족 캠프 모집")[2], 10)


if __name__ == "__main__":
    unittest.main()
