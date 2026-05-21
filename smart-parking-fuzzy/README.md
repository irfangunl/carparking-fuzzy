# Bulanık Mantık Tabanlı Akıllı Araç Park Asistanı
# Muhammet İrfan Günel
Bu proje, park manevrası sırasında arka mesafe, yan mesafe ve park alanı uzunluğunu değerlendirerek uygun manevra kararını üreten akademik seviyede bir bulanık mantık uygulamasıdır. Streamlit arayüzü üzerinden sensör değerleri canlı değiştirilebilir, Mamdani çıkarım sonucu görülebilir ve 2D park simülasyonu anlık güncellenir.

## Kullanılan Teknolojiler

- Python 3
- scikit-fuzzy
- numpy
- matplotlib
- streamlit
- pandas

## Fuzzy Logic Yaklaşımı

Sistem üç giriş ve bir çıkış değişkeninden oluşur:

- Arka Mesafe Sensörü: 0-300 cm, Yakın / Güvenli / Uzak
- Yan Mesafe Sensörü: 0-200 cm, Çok Yakın / İdeal / Uzak
- Park Alanı Uzunluğu: 3-7 m, Dar / Uygun / Geniş
- Manevra Komutu: 0-100, Sert Fren / Yavaş Manevra / Normal İlerleme

Üyelik fonksiyonlarında `trimf` ve `trapmf` kullanılmıştır. Kural tabanı 17 adet IF-THEN kuralından oluşur. Çıkarım mekanizması Mamdani modelidir; AND işlemleri minimum yöntemiyle, durulaştırma ise centroid yöntemiyle yapılır.

## Kurulum

```bash
cd smart-parking-fuzzy
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Linux/macOS için sanal ortam aktivasyonu:

```bash
source .venv/bin/activate
```

## Kullanım

Sol menüdeki test senaryosu presetleri ile örnek durumlar hızlıca seçilebilir. Ayrıca sliderlar ile arka mesafe, yan mesafe ve park alanı boyutu manuel olarak değiştirilebilir. Ana ekranda:

- 2D park simülasyonu
- Membership function grafikleri
- Aktif kurallar ve aktivasyon yüzdeleri
- Manevra sonucu, risk seviyesi ve centroid değeri
- Test senaryoları

görüntülenir. `▶ Park Et` butonu otomatik park modunu başlatır; araç küçük adımlarla ilerler, fuzzy sistem her adımda yeniden çalışır ve kritik durumda durur.

## Ekran Görüntüleri

Doğrulama sırasında alınan örnek ekran görüntüsü:

![Uygulama ekran görüntüsü](images/app_screenshot.png)

## Proje Yapısı

```text
smart-parking-fuzzy/
│
├── app.py
├── fuzzy_controller.py
├── simulation.py
├── requirements.txt
├── README.md
├── images/
└── report/
```

## Test Senaryoları

| Arka Mesafe | Yan Mesafe | Park Alanı | Beklenen Yorum |
|---:|---:|---:|---|
| 25 cm | 20 cm | 3.7 m | Kritik mesafe ve dar alan nedeniyle sert fren |
| 85 cm | 90 cm | 5.0 m | Kontrollü park için yavaş manevra |
| 230 cm | 165 cm | 6.5 m | Geniş alan ve rahat mesafelerle normal ilerleme |
| 145 cm | 35 cm | 5.4 m | Yan mesafe düşük olduğu için dikkatli manevra |
| 60 cm | 130 cm | 4.3 m | Arka mesafe sınırda ve alan dar; riskli karar |

