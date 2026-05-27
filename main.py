import os
import time
import requests
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer

# ================= [ আপনার তথ্য এখানে সেট করে দেওয়া হয়েছে ] =================
BOT_TOKEN = "8973964361:AAE_H3TLybnKFdZpWKKb6knwS_B5EJHgWV0"
CHAT_ID = "@Tradecryptolife"
# ============================================================================

# --- Render Free Web Service-এর জন্য Dummy Server (Port Error thik korar jonno) ---
class DummyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(b"Crypto Alert Bot is live and running 24/7 on Render Free Plan!")

def run_dummy_server():
    port = int(os.environ.get("PORT", 10000))
    server_address = ('0.0.0.0', port)
    httpd = HTTPServer(server_address, DummyHandler)
    httpd.serve_forever()

# Background-e dummy server chalu kora
Thread(target=run_dummy_server, daemon=True).start()
# ----------------------------------------------------------------------------------

# Ager minut-er price track korar jonno dictionary
last_prices = {}

def send_telegram_alert(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Telegram error: {e}")

print("Crypto Pump/Dump Alert Bot started successfully on Render...")

while True:
    try:
        # Top 100 coin-er data neya hocche (PEPE, SUI, NOT, HMSTR, DOGS shob cover hobe)
        url = "https://api.coingecko.com/api/v3/coins/markets"
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 100,
            "page": 1
        }
        response = requests.get(url, params=params, timeout=15)
        
        if response.status_code == 200:
            coins_data = response.json()
            
            for coin in coins_data:
                coin_id = coin['id']
                symbol = coin['symbol'].upper()
                name = coin['name']
                current_price = coin['current_price']
                
                if current_price is None or current_price == 0:
                    continue
                    
                # jodi ager price record thake, tobei tulona hobe
                if coin_id in last_prices:
                    old_price = last_prices[coin_id]
                    price_change_percent = ((current_price - old_price) / old_price) * 100
                    
                    # 0.5% ba tar beshi pump/dump check
                    if abs(price_change_percent) >= 0.5:
                        if price_change_percent > 0:
                            alert_type = "🟢 PUMP"
                            sign = "+"
                        else:
                            alert_type = "🔴 DUMP"
                            sign = ""
                            
                        # Apnar screenshot-er hubohu format
                        message = (
                            f"{alert_type}\n"
                            f"🪙 Coin: #{symbol} ({name})\n"
                            f"💰 Current Price: ${current_price:,.6f}\n"
                            f"📊 Change: {sign}{price_change_percent:.2f}%\n"
                            f"⏰ Interval: Last 1 Min"
                        )
                        
                        print(f"Alert triggered for {symbol}: {sign}{price_change_percent:.2f}%")
                        send_telegram_alert(message)
                        
                # New price update kore rakha poroborti minut-er jonno
                last_prices[coin_id] = current_price
                
        elif response.status_code == 429:
            print("Rate limit hit, waiting longer...")
            time.sleep(30)
            
    except Exception as e:
        print(f"Error in main loop: {e}")
        
    # Proti 60 second (1 minute) por por check hobe
    time.sleep(60)
  
