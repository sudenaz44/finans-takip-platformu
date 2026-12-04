import requests

# 1. Güncel kurları çek
url_kur = "https://open.er-api.com/v6/latest/USD"
kur_veri = requests.get(url_kur).json()

dolar_tl = kur_veri["rates"]["TRY"]
euro_tl = dolar_tl / kur_veri["rates"]["EUR"]
kanada_dolar_tl = dolar_tl / kur_veri["rates"]["CAD"]

# 2. Altın fiyatları (ons erişilemezse 3600 USD referansıyla devam)
ons_altin_usd = 3600.0
try:
    altin_cevap = requests.get("https://api.gold-api.com/price/XAU", timeout=5)
    if altın_cevap.status_code == 200:
        altin_json = altın_cevap.json()
        if "price" in altın_json:
            ons_altin_usd = float(altin_json["price"])
except Exception:
    pass

gram_altin_tl = (ons_altin_usd / 31.1034768) * dolar_tl

birim_fiyatlar = {
    "USD": dolar_tl,
    "EUR": euro_tl,
    "CAD": kanada_dolar_tl,
    "GRAM_ALTIN": gram_altin_tl,
    "CEYREK_ALTIN": gram_altin_tl * 1.60,
    "YARIM_ALTIN": gram_altin_tl * 3.20,
    "TAM_ALTIN": gram_altin_tl * 6.40,
    "CUMHURIYET_ALTIN": gram_altin_tl * 6.60,
}

# 3. Kullanıcının sanal portföyü (adet / miktarlar)
portfoy = {
    "USD": 200.0,
    "EUR": 150.0,
    "CAD": 300.0,
    "GRAM_ALTIN": 5.0,
    "CEYREK_ALTIN": 2.0,
}

# 4. Portföydeki her kalemin TL karşılığını ve toplamı hesapla
toplam_portfoy_tl = 0.0

print("=== SANAL PORTFÖY ÖZETİ ===")
for varlik, adet in portfoy.items():
    birim_tl = birim_fiyatlar[varlik]
    kalem_tl = adet * birim_tl
    toplam_portfoy_tl += kalem_tl
    print(f"{varlik:16s} | Adet: {adet:6.2f} | Birim: {birim_tl:9.2f} TL | Toplam: {kalem_tl:11.2f} TL")

print("-" * 68)
print(f"GENEL PORTFÖY DEĞERİ: {toplam_portfoy_tl:,.2f} TL")