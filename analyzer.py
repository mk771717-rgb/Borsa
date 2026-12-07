import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

import pandas as pd
import yfinance as yf


STOCKS = [
    {
        "symbol": "COMI.CA",
        "name": "البنك التجاري الدولي",
        "keywords": ["التجاري الدولي", "CIB", "COMI", "البنك التجاري"],
    },
    {
        "symbol": "TMGH.CA",
        "name": "مجموعة طلعت مصطفى",
        "keywords": ["طلعت مصطفى", "TMGH", "مدينتي", "الرحاب"],
    },
    {
        "symbol": "FWRY.CA",
        "name": "فوري للبنوك والمدفوعات",
        "keywords": ["فوري", "FWRY", "المدفوعات الرقمية"],
    },
    {
        "symbol": "HRHO.CA",
        "name": "إي إف جي القابضة",
        "keywords": ["إي إف جي", "هيرميس", "HRHO", "EFG"],
    },
    {
        "symbol": "SWDY.CA",
        "name": "السويدي إليكتريك",
        "keywords": ["السويدي", "SWDY", "الكابلات"],
    },
    {
        "symbol": "EAST.CA",
        "name": "إيسترن كومباني",
        "keywords": ["إيسترن كومباني", "EAST", "الدخان", "السجائر"],
    },
]

POSITIVE_WORDS = [
    "ارتفاع", "صعود", "نمو", "أرباح", "توزيع", "كوبون", "أسهم مجانية",
    "استحواذ", "تعاقد", "عقد جديد", "زيادة", "تحسن", "قفزة", "مكاسب", "توسع"
]

NEGATIVE_WORDS = [
    "تراجع", "انخفاض", "هبوط", "خسائر", "خسارة", "غرامة", "إيقاف",
    "شطب", "تحقيق", "أزمة", "عجز", "مخالفة", "ضغوط", "بيع", "مبيعات ضعيفة"
]


def calculate_rsi(series: pd.Series, period: int = 14) -> float:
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


def fetch_stock_technical(symbol: str) -> dict:
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="3mo", interval="1d")
        if hist is None or hist.empty or "Close" not in hist:
            return {"price": 0.0, "change_pct": 0.0, "rsi": 50.0, "sma20": 0.0, "sma50": 0.0}

        close = hist["Close"].dropna()
        if close.empty:
            return {"price": 0.0, "change_pct": 0.0, "rsi": 50.0, "sma20": 0.0, "sma50": 0.0}

        last_price = float(close.iloc[-1])
        prev_price = float(close.iloc[-2]) if len(close) > 1 else last_price
        change_pct = ((last_price - prev_price) / prev_price * 100) if prev_price else 0.0

        sma20 = float(close.rolling(20).mean().iloc[-1]) if len(close) >= 20 else float(close.mean())
        sma50 = float(close.rolling(50).mean().iloc[-1]) if len(close) >= 50 else float(close.mean())
        rsi = calculate_rsi(close, 14)

        return {
            "price": round(last_price, 2),
            "change_pct": round(change_pct, 2),
            "rsi": rsi,
            "sma20": round(sma20, 2),
            "sma50": round(sma50, 2),
        }
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
        return {"price": 0.0, "change_pct": 0.0, "rsi": 50.0, "sma20": 0.0, "sma50": 0.0}


def fetch_egx_news() -> list[dict]:
    queries = [
        "البورصة المصرية أسهم",
        "EGX أخبار الشركات المصرية",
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
            for item in root.findall(".//item")[:20]:
                title_el = item.find("title")
                source_el = item.find("source")
                title = (title_el.text or "").strip() if title_el is not None else ""
                source = (source_el.text or "أخبار السوق").strip() if source_el is not None else "أخبار السوق"
                clean_title = re.sub(r"\s*-\s*[^-]+$", "", title).strip()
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


def match_news_for_stock(stock: dict, articles: list[dict]) -> tuple[int, str, str]:
    keywords = [k.lower() for k in stock.get("keywords", [])]
    matched_titles = []
    total_score = 0
    source_name = "السوق المحلي"

    for art in articles:
        title_lower = art["title"].lower()
        if any(kw in title_lower for kw in keywords):
            s = score_headline(art["title"])
            total_score += s
            matched_titles.append(art["title"])
            source_name = art.get("source") or source_name

    if matched_titles:
        clamped = max(-2, min(2, total_score))
        return clamped, matched_titles[0], source_name

    # Fallback to general market sentiment if no direct company headline matched
    if articles:
        general_scores = [score_headline(a["title"]) for a in articles[:8]]
        avg_s = sum(general_scores)
        general_score = 1 if avg_s >= 2 else (-1 if avg_s <= -2 else 0)
        return general_score, articles[0]["title"], articles[0].get("source") or "أخبار السوق"

    return 0, "لا توجد أخبار حديثة متاحة حالياً.", "السوق المحلي"


def main():
    articles = fetch_egx_news()
    stocks_output = []

    for s in STOCKS:
        tech = fetch_stock_technical(s["symbol"])
        news_score, latest_news, news_source = match_news_for_stock(s, articles)
        stocks_output.append({
            "symbol": s["symbol"],
            "name": s["name"],
            "price": tech["price"],
            "change_pct": tech["change_pct"],
            "rsi": tech["rsi"],
            "sma20": tech["sma20"],
            "sma50": tech["sma50"],
            "news_score": news_score,
            "latest_news": latest_news,
            "news_source": news_source,
        })

    cairo_tz = timezone(timedelta(hours=2))
    payload = {
        "updated_at": datetime.now(cairo_tz).strftime("%Y-%m-%d %H:%M"),
        "market": "EGX",
        "stocks": stocks_output,
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Generated data.json with {len(stocks_output)} stocks and {len(articles)} news items.")


if __name__ == "__main__":
    main()
