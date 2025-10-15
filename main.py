import requests
import pandas as pd
import time

# ===== CONFIG =====
SYMBOL = "EUR/USD"
INTERVAL = "15min"
API_KEY = "390a37c8dd4e454ca0184377716e0009"   # Twelve Data key
TELEGRAM_BOT_TOKEN = "8220535089:AAFyiO8orQnmVHfQtN41KsJmwp4vXHs-2s8"
CHAT_ID = "6196839463"
SLEEP_SECONDS = 60 * 15   # 15 minutes

# ===== FUNCTIONS =====
def send_telegram_message(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    requests.post(url, data={"chat_id": chat_id, "text": text})

def get_forex_data(symbol, interval, api_key):
    url = "https://api.twelvedata.com/time_series"
    params = {"symbol": symbol, "interval": interval, "apikey": api_key, "outputsize": 500}
    r = requests.get(url, params=params)
    data = r.json()
    if "values" not in data:
        print("Error fetching data:", data)
        return None
    df = pd.DataFrame(data["values"])
    df["datetime"] = pd.to_datetime(df["datetime"])
    df = df.sort_values("datetime")
    df.rename(columns={"close": "Close"}, inplace=True)
    df["Close"] = df["Close"].astype(float)
    return df

def check_crossover(df):
    df["EMA9"] = df["Close"].ewm(span=9, adjust=False).mean()
    df["EMA45"] = df["Close"].ewm(span=45, adjust=False).mean()
    if df["EMA9"].iloc[-2] < df["EMA45"].iloc[-2] and df["EMA9"].iloc[-1] > df["EMA45"].iloc[-1]:
        return "bullish"
    elif df["EMA9"].iloc[-2] > df["EMA45"].iloc[-2] and df["EMA9"].iloc[-1] < df["EMA45"].iloc[-1]:
        return "bearish"
    return None

def monitor_ema_cross():
    print("📊 Monitoring started for EUR/USD (15m EMA 9/45)...")
    last_signal = None
    while True:
        df = get_forex_data(SYMBOL, INTERVAL, API_KEY)
        if df is None:
            time.sleep(60)
            continue
        signal = check_crossover(df)
        if signal and signal != last_signal:
            price = df["Close"].iloc[-1]
            msg = (f"📈 Bullish EMA crossover! EUR/USD={price:.5f}"
                   if signal == "bullish"
                   else f"📉 Bearish EMA crossover! EUR/USD={price:.5f}")
            send_telegram_message(TELEGRAM_BOT_TOKEN, CHAT_ID, msg)
            print("🚀 Alert sent:", msg)
            last_signal = signal
        else:
            print("No new crossover. Checked at", pd.Timestamp.now())
        time.sleep(SLEEP_SECONDS)

if __name__ == "__main__":
    monitor_ema_cross()
