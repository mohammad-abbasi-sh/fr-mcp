# fr-mcp 📰

mcp-name: io.github.mohammad-abbasi-sh/fr-mcp

Inoffizieller **schreibgeschützter** MCP-Server für **[fr.de](https://www.fr.de)** (Frankfurter Rundschau) — die Frankfurter überregionale Tageszeitung (Ippen-Gruppe), gegründet 1945 — über die offiziellen RSS-Feeds (kein Schlüssel, kein Login) und Artikelseiten, deren Volltext aus den serverseitig gerenderten `<article>`-Absätzen stammt. Neueste Meldungen, Nachrichten nach Rubrik, Stichwortsuche, Nachrichten nach Autor, das Rubrikenverzeichnis und Artikeltexte. Kein Schlüssel, kein Login.

> Gebaut von Mohammad Abbasi im Rahmen der „Germany MCP factory". Nicht mit fr.de verbunden.

## Für KI-Agenten

In die MCP-Client-Konfiguration eintragen (stdio):

```json
{
  "mcpServers": {
    "fr": {
      "command": "uvx",
      "args": ["fr-mcp==0.1.0"]
    }
  }
}
```

Oder lokal starten: `python -m fr_mcp.server` (benötigt `mcp<2`, `httpx`).

## Tools

| Tool | Beschreibung |
|------|-------------|
| `fr_latest` | Neueste fr.de-Meldungen (der offizielle Haupt-RSS-Feed, 40 Einträge), neueste zuerst — `limit` 1..40. Jeder Eintrag hat einen Titel, einen Artikel-Link, einen Teaser, die Rubrik (aus dem Linkpfad), den Autor (dc:creator — bei etwa der Hälfte der Einträge leer), eine Bild-URL (media:thumbnail, 1200x675) und die Veröffentlichungszeit |
| `fr_section` | Neueste fr.de-Meldungen aus einer Rubrik (der offizielle Rubriken-RSS-Feed, 40 Einträge) — `section`: `politik`, `wirtschaft`, `sport`, `kultur`, `hessen`, `frankfurt`, `verbraucher`, `wissen`, `panorama`, `ratgeber`, `meinung` oder `eintracht-frankfurt`; `limit` 1..40 |
| `fr_search_news` | fr.de-Meldungen nach Stichwort suchen (Titel + Teaser + Rubrik + Autor) im offiziellen Hauptfeed und den zwölf Rubriken-Feeds — `query` (z. B. „Eintracht" oder „Frankfurt"), `limit` 1..40. Neueste zuerst, nach Link dedupliziert |
| `fr_by_author` | Neueste fr.de-Meldungen eines Autors (das dc:creator-Feld der Feeds) im Haupt- und den Rubriken-Feeds — `author` (z. B. „Sabrina Mehler", Teilstring, Groß-/Kleinschreibung egal), `limit` 1..40. Etwa die Hälfte der Feed-Einträge hat keinen Autor und wird nie gefunden |
| `fr_sections` | Die fr.de-Rubriken mit ihren offiziellen RSS-Feed-URLs — politik, wirtschaft, sport, kultur, hessen, frankfurt, verbraucher, wissen, panorama, ratgeber, meinung, eintracht-frankfurt |
| `fr_get_article` | Volltext einer fr.de-Artikelseite (die serverseitig gerenderten `<article>`-Absätze) — `url`: eine fr.de-Artikel-URL (/politik/<slug>-zr-<id>.html). Gibt Titel, Veröffentlichungszeit, Autor (bei Agenturmeldungen ohne Byline „"), Rubrik, Artikeltext und Wortzahl zurück. Eine Bezahlseite gibt, falls sie vorkommt, `paywalled: true` mit nur dem Teaser zurück. Feed-URLs, die Startseite und externe Links werden abgelehnt |
| `fr_health` | Erreichbarkeitsprüfung (ok / blocked / error) — eine höfliche Anfrage |

Beispielausgabe (`fr_latest`, `limit` 1):

```json
{"feed_title": "Frankfurter Rundschau - Startseite", "total_results": 40, "count": 1,
 "items": [
  {"title": "Nach Tegut-Verkauf an Edeka: Bio-Bäckerei Herzberger in Fulda wechselt erneut den Besitzer",
   "link": "https://www.fr.de/hessen/bio-baeckerei-herzberger-in-fulda-wechselt-erneut-den-besitzer-zr-94620507.html",
   "description": "Nach dem Tegut-Verkauf an Edeka hat die Bio-Bäckerei Herzberger in Fulda erneut einen neuen Eigentümer. Am Standort arbeiten rund 120 Menschen.",
   "published": "2026-12-03T10:18:15+00:00",
   "section": "hessen", "author": "",
   "image_url": "https://www.fr.de/assets/images/44/620/44620914-baeckerei-eef.jpg"},
  ...]}
```

Hinweise:
- Der Server liest die offiziellen **RSS-Feeds** — Hauptfeed `https://www.fr.de/rssfeed.rdf` (40 Einträge, live verifiziert 2026-12-03) und die zwölf Rubriken-Feeds `https://www.fr.de/<section>/rssfeed.rdf` (je 40 Einträge: politik, wirtschaft, sport, kultur, hessen, frankfurt, verbraucher, wissen, panorama, ratgeber, meinung, eintracht-frankfurt — alle live verifiziert 2026-12-03; die Rubriken-Feeds enthalten eigene Meldungen, der Hauptfeed überschneidet sich mit jedem nur um 0–12 Einträge).
- **Feed-Einträge haben Autor und Bild, aber keine Kategorie** — die Rubrik wird aus dem Linkpfad abgeleitet (/politik/, /sport/fussball/, …). 17 von 40 Hauptfeed-Einträgen haben einen `dc:creator`-Autor; alle 40 haben ein `media:thumbnail`-Bild (1200x675). Alle 40 geprüften Feed-Links liegen auf fr.de — keine externen Links gesehen, die Prüfung bleibt trotzdem bestehen.
- **Artikeltext, ehrlich:** fr.de-Seiten haben **kein JSON-LD-articleBody** (0 Blöcke auf allen vier geprüften Seiten) — der Text wird aus den `<article>`-Absätzen gelesen. Drei führende Absätze sind Chrome, kein Text, und werden herausgefiltert: die „Stand: …"-Datumszeile (wird als Veröffentlichungszeit übernommen), die „Von: …"-Byline (wird als Autor übernommen — auf allen vier geprüften Seiten vorhanden) und ein „KommentareDruckenTeilen(function(a,b)…"-JavaScript-Blob des Teilen-Widgets (800–1.000 Zeichen). Ein Newsletter-Werbeabsatz („Unser Newsletter versorgt Sie jeden Abend …"), der auf manchen Seiten innerhalb von `<article>` steht, wird ebenfalls herausgefiltert. Geprüft: ein Politik-Artikel 7 Absätze / 414 Wörter, ein Sport-Artikel 7 Absätze / 306 Wörter, ein Meinung-Artikel 9 Absätze / 547 Wörter, eine kurze Hessen-Meldung 3 Absätze / 99 Wörter.
- **Paywall (defensiv, unverifiziert):** Die Seiten tragen ein explizites dataLayer-Kennzeichen `de.ippen-digital.story.isPaywallContent` (auf allen vier geprüften Artikeln false) und kein „FR+"-Marker erschien auf einer von ihnen; die Feeds haben kein Premium-Kennzeichen — kein Bezahlartikel konnte geprüft werden. Der Paywall-Zweig (isPaywallContent=true + leerer Text → `paywalled: true` + Teaser) ist implementiert und mit einem synthetischen Fixture getestet; eine Seite ohne verwertbaren Text und ohne Marker wirft einen Fehler, statt eine Paywall zu behaupten.
- **Fallback-Feeds sind keine Rubriken:** /deutschland/, /welt/, /leben/, /auto/, /digital/, /stars/, /promi/, /blickpunkt/, /geld/, /finanzen/, /karriere/, /gesundheit/ und /reise/ geben alle HTTP 200 zurück, liefern aber wortwörtlich den Hauptfeed (40/40 Überschneidung, Kanal-Titel „Startseite") — sie werden nicht als Rubriken angeboten.
- **Keine Videoseiten:** In keinem Feed wurden Videolinks gefunden (alle 40 Hauptfeed-Links enden auf `.html`) — es gibt keinen Video-Zweig.
- Daten: die öffentlichen RSS-Feeds und Artikelseiten von fr.de — kein Schlüssel, kein Login, nur lesend.

## Entwicklung

```bash
python3 -m venv .venv && .venv/bin/pip install "mcp<2" httpx pytest
.venv/bin/pip install -e .
.venv/bin/python -m pytest tests/ -q
```

- `tests/test_domain.py` — offline, parst die echten aufgezeichneten Feeds (Hauptfeed 40 Einträge, Politik 40) plus vier echte Artikelseiten (Hessen, Politik, Sport, Meinung) und ein synthetisches Paywall-Fixture
- `tests/test_live.py` — vorsichtige Live-Anfragen an fr.de

Tests: 35/35 grün (27 offline + 8 live, 2026-12-03).

## Lizenz

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — kostenlos für persönliche und nicht-kommerzielle Nutzung; kommerzielle Nutzung braucht eine separate Lizenz (siehe LICENSE).

---

Gebaut von [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
