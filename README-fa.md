# fr-mcp 📰

mcp-name: io.github.mohammad-abbasi-sh/fr-mcp

سرور MCP **فقط‌خواندنی** و غیررسمی برای **[fr.de](https://www.fr.de)** (فرانکفورتر روندشاو) — روزنامهٔ سراسری فرانکفورت (گروه ایپن)، تأسیس ۱۹۴۵ — از طریق فیدهای رسمی RSS (بدون کلید، بدون ورود) و صفحات مقالات که متن کامل آن‌ها از پاراگراف‌های `<article>` رندرشده در سرور می‌آید. تازه‌ترین خبرها، خبرها بر اساس بخش، جست‌وجوی کلیدواژه، خبرها بر اساس نویسنده، فهرست بخش‌ها و متن کامل مقالات. بدون کلید، بدون ورود.

> ساختهٔ محمد عباسی در چارچوب «کارخانهٔ MCP آلمان». وابسته به fr.de نیست.

## برای ایجنت‌های هوش مصنوعی

به پیکربندی کلاینت MCP اضافه کنید (stdio):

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

یا اجرای محلی: `python -m fr_mcp.server` (نیازمند `mcp<2` و `httpx`).

## ابزارها

| ابزار | توضیح |
|------|-------|
| `fr_latest` | تازه‌ترین خبرهای fr.de (فید رسمی اصلی RSS، ۴۰ مورد)، جدیدترین اول — `limit` از ۱ تا ۴۰. هر مورد عنوان، لینک مقاله، تیزر، بخش (از مسیر لینک)، نویسنده (dc:creator — در حدود نیمی از موارد خالی است)، آدرس تصویر (media:thumbnail، ۱۲۰۰×۶۷۵) و زمان انتشار دارد |
| `fr_section` | تازه‌ترین خبرهای fr.de از یک بخش (فید رسمی RSS آن بخش، ۴۰ مورد) — `section`: `politik`، `wirtschaft`، `sport`، `kultur`، `hessen`، `frankfurt`، `verbraucher`، `wissen`، `panorama`، `ratgeber`، `meinung` یا `eintracht-frankfurt`؛ `limit` از ۱ تا ۴۰ |
| `fr_search_news` | جست‌وجوی خبرهای fr.de با کلیدواژه (عنوان + تیزر + بخش + نویسنده) در فید اصلی و دوازده فید بخش — `query` (مثلاً "Eintracht" یا "Frankfurt")، `limit` از ۱ تا ۴۰. جدیدترین اول، بدون تکرار بر اساس لینک |
| `fr_by_author` | تازه‌ترین خبرهای fr.de از یک نویسنده (فیلد dc:creator فیدها) در فید اصلی و فیدهای بخش — `author` (مثلاً "Sabrina Mehler"، تطابق زیررشته‌ای، بدون حساسیت به بزرگی و کوچکی حروف)، `limit` از ۱ تا ۴۰. حدود نیمی از موارد فید نویسنده ندارند و هرگز پیدا نمی‌شوند |
| `fr_sections` | بخش‌های fr.de با آدرس فیدهای رسمی RSS آن‌ها — politik, wirtschaft, sport, kultur, hessen, frankfurt, verbraucher, wissen, panorama, ratgeber, meinung, eintracht-frankfurt |
| `fr_get_article` | متن کامل یک صفحهٔ مقالهٔ fr.de (پاراگراف‌های `<article>` رندرشده در سرور) — `url`: آدرس مقالهٔ fr.de (‎/politik/<slug>-zr-<id>.html). عنوان، زمان انتشار، نویسنده (در خبرهای خبرگزاری بدون بایلاین «»)، بخش، متن و تعداد کلمات را برمی‌گرداند. صفحهٔ پولی، در صورت وجود، فقط تیزر را با `paywalled: true` برمی‌گرداند. آدرس فیدها، صفحهٔ اصلی و لینک‌های خارجی رد می‌شوند |
| `fr_health` | بررسی دسترس‌پذیری (ok / blocked / error) — یک درخواست مؤدبانه |

خروجی نمونه (`fr_latest` با `limit` برابر ۱):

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

نکته‌ها:
- سرور فیدهای رسمی **RSS** را می‌خواند — فید اصلی `https://www.fr.de/rssfeed.rdf` (۴۰ مورد، بررسی زنده در ۲۰۲۶-۱۲-۰۳) و دوازده فید بخش `https://www.fr.de/<section>/rssfeed.rdf` (هر کدام ۴۰ مورد: politik, wirtschaft, sport, kultur, hessen, frankfurt, verbraucher, wissen, panorama, ratgeber, meinung, eintracht-frankfurt — همه بررسی زنده در ۲۰۲۶-۱۲-۰۳؛ فیدهای بخش موارد متفاوتی دارند و فید اصلی با هر یک فقط ۰ تا ۱۲ مورد هم‌پوشانی دارد).
- **موارد فید نویسنده و تصویر دارند، اما دسته‌بندی ندارند** — بخش از مسیر لینک به دست می‌آید (‎/politik/‎، ‎/sport/fussball/‎ و …). ۱۷ مورد از ۴۰ مورد فید اصلی نویسندهٔ `dc:creator` دارند؛ هر ۴۰ مورد تصویر `media:thumbnail` (۱۲۰۰×۶۷۵) دارند. هر ۴۰ لینک بررسی‌شدهٔ فید روی fr.de هستند — لینک خارجی دیده نشد، اما نگهبان باقی می‌ماند.
- **متن مقاله، صادقانه:** صفحات fr.de **articleBody در JSON-LD ندارند** (۰ بلوک در هر چهار صفحهٔ بررسی‌شده) — متن از پاراگراف‌های `<article>` خوانده می‌شود. سه پاراگراف اول، کروم صفحه‌اند نه متن، و حذف می‌شوند: خط تاریخ «Stand: …» (به‌عنوان زمان انتشار نگه داشته می‌شود)، بایلاین «Von: …» (به‌عنوان نویسنده نگه داشته می‌شود — در هر چهار مقالهٔ بررسی‌شده وجود داشت) و قطعهٔ جاوااسکریپت ۸۰۰ تا ۱٬۰۰۰ کاراکتری ویجت اشتراک‌گذاری «KommentareDruckenTeilen(function(a,b)…». پاراگراف تبلیغ خبرنامه («Unser Newsletter versorgt Sie jeden Abend …») که در بعضی صفحات داخل `<article>` است نیز حذف می‌شود. بررسی‌شده: مقالهٔ Politik با ۷ پاراگراف / ۴۱۴ کلمه، مقالهٔ Sport با ۷ پاراگراف / ۳۰۶ کلمه، مقالهٔ Meinung با ۹ پاراگراف / ۵۴۷ کلمه، خبر کوتاه Hessen با ۳ پاراگراف / ۹۹ کلمه.
- **پی‌وال (دفاعی، تأییدنشده):** صفحات یک پرچم صریح در dataLayer دارند: `de.ippen-digital.story.isPaywallContent` (در هر چهار مقالهٔ بررسی‌شده false) و هیچ نشانهٔ «FR+» در هیچ‌یک دیده نشد؛ فیدها هم پرچم پولی ندارند — هیچ مقالهٔ پولی برای بررسی پیدا نشد. شاخهٔ پی‌وال (isPaywallContent=true + بدنهٔ خالی → ‏`paywalled: true` + تیزر) پیاده شده و با یک فیکسچر مصنوعی تست شده است؛ صفحه‌ای بدون متن قابل‌استفاده و بدون نشانه، خطا می‌دهد و هرگز ادعای پی‌وال نمی‌کند.
- **فیدهای جایگزین، بخش نیستند:** مسیرهای /deutschland/، /welt/، /leben/، /auto/، /digital/، /stars/، /promi/، /blickpunkt/، /geld/، /finanzen/، /karriere/، /gesundheit/ و /reise/ همه HTTP 200 برمی‌گردانند اما عین فید اصلی را می‌دهند (هم‌پوشانی ۴۰ از ۴۰، عنوان کانال «Startseite») — به‌عنوان بخش ارائه نمی‌شوند.
- **صفحهٔ ویدیویی نیست:** در هیچ فیدی لینک ویدیو پیدا نشد (هر ۴۰ لینک فید اصلی به `.html` ختم می‌شوند) — شاخهٔ ویدیو وجود ندارد.
- داده‌ها: فیدهای عمومی RSS و صفحات مقالات fr.de — بدون کلید، بدون ورود، فقط‌خواندنی.

## توسعه

```bash
python3 -m venv .venv && .venv/bin/pip install "mcp<2" httpx pytest
.venv/bin/pip install -e .
.venv/bin/python -m pytest tests/ -q
```

- `tests/test_domain.py` — آفلاین، فیدهای واقعی ضبط‌شده (اصلی ۴۰ مورد، Politik ۴۰ مورد) به‌علاوهٔ چهار صفحهٔ واقعی مقاله (Hessen، Politik، Sport، Meinung) و یک فیکسچر مصنوعی پی‌وال را تجزیه می‌کند
- `tests/test_live.py` — درخواست‌های زندهٔ محتاطانه به fr.de

تست‌ها: ۳۵ از ۳۵ سبز (۲۷ آفلاین + ۸ زنده، ۲۰۲۶-۱۲-۰۳).

## پروانه

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — رایگان برای استفادهٔ شخصی و غیرتجاری؛ استفادهٔ تجاری به پروانهٔ جداگانه نیاز دارد (به LICENSE نگاه کنید).

---

ساختهٔ [محمد عباسی](https://github.com/mohammad-abbasi-sh) — [آلمانی‌باما](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
