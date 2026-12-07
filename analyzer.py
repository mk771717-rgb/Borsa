import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

STOCKS = {
    "COMI.CA": {"name": "التجاري الدولي", "sector": "بنوك وخدمات مالية"},
    "TMGH.CA": {"name": "طلعت مصطفى", "sector": "عقارات ومقاولات"},
    "HRHO.CA": {"name": "مجموعة إي إف جي القابضة", "sector": "خدمات مالية غير مصرفية"},
    "FWRY.CA": {"name": "فوري", "sector": "مدفوعات وتكنولوجيا"},
    "ETEL.CA": {"name": "المصرية للاتصالات", "sector": "اتصالات وتكنولوجيا"},
    "SWDY.CA": {"name": "السويدي إليكتريك", "sector": "صناعات وكابلات"},
    "EKHOA.CA": {"name": "القابضة المصرية الكويتية", "sector": "استثمار متنوع"},
    "ABUK.CA": {"name": "أبو قير للأسمدة", "sector": "أسمدة وبتروكيماويات"},
    "MFPC.CA": {"name": "موبكو للأسمدة", "sector": "أسمدة وبتروكيماويات"},
    "ORAS.CA": {"name": "أوراسكوم كونستراكشون", "sector": "عقارات ومقاولات"},
}


def calculate_rsi(prices, period=14):
    deltas = prices.diff()
    gain = deltas.clip(lower=0)
    loss = (-deltas.clip(upper=0))

    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)


results = []

for symbol, info in STOCKS.items():
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="3mo")
        if df is None or df.empty or "Close" not in df:
            continue

        close = df["Close"].dropna()
        if len(close) < 20:
            continue

        current_price = round(float(close.iloc[-1]), 2)
        prev_price = round(float(close.iloc[-2]), 2)
        change_pct = round(((current_price - prev_price) / prev_price) * 100, 2) if prev_price else 0.0

        rsi = round(float(calculate_rsi(close).iloc[-1]), 1)
        sma20 = round(float(close.rolling(20).mean().iloc[-1]), 2)

        if rsi < 35:
            signal = "BUY"
            reason = f"تشبع بيعي (RSI = {rsi})، فرصة تجميع قرب منطقة دعم."
        elif rsi > 68:
            signal = "SELL"
            reason = f"تشبع شرائي (RSI = {rsi})، يفضل جني الأرباح تدريجياً."
        elif current_price > sma20 and rsi < 60:
            signal = "BUY"
            reason = f"اتجاه صاعد فوق متوسط 20 يوم ({sma20} ج) وزخم جيد."
        else:
            signal = "HOLD"
            reason = "حركة عرضية مستقرة، انتظر اختراق أو هبوط أوضح."

        results.append({
            "symbol": symbol.replace(".CA", ""),
            "name": info["name"],
            "sector": info["sector"],
            "price": current_price,
            "change": change_pct,
            "rsi": rsi,
            "sma20": sma20,
            "signal": signal,
            "target": round(current_price * 1.08, 2),
            "stop_loss": round(current_price * 0.95, 2),
            "reason": reason,
        })
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")

cairo_time = datetime.now(timezone(timedelta(hours=2))).strftime("%Y-%m-%d %H:%M")

output = {
    "last_update": cairo_time,
    "stocks": results,
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Saved {len(results)} stocks at {cairo_time}")
