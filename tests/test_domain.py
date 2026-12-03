"""Offline tests — parse the recorded fr.de fixtures only,
no network.

Run:  pytest tests/test_domain.py -v
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from fr_mcp import domain as dom

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"


def _read(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


class TestParseRss(unittest.TestCase):
    def setUp(self):
        self.feed = dom.parse_rss(_read("feed.xml"))
        self.items = self.feed["items"]

    def test_feed_shape(self):
        # 40 items in the XML; the channel <link> is not an item.
        self.assertEqual(self.feed["count"], 40)
        self.assertEqual(len(self.items), 40)
        self.assertEqual(
            self.feed["feed_title"], "Frankfurter Rundschau - Startseite"
        )

    def test_first_item_fields(self):
        first = self.items[0]
        self.assertEqual(
            first["title"],
            "Nach Tegut-Verkauf an Edeka: Bio-Bäckerei Herzberger "
            "in Fulda wechselt erneut den Besitzer",
        )
        self.assertEqual(
            first["link"],
            "https://www.fr.de/hessen/bio-baeckerei-herzberger-"
            "in-fulda-wechselt-erneut-den-besitzer-zr-94620507.html",
        )
        self.assertEqual(
            first["description"],
            "Nach dem Tegut-Verkauf an Edeka hat die Bio-Bäckerei "
            "Herzberger in Fulda erneut einen neuen Eigentümer. "
            "Am Standort arbeiten rund 120 Menschen.",
        )
        self.assertEqual(first["published"], "2026-12-03T10:18:15+00:00")
        self.assertEqual(first["section"], "hessen")
        # The feed omits dc:creator on this item even though the
        # article page carries a "Von:" byline.
        self.assertEqual(first["author"], "")
        self.assertEqual(
            first["image_url"],
            "https://www.fr.de/assets/images/44/620/"
            "44620914-baeckerei-eef.jpg",
        )

    def test_authors_and_images(self):
        # 17 of 40 items carry a dc:creator; all 40 carry a
        # media:thumbnail image.
        self.assertEqual(
            sum(1 for i in self.items if i["author"]), 17
        )
        self.assertEqual(
            sum(1 for i in self.items if i["image_url"]), 40
        )

    def test_descriptions_never_empty(self):
        self.assertTrue(all(i["description"] for i in self.items))

    def test_section_from_link_path(self):
        counts = {}
        for i in self.items:
            counts[i["section"]] = counts.get(i["section"], 0) + 1
        self.assertEqual(counts.get("politik"), 12)
        self.assertEqual(counts.get("ratgeber"), 9)
        self.assertEqual(counts.get("verbraucher"), 5)
        self.assertEqual(counts.get("sport"), 3)
        self.assertEqual(counts.get("wirtschaft"), 3)
        self.assertEqual(counts.get("panorama"), 3)
        self.assertEqual(counts.get("hessen"), 2)
        self.assertEqual(counts.get("wissen"), 2)
        self.assertEqual(counts.get("eintracht-frankfurt"), 1)

    def test_no_offsite_links(self):
        self.assertTrue(all(
            i["link"].startswith("https://www.fr.de/")
            for i in self.items
        ))

    def test_no_query_params_in_links(self):
        self.assertTrue(all("?" not in i["link"] for i in self.items))

    def test_dedupe_sort_newest_first(self):
        merged = dom.dedupe_sort(self.items * 2)
        self.assertEqual(len(merged), 40)
        pubs = [i["published"] for i in merged]
        self.assertEqual(pubs, sorted(pubs, reverse=True))

    def test_invalid_xml(self):
        with self.assertRaises(ValueError):
            dom.parse_rss("<not xml")


class TestSectionFeeds(unittest.TestCase):
    def test_politik_feed(self):
        feed = dom.parse_rss(_read("feed-politik.xml"))
        self.assertEqual(feed["count"], 40)
        self.assertEqual(feed["feed_title"], "Frankfurter Rundschau - Politik")
        self.assertTrue(all(i["section"] == "politik" for i in feed["items"]))


class TestValidation(unittest.TestCase):
    def test_validate_limit(self):
        self.assertEqual(dom.validate_limit(10), 10)
        self.assertEqual(dom.validate_limit(40), 40)
        with self.assertRaises(ValueError):
            dom.validate_limit(0)
        with self.assertRaises(ValueError):
            dom.validate_limit(41)

    def test_validate_section(self):
        self.assertEqual(dom.validate_section("Politik"), "politik")
        self.assertEqual(dom.validate_section("MEINUNG"), "meinung")
        self.assertEqual(
            dom.validate_section("eintracht-frankfurt"),
            "eintracht-frankfurt",
        )
        with self.assertRaises(ValueError):
            dom.validate_section("hamburg")
        # Fallback feeds are NOT sections: they serve the main
        # feed verbatim (verified live 2026-12-03).
        with self.assertRaises(ValueError):
            dom.validate_section("deutschland")
        with self.assertRaises(ValueError):
            dom.validate_section("welt")


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.items = dom.parse_rss(_read("feed.xml"))["items"]

    def test_search_title(self):
        found = dom.search_items(self.items, "Ukraine")
        self.assertEqual(len(found), 1)
        self.assertTrue(all(
            "ukraine" in (i["title"] + i["description"]).casefold()
            for i in found
        ))

    def test_search_section(self):
        found = dom.search_items(self.items, "politik")
        self.assertEqual(len(found), 12)

    def test_search_author(self):
        found = dom.search_items(self.items, "Akkoyun")
        self.assertEqual(len(found), 1)

    def test_search_empty_query(self):
        with self.assertRaises(ValueError):
            dom.search_items(self.items, "  ")


class TestFilterByAuthor(unittest.TestCase):
    def setUp(self):
        self.items = dom.parse_rss(_read("feed.xml"))["items"]

    def test_by_author(self):
        found = dom.filter_by_author(self.items, "Akkoyun")
        self.assertEqual(len(found), 1)
        self.assertTrue(all(
            "akkoyun" in i["author"].casefold() for i in found
        ))

    def test_by_author_case_insensitive(self):
        found = dom.filter_by_author(self.items, "adrian rehling")
        self.assertEqual(len(found), 3)

    def test_by_author_no_match(self):
        self.assertEqual(dom.filter_by_author(self.items, "Niemand"), [])

    def test_by_author_empty(self):
        with self.assertRaises(ValueError):
            dom.filter_by_author(self.items, "  ")


class TestSectionsDirectory(unittest.TestCase):
    def test_directory(self):
        entries = dom.sections_directory()
        self.assertEqual(len(entries), 12)
        slugs = [e["slug"] for e in entries]
        self.assertEqual(
            slugs,
            ["politik", "wirtschaft", "sport", "kultur", "hessen",
             "frankfurt", "verbraucher", "wissen", "panorama",
             "ratgeber", "meinung", "eintracht-frankfurt"],
        )
        self.assertTrue(all(
            e["feed"].startswith("https://www.fr.de/")
            and e["feed"].endswith("/rssfeed.rdf")
            for e in entries
        ))


class TestParseArticle(unittest.TestCase):
    def test_hessen_short_piece(self):
        # A genuinely short piece: 3 body paragraphs / 99 words.
        # The JS blob and the Stand date line are filtered out.
        art = dom.parse_article(
            _read("article-hessen.html"),
            "https://www.fr.de/hessen/bio-baeckerei-herzberger-"
            "in-fulda-wechselt-erneut-den-besitzer-zr-94620507.html",
        )
        self.assertEqual(
            art["title"],
            "Nach Tegut-Verkauf an Edeka: Bio-Bäckerei Herzberger "
            "in Fulda wechselt erneut den Besitzer",
        )
        self.assertEqual(art["word_count"], 99)
        self.assertEqual(art["body"].count("\n\n") + 1, 3)
        self.assertTrue(art["body"].startswith(
            "Nach dem Tegut-Verkauf an Edeka hat die Bio-Bäckerei "
            "Herzberger in Fulda erneut einen neuen Eigentümer."
        ))
        self.assertNotIn("KommentareDruckenTeilen", art["body"])
        self.assertNotIn("function(a,b)", art["body"])
        self.assertNotIn("Stand:", art["body"])
        self.assertIn("Salzer Family Group", art["body"])
        self.assertEqual(art["author"], "Sabrina Mehler")
        self.assertEqual(art["kind"], "article")
        self.assertFalse(art["teaser_only"])
        self.assertFalse(art["paywalled"])
        self.assertEqual(art["published"], "2026-12-03T10:18:00+00:00")
        self.assertEqual(art["section"], "hessen")

    def test_politik_with_byline(self):
        # The newsletter promo paragraph inside <article> is
        # filtered out; the Stand line becomes the publish time.
        art = dom.parse_article(
            _read("article-politik.html"),
            "https://www.fr.de/politik/ukraine-lage-"
            "drohneneinschlag-in-kiew-botschafter-einbestellt-"
            "zr-94620459.html",
        )
        self.assertEqual(
            art["title"],
            "Ukraine-Überblick: Tödlicher Drohneneinschlag in "
            "Kiew – Berlin bestellt Botschafter ein",
        )
        self.assertEqual(art["word_count"], 414)
        self.assertEqual(art["body"].count("\n\n") + 1, 7)
        self.assertTrue(art["body"].startswith(
            "Bei einem russischen Drohnenangriff auf ein Kiewer "
            "Einkaufszentrum sterben vier Menschen."
        ))
        self.assertNotIn("KommentareDruckenTeilen", art["body"])
        self.assertNotIn("Unser Newsletter", art["body"])
        self.assertEqual(art["author"], "Nail Akkoyun")
        self.assertEqual(art["kind"], "article")
        self.assertFalse(art["teaser_only"])
        self.assertFalse(art["paywalled"])
        self.assertEqual(art["published"], "2026-12-03T10:01:00+00:00")
        self.assertEqual(art["section"], "politik")

    def test_sport_nested_path(self):
        # Section comes from the FIRST path segment even on
        # nested article URLs (/sport/fussball/...).
        art = dom.parse_article(
            _read("article-sport.html"),
            "https://www.fr.de/sport/fussball/fortuna-koeln-"
            "gegen-hansa-rostock-live-im-tv-und-stream-hier-"
            "sehen-sie-die-liga-94620458.html",
        )
        self.assertEqual(art["word_count"], 306)
        self.assertEqual(art["body"].count("\n\n") + 1, 7)
        self.assertEqual(art["author"], "Adrian Rehling")
        self.assertEqual(art["published"], "2026-12-03T10:02:00+00:00")
        self.assertEqual(art["section"], "sport")
        self.assertFalse(art["paywalled"])

    def test_meinung_with_byline(self):
        art = dom.parse_article(
            _read("article-meinung.html"),
            "https://www.fr.de/meinung/kommentare/ezb-praesident-"
            "de-cos-erbt-frankreich-als-groessten-problemfall-"
            "der-eurozone-94620178.html",
        )
        self.assertEqual(
            art["title"],
            "EZB-Präsident de Cos erbt Frankreich als größten "
            "Problemfall der Eurozone",
        )
        self.assertEqual(art["word_count"], 547)
        self.assertEqual(art["body"].count("\n\n") + 1, 9)
        self.assertEqual(art["author"], "Stefan Winter")
        self.assertEqual(art["published"], "2026-12-03T08:32:00+00:00")
        self.assertEqual(art["section"], "meinung")
        self.assertFalse(art["paywalled"])

    def test_paywalled_synthetic(self):
        # Defensive branch: the dataLayer isPaywallContent flag
        # + empty body -> paywalled, teaser from the meta
        # description, never fabricated text.
        html = (
            "<html><head><title>Test | fr.de</title>"
            '<meta name="description" content="Teaser text here.">'
            "</head><body>"
            "<script>dataLayer.push("
            '[{"de.ippen-digital.story.isPaywallContent":true}]);'
            "</script>"
            "<article>"
            "<p>Stand: 03.12.2026, 11:18 Uhr</p>"
            "</article></body></html>"
        )
        art = dom.parse_article(html, "https://www.fr.de/welt/x.html")
        self.assertTrue(art["paywalled"])
        self.assertTrue(art["teaser_only"])
        self.assertEqual(art["body"], "")
        self.assertEqual(art["description"], "Teaser text here.")
        self.assertEqual(art["word_count"], 0)

    def test_no_body_no_marker_raises(self):
        with self.assertRaises(ValueError):
            dom.parse_article("<html><body>nothing here</body></html>")


if __name__ == "__main__":
    unittest.main()
