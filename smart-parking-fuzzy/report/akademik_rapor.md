# Bulanık Mantık Tabanlı Akıllı Araç Park Asistanı ve 2D Park Simülasyonu

## 1. Giriş

Araç park etme süreci, sürücünün çevresel mesafeleri doğru yorumlamasını ve güvenli manevra kararları vermesini gerektirir. Gerçek dünyada bu kararlar çoğu zaman kesin sınırlar yerine "yakın", "güvenli" veya "dar" gibi belirsiz kavramlarla ifade edilir. Bu nedenle bulanık mantık, park asistanı gibi belirsizlik içeren kontrol problemleri için uygun bir yöntemdir.

## 2. Problem Tanımı

Bu projede arka mesafe sensörü, yan mesafe sensörü ve park alanı uzunluğu kullanılarak araç için uygun manevra komutu üretilmektedir. Amaç, kritik durumlarda frenleme, kontrollü durumlarda yavaş manevra ve güvenli durumlarda normal ilerleme kararı verebilen bir sistem oluşturmaktır.

## 3. Bulanık Mantık Teorisi

Bulanık mantık, klasik doğru/yanlış mantığının aksine üyelik derecelerini 0 ile 1 arasında ifade eder. Bir değer aynı anda birden fazla kümeye farklı derecelerde ait olabilir. Bu yaklaşım, insan karar verme biçimine daha yakın sonuçlar üretir.

## 4. Sistem Tasarımı

Sistem üç giriş ve bir çıkış değişkeninden oluşur. Girişler arka mesafe, yan mesafe ve park alanı uzunluğudur. Çıkış değişkeni manevra komutudur. Streamlit arayüzü kullanıcı girdilerini alır, fuzzy kontrolcü sonucu hesaplar ve matplotlib tabanlı simülasyon/grafikleri gösterir.

## 5. Üyelik Fonksiyonları

Arka mesafe 0-300 cm aralığında Yakın, Güvenli ve Uzak kümeleriyle tanımlanmıştır. Yan mesafe 0-200 cm aralığında Çok Yakın, İdeal ve Uzak kümelerine ayrılmıştır. Park alanı 3-7 metre aralığında Dar, Uygun ve Geniş kümeleriyle modellenmiştir. Manevra komutu 0-100 aralığında Sert Fren, Yavaş Manevra ve Normal İlerleme kümelerinden oluşur. Üyelik fonksiyonlarında üçgensel (`trimf`) ve yamuksal (`trapmf`) fonksiyonlar kullanılmıştır.

## 6. Kural Tabanı

Kural tabanı 17 adet IF-THEN kuralından oluşur. Örnek olarak, arka mesafe yakın ve yan mesafe çok yakınsa sistem Sert Fren üretir. Arka mesafe güvenli, yan mesafe ideal ve park alanı uygunsa Yavaş Manevra önerilir. Arka mesafe uzak, yan mesafe uzak ve park alanı genişse Normal İlerleme kararı verilir.

## 7. Çıkarım Mekanizması

Projede Mamdani çıkarım sistemi kullanılmıştır. Kurallarda AND operatörü minimum yöntemiyle hesaplanmıştır. Her kuralın aktivasyon derecesi belirlenmiş ve çıkış kümeleri bu aktivasyon derecesine göre kırpılmıştır.

## 8. Durulaştırma

Çıkış kümeleri aggregate edildikten sonra centroid yöntemiyle tek bir sayısal değer elde edilir. Bu değer hem sayısal çıktı hem de baskın üyelik derecesine göre dilsel manevra komutu olarak gösterilir.

## 9. Python Uygulaması

Uygulama `fuzzy_controller.py`, `simulation.py` ve `app.py` dosyalarına ayrılmıştır. Kontrolcü dosyası üyelik fonksiyonlarını, kural tabanını ve hesaplamaları içerir. Simülasyon dosyası matplotlib ile 2D görselleri üretir. Streamlit arayüzü kullanıcı etkileşimini sağlar.

## 10. 2D Simülasyon

Simülasyon bölümünde araç üstten görünümle dikdörtgen olarak çizilir. Park alanı, yol çizgileri, sensör mesafeleri ve risk renkleri görselleştirilir. Risk güvenliyse araç yeşil, riskliyse sarı, kritikse kırmızı gösterilir. Slider değiştikçe araç konumu ve rengi güncellenir.

## 11. Test Sonuçları

| Arka Mesafe | Yan Mesafe | Park Alanı | Sonuç Yorumu |
|---:|---:|---:|---|
| 25 cm | 20 cm | 3.7 m | Kritik mesafe nedeniyle sert fren beklenir. |
| 85 cm | 90 cm | 5.0 m | Kontrollü yavaş manevra beklenir. |
| 230 cm | 165 cm | 6.5 m | Normal ilerleme beklenir. |
| 145 cm | 35 cm | 5.4 m | Yan mesafe düşük olduğu için riskli/yavaş karar beklenir. |
| 60 cm | 130 cm | 4.3 m | Arka mesafe düşük ve alan sınırlı olduğu için dikkatli karar beklenir. |

## 12. Sonuç ve Değerlendirme

Geliştirilen sistem, park sırasında sensör verilerini bulanık mantık ile yorumlayarak insan benzeri kararlar üretebilmektedir. Sistem belirsiz durumlarda keskin eşikler yerine kademeli karar verir. Streamlit arayüzü ve 2D simülasyon sayesinde karar süreci görsel olarak anlaşılır hale getirilmiştir.

## 13. Güçlü ve Zayıf Yönler

Sistemin güçlü yönleri; kararların açıklanabilir olması, aktif kuralların kullanıcıya gösterilmesi, üyelik fonksiyonlarının grafiklerle izlenebilmesi ve farklı sensör değerlerine anlık tepki verebilmesidir. Bu özellikler bulanık mantık tabanlı sistemlerin eğitim ve prototip geliştirme süreçlerinde anlaşılır olmasını sağlar.

Sistemin zayıf yönleri; gerçek araç dinamiği, direksiyon açısı, hız, ivme, kamera verisi ve engel algılama gibi gelişmiş bileşenleri içermemesidir. Simülasyon 2D ve basitleştirilmiş bir modeldir. Bu nedenle gerçek otonom park sistemlerinin tüm fiziksel karmaşıklığını temsil etmez.

## 14. Güncel Yaklaşımlarla Kıyaslama

Güncel otonom park sistemlerinde kamera, lidar, ultrasonik sensörler, derin öğrenme, yol planlama algoritmaları ve kapalı çevrim kontrol yöntemleri birlikte kullanılır. Bu proje ise daha açıklanabilir ve eğitim amaçlı bir bulanık kontrolcü yaklaşımı sunar. Makine öğrenmesi tabanlı yöntemler büyük veriyle daha karmaşık kararlar öğrenebilirken, bulanık mantık sistemleri az veriyle, uzman bilgisine dayalı ve yorumlanabilir karar mekanizması kurmak için avantajlıdır.

## 15. Kaynakça

- Zadeh, L. A. (1965). Fuzzy Sets. Information and Control.
- Ross, T. J. (2010). Fuzzy Logic with Engineering Applications.
- scikit-fuzzy Documentation.
- Streamlit Documentation.
