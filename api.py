import sqlite3
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests

app = FastAPI(title="Finans Takip API")

# Tarayıcıdan gelen isteklerin engellenmemesi için CORS izni
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class PortfoyEkleModel(BaseModel):
    varlik: str
    adet: float


def veritabani_hazirla():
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

    imlec.execute("""
    CREATE TABLE IF NOT EXISTS kullanici_portfoy (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        varlik TEXT UNIQUE,
        adet REAL
    )
    """)

    baglanti.commit()
    baglanti.close()


veritabani_hazirla()


def güncel_fiyatlari_getir(kaydet: bool = False):
    url_kur = "https://open.er-api.com/v6/latest/USD"
    kur_veri = requests.get(url_kur, timeout=5).json()

    dolar_tl = kur_veri["rates"]["TRY"]
    euro_tl = dolar_tl / kur_veri["rates"]["EUR"]
    kanada_dolar_tl = dolar_tl / kur_veri["rates"]["CAD"]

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
    ceyrek_altin_tl = gram_altin_tl * 1.60
    yarim_altin_tl = gram_altin_tl * 3.20
    tam_altin_tl = gram_altin_tl * 6.40
    cumhuriyet_altin_tl = gram_altin_tl * 6.60

    if kaydet:
        baglanti = sqlite3.connect("finans.db")
        imlec = baglanti.cursor()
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
        baglanti.close()

    return {
        "USD": round(dolar_tl, 2),
        "EUR": round(euro_tl, 2),
        "CAD": round(kanada_dolar_tl, 2),
        "GRAM_ALTIN": round(gram_altin_tl, 2),
        "CEYREK_ALTIN": round(ceyrek_altin_tl, 2),
        "YARIM_ALTIN": round(yarim_altin_tl, 2),
        "TAM_ALTIN": round(tam_altin_tl, 2),
        "CUMHURIYET_ALTIN": round(cumhuriyet_altin_tl, 2),
    }


@app.get("/")
def ana_sayfa():
    return {"mesaj": "Finans Takip API calisiyor!"}


@app.get("/kurlar")
def kurlar(kaydet: bool = False):
    return güncel_fiyatlari_getir(kaydet=kaydet)


@app.get("/portfoy")
def portfoy_ozeti():
    fiyatlar = güncel_fiyatlari_getir(kaydet=False)
    baglanti = sqlite3.connect("finans.db")
    imlec = baglanti.cursor()
    imlec.execute("SELECT varlik, adet FROM kullanici_portfoy ORDER BY id ASC")
    kayitlar = imlec.fetchall()
    baglanti.close()

    detay = []
    toplam_tl = 0.0
    for varlik, adet in kayitlar:
        if varlik in fiyatlar and adet > 0:
            birim = fiyatlar[varlik]
            tutar = round(adet * birim, 2)
            toplam_tl += tutar
            detay.append({
                "varlik": varlik,
                "adet": adet,
                "birim_tl": birim,
                "toplam_tl": tutar,
            })

    return {
        "kalemler": detay,
        "genel_toplam_tl": round(toplam_tl, 2),
    }


@app.post("/portfoy/ekle")
def portfoy_ekle(item: PortfoyEkleModel):
    varlik = item.varlik.strip().upper()
    if item.adet <= 0:
        return {"ok": False, "mesaj": "Adet 0'dan buyuk olmali."}

    baglanti = sqlite3.connect("finans.db")
    imlec = baglanti.cursor()
    imlec.execute("SELECT adet FROM kullanici_portfoy WHERE varlik = ?", (varlik,))
    mevcut = imlec.fetchone()

    if mevcut:
        yeni_adet = mevcut[0] + item.adet
        imlec.execute("UPDATE kullanici_portfoy SET adet = ? WHERE varlik = ?", (yeni_adet, varlik))
    else:
        imlec.execute("INSERT INTO kullanici_portfoy (varlik, adet) VALUES (?, ?)", (varlik, item.adet))

    baglanti.commit()
    baglanti.close()
    return {"ok": True, "mesaj": "Eklendi"}


@app.delete("/portfoy/sil/{varlik}")
def portfoy_sil(varlik: str):
    baglanti = sqlite3.connect("finans.db")
    imlec = baglanti.cursor()
    imlec.execute("DELETE FROM kullanici_portfoy WHERE varlik = ?", (varlik.strip().upper(),))
    baglanti.commit()
    baglanti.close()
    return {"ok": True}


@app.get("/gecmis")
def gecmis_kayitlar():
    baglanti = sqlite3.connect("finans.db")
    baglanti.row_factory = sqlite3.Row
    imlec = baglanti.cursor()
    imlec.execute("SELECT * FROM fiyat_gecmisi ORDER BY id DESC LIMIT 20")
    satirlar = [dict(row) for row in imlec.fetchall()]
    baglanti.close()
    return {"kayitlar": satirlar}