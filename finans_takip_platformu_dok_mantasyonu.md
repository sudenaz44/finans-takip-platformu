# 💸 Proje 1: Döviz, Altın ve Finans Takip Platformu

Bu proje, harici finans API'lerinden canlı döviz ve altın verilerini çeken, verileri SQLite veritabanında saklayan, FastAPI ile kendi sunucu (backend) mimarisini kuran ve modern bir web arayüzü üzerinden kullanıcıya sanal portföy ve geçmiş fiyat grafikleri sunan tam kapsamlı (Full-Stack) bir başlangıç seviyesi finans uygulamasıdır.

---

## 🏗️ Sistem Mimarisi ve İş Akışı

Sistem temelde **Mutfak (Backend & Veritabanı)**, **Garson (API)** ve **Vitrin (Frontend)** olmak üzere üç ana katmandan oluşur:

```text
[ Dış Finans API'leri ]  (Döviz & Ons Altın Verileri)
          │
          ▼  (1. HTTP GET İsteği & JSON Okuma)
[ Python & FastAPI Sunucusu (api.py) ]
          │
          ├──► (2. Hesaplama: Gram, Çeyrek, Yarım, Tam, Cumhuriyet Altını)
          │
          ├──► (3. Kayıt & Okuma) ──► [ SQLite Veritabanı (finans.db) ]
          │                               ├── fiyat_gecmisi (Tablo)
          │                               └── kullanici_portfoy (Tablo)
          ▼  (4. Kendi Endpoint'lerimiz: /kurlar, /portfoy, /gecmis)
[ Web Arayüzü (index.html - HTML/CSS/JS) ]
          │
          └──► (5. Kullanıcı Etkileşimi & Otomatik Yenileme)
                 ├── Canlı Kur Kartları
                 ├── Hızlı Döviz/Altın Hesaplayıcı
                 ├── Dinamik Sanal Portföy Yönetimi (Ekle/Sil)
                 └── Geçmiş Fiyat Grafiği (Canvas API)
```

---

## 🚀 Özellikler

* **Canlı Piyasa Takibi:** Dolar (USD), Euro (EUR), Kanada Doları (CAD) ve Ons altın üzerinden hesaplanan Gram, Çeyrek, Yarım, Tam ve Cumhuriyet altını fiyatları.
* **Hızlı Hesaplayıcı:** Seçilen herhangi bir döviz veya altın biriminin istenen adetteki anlık TL karşılığını hesaplama.
* **Sanal Portföy Yönetimi:** Kullanıcının kendi varlıklarını ekleyip silebildiği, veritabanında kalıcı olarak saklanan ve anlık kurlarla toplam portföy değerini hesaplayan sistem.
* **Geçmiş Fiyat Grafiği:** Veritabanına kaydedilen zaman damgalı veriler üzerinden çizilen interaktif fiyat değişim grafiği.
* **Otomatik Güncelleme:** Arka planda belirli aralıklarla verileri tazeleyip veritabanına işleyen periyodik yapı.

---

## 🛠️ Kullanılan Teknolojiler

* **Backend (Sunucu & İş Mantığı):** Python, FastAPI, Uvicorn, Requests
* **Veritabanı:** SQLite (`finans.db`)
* **Frontend (Arayüz):** HTML5, CSS3, Vanilla JavaScript, HTML5 Canvas API

---

## 📁 Proje Klasör Yapısı

```text
finans_projesi/
├── adim1_kur.py          # İlk API isteği ve JSON okuma denemesi
├── adim3_hesaplama.py    # Kur hesaplama ve günlük özet mantığı
├── adim4_veritabani.py   # SQLite veritabanı bağlantısı ve kayıt işlemleri
├── adim5_portfoy.py      # Sanal portföy hesaplama algoritması
├── api.py                # FastAPI sunucusu ve tüm API endpoint'leri
├── index.html            # Web sitesi arayüzü ve grafik motoru
├── finans.db             # SQLite veritabanı dosyası
└── README.md             # Proje dokümantasyonu
```

---

## ⚙️ Kurulum ve Çalıştırma Adımları

Projeyi bilgisayarınızda çalıştırmak için şu adımları izleyin:

1. **Gerekli Kütüphaneleri Yükleyin:**
   Terminal ekranını açın ve aşağıdaki komutu çalıştırın:
   ```bash
   pip install fastapi uvicorn requests
   ```

2. **API Sunucusunu Başlatın:**
   Proje klasörünün içindeyken terminale şu komutu yazın:
   ```bash
   uvicorn api:app --reload
   ```
   *Sunucu `http://127.0.0.1:8000` adresinde çalışmaya başlayacaktır.*

3. **Web Arayüzünü Açın:**
   Klasör içerisindeki `index.html` dosyasına çift tıklayarak tarayıcınızda açın.