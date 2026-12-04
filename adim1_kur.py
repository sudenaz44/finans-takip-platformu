import requests

# Dolar bazlı kur verisi
url_kur = "https://open.er-api.com/v6/latest/USD"
kur_veri = requests.get(url_kur).json()

dolar_tl = kur_veri["rates"]["TRY"]
# 1 USD kaç EUR ve kaç CAD olduğunu alıp, 1 EUR / 1 CAD kaç TL eder onu buluyoruz
euro_tl = dolar_tl / kur_veri["rates"]["EUR"]
kanada_dolar_tl = dolar_tl / kur_veri["rates"]["CAD"]

# Altın (XAU = Ons Altın) için açık veri denemesi; erişim olmazsa örnek ons değeriyle devam eder
ons_altin_usd = 2650.0  # Yaklaşık/örnek ons değeri (API verirse güncellenir)
try:
    altin_cevap = requests.get("https://api.gold-api.com/price/XAU", timeout=5)
    if altın_cevap.status_code == 200:
        altin_json = altın_cevap.json()
        if "price" in altın_json:
            ons_altin_usd = float(altin_json["price"])
except Exception:
    pass

# 1 Troy Ons = 31.1034768 gram
gram_ons = 31.1034768
gram_altin_tl = (ons_altin_usd / gram_ons) * dolar_tl

# Standart ziynet altınları için yaklaşık gram karşılıkları (has altın bazlı başlangıç hesabı)
ceyrek_altin_tl = gram_altin_tl * 1.60
yarim_altin_tl = gram_altin_tl * 3.20
tam_altin_tl = gram_altin_tl * 6.40
cumhuriyet_altin_tl = gram_altin_tl * 6.60

print(f"Dolar (USD): {dolar_tl:.2f} TL")
print(f"Euro (EUR): {euro_tl:.2f} TL")
print(f"Kanada Doları (CAD): {kanada_dolar_tl:.2f} TL")
print("-" * 35)
print(f"Gram Altın: {gram_altin_tl:.2f} TL")
print(f"Çeyrek Altın (yaklaşık): {ceyrek_altin_tl:.2f} TL")
print(f"Yarım Altın (yaklaşık): {yarim_altin_tl:.2f} TL")
print(f"Tam Altın (yaklaşık): {tam_altin_tl:.2f} TL")
print(f"Cumhuriyet Altını (yaklaşık): {cumhuriyet_altin_tl:.2f} TL")