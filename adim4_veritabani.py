import sqlite3
from datetime import datetime
import requests

# 1. Döviz kurlarını çek
url_kur = "https://open.er-api.com/v6/latest/USD"
kur_veri = requests.get(url_kur).json()

dolar_tl = kur_veri["rates"]["TRY"]
euro_tl = dolar_tl / kur_veri["rates"]["EUR"]
kanada_dolar_tl = dolar_tl / kur_veri["rates"]["CAD"]

# 2. Altın (XAU) durumunu kontrol et
ons_altin_usd = None
kaynak_notu = "yedek"

try:
    altin_cevap = requests.get("https://api.gold-api.com/price/XAU", timeout=5)
    print("Altın API durum kodu:", altın_cevap.status_code)
    if altın_cevap.status_code == 200:
        altin_json = altın_cevap.json()
        print("Altın API cevabı:", altın_json)
        if "price" in altın_json:
            ons_altin_usd = float(altin_json["price"])
            kaynak_notu = "gold-api"
except Exception as e:
    print("Altın API hatası:", e)

# API'den ons gelmezse kullanılacak değer (güncel ons değerine göre değiştirebilirsin)
if ons_altin_usd is None:
    ons_altin_usd = 3600.0
    kaynak_notu = "manuel_ons"

gram_altin_tl = (ons_altin_usd / 31.1034768) * dolar_tl
ceyrek_altin_tl = gram_altin_tl * 1.60
yarim_altin_tl = gram_altin_tl * 3.20
tam_altin_tl = gram_altin_tl * 6.40
cumhuriyet_altin_tl = gram_altin_tl * 6.60

print(f"Kullanılan Ons: {ons_altin_usd} USD ({kaynak_notu}) -> Gram: {gram_altin_tl:.2f} TL")

# 3. SQLite veritabanına bağlan ve tabloyu oluştur
baglanti = sqlite3.connect("finans.db")
imlec = baglanti.cursor()

imlec.execute("""
CREATE TABLE IF NOT EXISTS fiyat_gecmisi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tarih_saat TEXT,
    usd REAL,
    eur REAL,
    cad REAL,
    gram_altin REAL,
    ceyrek_altin REAL,
    yarim_altin REAL,
    tam_altin REAL,
    cumhuriyet_altin REAL
)
""")

# 4. Yeni kaydı ekle
simdi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
imlec.execute("""
INSERT INTO fiyat_gecmisi (
    tarih_saat, usd, eur, cad, gram_altin, ceyrek_altin, yarim_altin, tam_altin, cumhuriyet_altin
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    simdi, dolar_tl, euro_tl, kanada_dolar_tl,
    gram_altin_tl, ceyrek_altin_tl, yarim_altin_tl, tam_altin_tl, cumhuriyet_altin_tl
))

baglanti.commit()

# 5. Son 5 kaydı listele
imlec.execute("SELECT id, tarih_saat, usd, gram_altin FROM fiyat_gecmisi ORDER BY id DESC LIMIT 5")
kayitlar = imlec.fetchall()

print("\n--- Veri Tabanındaki Son Kayıtlar ---")
for satir in kayitlar:
    print(f"ID: {satir[0]} | Tarih: {satir[1]} | USD: {satir[2]:.2f} TL | Gram Altın: {satir[3]:.2f} TL")

baglanti.close()