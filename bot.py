import requests
import yfinance as yf
import schedule
import time
from twilio.rest import Client
from datetime import datetime

TWILIO_SID   = "AC5ea0daf397db2fe5b53be8ab34e2b35d"
TWILIO_TOKEN = "8fecab091d3d12be3896a223804988df"
TWILIO_FROM  = "whatsapp:+14155238886"
WA_TO        = "whatsapp:+6282391384275"

THRESHOLD = 1.0
harga_lama = {"BTC": None, "MSTR": None}

def kirim_wa(pesan):
    client = Client(TWILIO_SID, TWILIO_TOKEN)
    client.messages.create(body=pesan, from_=TWILIO_FROM, to=WA_TO)
    print(f"[{datetime.now().strftime('%H:%M')}] WA terkirim!")

def ambil_harga_btc():
    try:
        res = requests.get("https://api.coingecko.com/api/v3/simple/price",
            params={"ids": "bitcoin", "vs_currencies": "usd"}, timeout=10)
        return res.json()["bitcoin"]["usd"]
    except Exception as e:
        print(f"Error BTC: {e}")
        return None

def ambil_harga_mstr():
    try:
        data = yf.Ticker("MSTR").history(period="1d")
        return round(data["Close"].iloc[-1], 2)
    except Exception as e:
        print(f"Error MSTR: {e}")
        return None

def cek_dan_notif(nama, harga_baru):
    global harga_lama
    harga_sebelumnya = harga_lama[nama]
    if harga_baru is None:
        return
    if harga_sebelumnya is None:
        harga_lama[nama] = harga_baru
        print(f"[Init] {nama}: ${harga_baru:,.2f}")
        return
    perubahan = ((harga_baru - harga_sebelumnya) / harga_sebelumnya) * 100
    if abs(perubahan) >= THRESHOLD:
        arah = "naik" if perubahan > 0 else "turun"
        emoji = "naik" if perubahan > 0 else "turun"
        pesan = (f"*{nama} {arah} {abs(perubahan):.2f}%*\n"
                 f"Sebelumnya: ${harga_sebelumnya:,.2f}\n"
                 f"Sekarang  : ${harga_baru:,.2f}\n"
                 f"Waktu     : {datetime.now().strftime('%d %b %Y %H:%M')}")
        kirim_wa(pesan)
        harga_lama[nama] = harga_baru
    else:
        print(f"[{datetime.now().strftime('%H:%M')}] {nama}: ${harga_baru:,.2f} (perubahan {perubahan:.2f}%)")

def jalankan():
    cek_dan_notif("BTC", ambil_harga_btc())
    cek_dan_notif("MSTR", ambil_harga_mstr())

def laporan_pagi():
    btc = ambil_harga_btc()
    mstr = ambil_harga_mstr()
    if btc and mstr:
        kirim_wa(f"Laporan Pagi - {datetime.now().strftime('%d %b %Y')}\n"
                 f"BTC  : ${btc:,.2f}\n"
                 f"MSTR : ${mstr:,.2f}")

schedule.every(30).minutes.do(jalankan)
schedule.every().day.at("07:00").do(laporan_pagi)

print("Bot berjalan...")
jalankan()
while True:
    schedule.run_pending()
    time.sleep(60)