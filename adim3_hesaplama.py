import requests

# 1. Döviz kurlarını çek
url_kur = "https://open.er-api.com/v6/latest/USD"
kur_veri = requests.get(url_kur).json()

dolar_tl = kur_veri["rates"]["TRY"]
euro_tl = dolar_tl / kur_veri["rates"]["EUR"]
kanada_dolar_tl = dolar_tl / kur_veri["rates"]["CAD"]

# 2. Altın (Ons -> Gram -> Ziynet)
ons_altin_usd = 2650.0
try:
    altin_cevap = requests.get("https://api.gold-api.com/price/XAU", timeout=5)
    if altin_cevap.status_code == 200:
        altin_json = altin_cevap.json()
        if "price" in altın_json:
            ons_altin_usd = float(altin_json["price"])
except Exception:
    pass

gram_ons = 31.1034768
gram_altin_tl = (ons_altin_usd / gram_ons) * dolar_tl

fiyatlar = {
    "USD": dolar_tl,
    "EUR": euro_tl,
    "CAD": kanada_dolar_tl,
    "GRAM_ALTIN": gram_altin_tl,
    "CEYREK_ALTIN": gram_altin_tl * 1.60,
    "YARIM_ALTIN": gram_altin_tl * 3.20,
    "TAM_ALTIN": gram_altin_tl * 6.40,
    "CUMHURIYET_ALTIN": gram_altin_tl * 6.60,
}

# 3. 1.000 Doların TL karşılığı
bin_dolar_tl = 1000 * fiyatlar["USD"]

# 4. Örnek günlük değişim hesabı (örneğin dünkü kapanış/referans kur ile kıyas)
dun_dolar_tl = 50.50
dolar_fark = fiyatlar["USD"] - dun_dolar_tl
dolar_yuzde = (dolar_fark / dun_dolar_tl) * 100

print("=== GÜNLÜK PİYASA ÖZETİ ===")
print(f"1.000 USD karşılığı: {bin_dolar_tl:,.2f} TL")
print(f"USD Günlük Değişim (referans {dun_dolar_tl:.2f} TL'ye göre): {dolar_fark:+.2f} TL ({dolar_yuzde:+.2f}%)")
print("-" * 35)

# 5. Kullanıcıdan dinamik hesaplama alma
secim = input("Hangi birimi hesaplayalım? (USD / EUR / CAD / GRAM_ALTIN / CEYREK_ALTIN): ").strip().upper()
adet = float(input("Kaç adet/birim? (Örn: 250 veya 2.5): ").strip())

if secim in fiyatlar:
    toplam_tl = fiyatlar[secim] * adet
    print(f"{adet} {secim} = {toplam_tl:,.2f} TL")
else:
    print("Bu birim listede bulunamadı.")