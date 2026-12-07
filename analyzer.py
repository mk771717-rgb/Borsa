import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import pandas as pd
import yfinance as yf


STOCKS = [
    # البنوك والخدمات المالية والتكنولوجيا المالية
    {"symbol": "COMI.CA", "name": "البنك التجاري الدولي (CIB)", "sector": "البنوك", "keywords": ["البنك التجاري الدولي", "التجاري الدولي", "CIB", "COMI"]},
    {"symbol": "HRHO.CA", "name": "إي إف جي القابضة (EFG)", "sector": "خدمات مالية", "keywords": ["إي إف جي", "هيرميس", "HRHO", "EFG"]},
    {"symbol": "FWRY.CA", "name": "فوري للمدفوعات الرقمية", "sector": "التكنولوجيا المالية", "keywords": ["فوري", "FWRY"]},
    {"symbol": "CIEB.CA", "name": "كريدي أجريكول مصر", "sector": "البنوك", "keywords": ["كريدي أجريكول", "CIEB", "Credit Agricole"]},
    {"symbol": "HDBK.CA", "name": "بنك التعمير والإسكان", "sector": "البنوك", "keywords": ["التعمير والإسكان", "HDBK"]},
    {"symbol": "EXPA.CA", "name": "البنك المصري لتنمية الصادرات", "sector": "البنوك", "keywords": ["تنمية الصادرات", "EBank", "EXPA"]},
    {"symbol": "ADIB.CA", "name": "مصرف أبوظبي الإسلامي - مصر", "sector": "البنوك", "keywords": ["أبوظبي الإسلامي", "ADIB"]},
    {"symbol": "FAIS.CA", "name": "بنك فيصل الإسلامي المصري", "sector": "البنوك", "keywords": ["فيصل الإسلامي", "FAIS"]},
    {"symbol": "CICH.CA", "name": "سي آي كابيتال القابضة", "sector": "خدمات مالية", "keywords": ["سي آي كابيتال", "CI Capital", "CICH"]},
    {"symbol": "EFIH.CA", "name": "إي فاينانس للاستثمارات الرقمية", "sector": "التكنولوجيا المالية", "keywords": ["إي فاينانس", "اي فاينانس", "e-finance", "EFIH"]},
    {"symbol": "BTFH.CA", "name": "بلتون القابضة", "sector": "خدمات مالية", "keywords": ["بلتون", "Beltone", "BTFH"]},
    {"symbol": "OFH.CA", "name": "أوراسكوم المالية القابضة", "sector": "خدمات مالية", "keywords": ["أوراسكوم المالية", "OFH"]},
    {"symbol": "RACC.CA", "name": "الراية القابضة للاستثمارات المالية", "sector": "خدمات مالية", "keywords": ["الراية القابضة", "الراية", "RACC"]},
    {"symbol": "QNBA.CA", "name": "بنك قطر الوطني الأهلي (QNB)", "sector": "البنوك", "keywords": ["قطر الوطني", "QNB", "QNBA"]},
    {"symbol": "SAUD.CA", "name": "البنك السعودي المصري للاستثمار", "sector": "البنوك", "keywords": ["السعودي المصري", "SAUD"]},
    {"symbol": "NBKE.CA", "name": "بنك الكويت الوطني - مصر", "sector": "البنوك", "keywords": ["الكويت الوطني", "NBK", "NBKE"]},

    # العقارات والمقاولات والسياحة
    {"symbol": "TMGH.CA", "name": "مجموعة طلعت مصطفى القابضة", "sector": "العقارات", "keywords": ["طلعت مصطفى", "TMGH"]},
    {"symbol": "PHDC.CA", "name": "بالم هيلز للتعمير", "sector": "العقارات", "keywords": ["بالم هيلز", "Palm Hills", "PHDC"]},
    {"symbol": "OCDI.CA", "name": "أوراسكوم للتنمية مصر", "sector": "العقارات والسياحة", "keywords": ["أوراسكوم للتنمية", "OCDI"]},
    {"symbol": "EMFD.CA", "name": "إعمار مصر للتنمية", "sector": "العقارات", "keywords": ["إعمار مصر", "Emaar Misr", "EMFD"]},
    {"symbol": "ORHD.CA", "name": "أوراسكوم القابضة للتنمية", "sector": "العقارات والسياحة", "keywords": ["أوراسكوم القابضة", "ORHD"]},
    {"symbol": "HELI.CA", "name": "مصر الجديدة للإسكان والتعمير", "sector": "العقارات", "keywords": ["مصر الجديدة للإسكان", "HELI"]},
    {"symbol": "MNHD.CA", "name": "مدينة مصر للإسكان والتعمير", "sector": "العقارات", "keywords": ["مدينة مصر", "مدينة نصر للإسكان", "MNHD"]},
    {"symbol": "ORAS.CA", "name": "أوراسكوم كونستراكشون", "sector": "المقاولات والهندسة", "keywords": ["أوراسكوم كونستراكشون", "Orascom Construction", "ORAS"]},
    {"symbol": "EGTS.CA", "name": "المصرية للمنتجعات السياحية", "sector": "السياحة", "keywords": ["المنتجعات السياحية", "EGTS"]},
    {"symbol": "ELSH.CA", "name": "الشمس للإسكان والتعمير", "sector": "العقارات", "keywords": ["الشمس للإسكان", "ELSH"]},
    {"symbol": "ZMID.CA", "name": "زهراء المعادي للاستثمار والتعمير", "sector": "العقارات", "keywords": ["زهراء المعادي", "ZMID"]},

    # الأسمدة والبتروكيماويات والكيماويات والطاقة
    {"symbol": "ABUK.CA", "name": "أبو قير للأسمدة والصناعات الكيماوية", "sector": "الأسمدة والكيماويات", "keywords": ["أبو قير للأسمدة", "ابوقير للاسمدة", "أبو قير", "ابوقير", "ABUK"]},
    {"symbol": "MFPC.CA", "name": "مصر لإنتاج الأسمدة (موبكو)", "sector": "الأسمدة والكيماويات", "keywords": ["موبكو", "MOPCO", "MFPC"]},
    {"symbol": "SKPC.CA", "name": "سيدي كرير للبتروكيماويات (سيدبك)", "sector": "البتروكيماويات", "keywords": ["سيدي كرير", "سيدبك", "SIDPEC", "SKPC"]},
    {"symbol": "EGCH.CA", "name": "كيما (الصناعات الكيماوية المصرية)", "sector": "الكيماويات", "keywords": ["كيما", "KIMA", "EGCH"]},
    {"symbol": "AMOC.CA", "name": "الإسكندرية للزيوت المعدنية (أموك)", "sector": "الطاقة والزيوت", "keywords": ["أموك", "AMOC"]},
    {"symbol": "EKHO.CA", "name": "القابضة المصرية الكويتية (بالجنيه)", "sector": "متنوعة وطاقة", "keywords": ["المصرية الكويتية", "EKHO"]},
    {"symbol": "EKHOA.CA", "name": "القابضة المصرية الكويتية (بالدولار)", "sector": "متنوعة وطاقة", "keywords": ["المصرية الكويتية", "EKHOA"]},
    {"symbol": "MICH.CA", "name": "مصر للصناعات الكيماوية", "sector": "الكيماويات", "keywords": ["مصر للصناعات الكيماوية", "MICH"]},

    # الاتصالات والكهرباء والحديد والسيارات والصناعة
    {"symbol": "ETEL.CA", "name": "المصرية للاتصالات (WE)", "sector": "الاتصالات", "keywords": ["المصرية للاتصالات", "ETEL"]},
    {"symbol": "SWDY.CA", "name": "السويدي إليكتريك", "sector": "الكابلات والهندسة", "keywords": ["السويدي إليكتريك", "السويدي", "Elsewedy", "SWDY"]},
    {"symbol": "AUTO.CA", "name": "جي بي أوتو (غبور)", "sector": "السيارات والتمويل", "keywords": ["جي بي أوتو", "غبور", "GB Auto", "AUTO"]},
    {"symbol": "ESRS.CA", "name": "حديد عز", "sector": "الحديد والصلب", "keywords": ["حديد عز", "Ezz Steel", "ESRS"]},
    {"symbol": "IRAX.CA", "name": "إيركايروس", "sector": "مواد البناء", "keywords": ["إيركايروس", "IRAX"]},
    {"symbol": "MTIE.CA", "name": "إم إم جروب للصناعة والتجارة العالمية", "sector": "التجارة والتوزيع", "keywords": ["إم إم جروب", "MM Group", "MTIE"]},
    {"symbol": "ACGC.CA", "name": "العربية لحليج الأقطان", "sector": "الغزل والنسيج", "keywords": ["العربية لحليج الأقطان", "حليج الأقطان", "ACGC"]},
    {"symbol": "KABO.CA", "name": "النصر للملابس والمنسوجات (كابو)", "sector": "الغزل والنسيج", "keywords": ["كابو", "KABO"]},

    # الأغذية والمشروبات والاستهلاك
    {"symbol": "EAST.CA", "name": "إيسترن كومباني", "sector": "الأغذية والدخان", "keywords": ["إيسترن كومباني", "EAST"]},
    {"symbol": "JUFO.CA", "name": "جهينة للصناعات الغذائية", "sector": "الأغذية والمشروبات", "keywords": ["جهينة", "Juhayna", "JUFO"]},
    {"symbol": "EFID.CA", "name": "إيديتا للصناعات الغذائية", "sector": "الأغذية والمشروبات", "keywords": ["إيديتا", "Edita", "EFID"]},
    {"symbol": "DOMT.CA", "name": "الصناعات الغذائية العربية (دومتي)", "sector": "الأغذية والمشروبات", "keywords": ["دومتي", "Domty", "DOMT"]},
    {"symbol": "OLFI.CA", "name": "العبور للصناعات الغذائية", "sector": "الأغذية والمشروبات", "keywords": ["العبور للصناعات الغذائية", "OLFI"]},
    {"symbol": "POUL.CA", "name": "القاهرة للدواجن", "sector": "الأغذية والدواجن", "keywords": ["القاهرة للدواجن", "POUL"]},
    {"symbol": "ISMQ.CA", "name": "الإسماعيلية مصر للدواجن", "sector": "الأغذية والدواجن", "keywords": ["الإسماعيلية للدواجن", "ISMQ"]},
    {"symbol": "SUGR.CA", "name": "الدلتا للسكر", "sector": "الأغذية والزراعة", "keywords": ["الدلتا للسكر", "SUGR"]},

    # الصحة والأدوية والتعليم والخدمات
    {"symbol": "ISPH.CA", "name": "ابن سينا فارما", "sector": "الأدوية والتوزيع", "keywords": ["ابن سينا فارما", "Ibnsina", "ISPH"]},
    {"symbol": "CLHO.CA", "name": "مستشفى كليوباترا", "sector": "الرعاية الصحية", "keywords": ["مستشفى كليوباترا", "كليوباترا", "Cleopatra Hospital", "CLHO"]},
    {"symbol": "RMDA.CA", "name": "العاشر من رمضان للصناعات الدوائية (راميدا)", "sector": "الأدوية", "keywords": ["راميدا", "Rameda", "RMDA"]},
    {"symbol": "CIRA.CA", "name": "القاهرة للاستثمار والتنمية العقارية (CIRA)", "sector": "التعليم والخدمات", "keywords": ["CIRA", "القاهرة للاستثمار"]},
]

POSITIVE_WORDS = [
    "ارتفاع", "صعود", "نمو", "أرباح", "توزيع", "كوبون", "أسهم مجانية",
    "استحواذ", "تعاقد", "عقد جديد", "زيادة", "تحسن", "قفزة", "مكاسب", "توسع", "إطلاق"
]

NEGATIVE_WORDS = [
    "تراجع", "انخفاض", "هبوط", "خسائر", "خسارة", "غرامة", "إيقاف",
    "شطب", "تحقيق", "أزمة", "عجز", "مخالفة", "ضغوط", "هبوط حاد", "مبيعات ضعيفة"
]


def is_junk_headline(title: str, matched_terms: list[str] | None = None) -> bool:
    t = (title or "").strip()
    if not t:
        return True

    # Reject headlines starting with "مباشر |" or similar empty/stub titles
    if re.match(r"^مباشر\s*\|", t):
        after_pipe = t.split("|", 1)[1].strip()
        if not after_pipe:
            return True
        if matched_terms:
            leftover = after_pipe
            for term in sorted(matched_terms, key=len, reverse=True):
                leftover = re.sub(re.escape(term), " ", leftover, flags=re.IGNORECASE)
            leftover_clean = re.sub(r"[\s|\-–—:،().]+", "", leftover)
            if len(leftover_clean) < 12:
                return True
        elif len(after_pipe) < 18:
            return True

    # Ensure there is actual news text beyond just the stock name/code
    if matched_terms:
        remainder = t
        for term in sorted(matched_terms, key=len, reverse=True):
            remainder = re.sub(re.escape(term), " ", remainder, flags=re.IGNORECASE)
        remainder_clean = re.sub(r"[\s|\-–—:،().مباشر]+", "", remainder)
        words = [w for w in re.split(r"\s+", re.sub(r"[|\-–—:،().]+", " ", remainder).strip()) if len(w) >= 2]
        if len(remainder_clean) < 12 or len(words) < 2:
            return True

    return False


def calculate_rsi(series: pd.Series, period: int = 14) -> float:
    series = series.dropna()
    if series is None or len(series) < period + 1:
        return 50.0
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, pd.NA)
    rsi = 100 - (100 / (1 + rs))
    val = rsi.iloc[-1]
    return round(float(val), 2) if pd.notna(val) else 50.0


def fetch_batch_technicals(symbols: list[str], fallback_time: str) -> dict[str, dict]:
    results = {}
    if not symbols:
        return results

    try:
        df = yf.download(
            tickers=" ".join(symbols),
            period="3mo",
            interval="1d",
            group_by="ticker",
            auto_adjust=True,
            threads=True,
            progress=False,
        )
        if df is None or df.empty:
            return results

        for sym in symbols:
            try:
                if len(symbols) == 1:
                    sub = df
                else:
                    if sym not in df.columns.get_level_values(0):
                        continue
                    sub = df[sym]

                if sub is None or sub.empty or "Close" not in sub:
                    continue

                close = sub["Close"].dropna()
                if close.empty:
                    continue

                last_price = float(close.iloc[-1])
                if last_price <= 0:
                    continue

                prev_price = float(close.iloc[-2]) if len(close) > 1 else last_price
                change_pct = ((last_price - prev_price) / prev_price * 100) if prev_price else 0.0
                sma20 = float(close.rolling(20).mean().iloc[-1]) if len(close) >= 20 else float(close.mean())
                sma50 = float(close.rolling(50).mean().iloc[-1]) if len(close) >= 50 else float(close.mean())
                rsi = calculate_rsi(close, 14)

                last_idx = close.index[-1]
                try:
                    price_time = pd.Timestamp(last_idx).strftime("%Y-%m-%d %H:%M")
                except Exception:
                    price_time = fallback_time

                results[sym] = {
                    "price": round(last_price, 2),
                    "change_pct": round(change_pct, 2),
                    "rsi": rsi,
                    "sma20": round(sma20, 2),
                    "sma50": round(sma50, 2),
                    "price_time": price_time,
                }
            except Exception as inner_err:
                print(f"Batch parse warning for {sym}: {inner_err}")
    except Exception as e:
        print(f"Batch download warning: {e}")

    return results


def fetch_egx_news() -> list[dict]:
    queries = [
        "البورصة المصرية أسهم",
        "EGX أخبار الشركات المصرية",
        "اقتصاد مصر أرباح شركات البورصة",
    ]
    articles = []
    seen_titles = set()

    for q in queries:
        encoded = urllib.parse.quote(q)
        url = f"https://news.google.com/rss/search?q={encoded}&hl=ar&gl=EG&ceid=EG:ar"
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (compatible; BorsaAdvisor/1.0)"}
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                xml_data = resp.read()
            root = ET.fromstring(xml_data)
            for item in root.findall(".//item")[:25]:
                title_el = item.find("title")
                source_el = item.find("source")
                title = (title_el.text or "").strip() if title_el is not None else ""
                source = (source_el.text or "أخبار السوق").strip() if source_el is not None else "أخبار السوق"
                clean_title = re.sub(r"\s*-\s*[^-]+$", "", title).strip()
                if is_junk_headline(clean_title):
                    continue
                if clean_title and clean_title not in seen_titles:
                    seen_titles.add(clean_title)
                    articles.append({"title": clean_title, "source": source})
        except Exception as e:
            print(f"News fetch warning for '{q}': {e}")

    return articles


def score_headline(text: str) -> int:
    score = 0
    for w in POSITIVE_WORDS:
        if w in text:
            score += 1
    for w in NEGATIVE_WORDS:
        if w in text:
            score -= 1
    return max(-2, min(2, score))


def get_matched_terms(stock: dict, title: str) -> list[str]:
    t_lower = (title or "").lower()
    if not t_lower:
        return []

    matched = []
    raw_code = stock["symbol"].replace(".CA", "").strip().lower()
    if raw_code and re.search(rf"(?<![a-z0-9]){re.escape(raw_code)}(?![a-z0-9])", t_lower):
        matched.append(raw_code)

    stock_terms = [k.strip().lower() for k in stock.get("keywords", []) if k and len(k.strip()) >= 2]
    for term in stock_terms:
        if term in t_lower:
            matched.append(term)

    return matched


def match_news_for_stock(stock: dict, articles: list[dict]) -> tuple[int, str, str]:
    matched_titles = []
    total_score = 0
    source_name = ""

    for art in articles:
        title = (art.get("title") or "").strip()
        terms = get_matched_terms(stock, title)
        if not terms:
            continue
        if is_junk_headline(title, terms):
            continue

        s = score_headline(title)
        total_score += s
        matched_titles.append(title)
        if not source_name:
            source_name = art.get("source") or ""

    if matched_titles:
        clamped = max(-2, min(2, total_score))
        return clamped, matched_titles[0], source_name

    return 0, "", ""


def main():
    cairo_tz = timezone(timedelta(hours=2))
    now_str = datetime.now(cairo_tz).strftime("%Y-%m-%d %H:%M")

    symbols = [s["symbol"] for s in STOCKS]
    technicals_map = fetch_batch_technicals(symbols, now_str)
    articles = fetch_egx_news()

    stocks_output = []
    for s in STOCKS:
        tech = technicals_map.get(s["symbol"])
        if not tech or tech.get("price", 0) <= 0:
            continue

        news_score, latest_news, news_source = match_news_for_stock(s, articles)
        stocks_output.append({
            "symbol": s["symbol"],
            "name": s["name"],
            "sector": s.get("sector", "البورصة المصرية"),
            "price": tech["price"],
            "change_pct": tech["change_pct"],
            "price_time": tech.get("price_time", now_str),
            "rsi": tech["rsi"],
            "sma20": tech["sma20"],
            "sma50": tech["sma50"],
            "news_score": news_score,
            "latest_news": latest_news,
            "news_source": news_source,
        })

    payload = {
        "updated_at": now_str,
        "market": "EGX",
        "stocks": stocks_output,
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Generated data.json at {now_str} with {len(stocks_output)} active stocks.")


if __name__ == "__main__":
    main()
