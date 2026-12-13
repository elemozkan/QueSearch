# QueSearch — Video İçinde Görsel & Soru Arama Aracı

Elinizdeki soru fotoğraflarını (ekran görüntüsü veya kamera çekimi) bir klasördeki yüzlerce ders/çözüm videosu içinde **OCR (Optik Karakter Tanıma)** ile otomatik olarak arayan, eşleşen videoları benzerlik skoruyla listeleyen ve gömülü oynatıcıda açan Python masaüstü uygulaması.

## ✨ Özellikler

- **Toplu Soru & Video Tarama:** Tek bir klasördeki tüm soru görsellerini (`.png`, `.jpg`, `.jpeg`) seçilen video arşivinde (`.mp4`, `.avi`, `.mkv`, `.mov`) otomatik arar.
- **Gölge Temizleyici OCR:** OpenCV Adaptive Thresholding ile gölgeli veya telefonla çekilmiş soru fotoğraflarını temizleyip Türkçe Tesseract OCR ile metne çevirir.
- **Dinamik Eşleştirme Barajı:** Kısa sayısal/geometri soruları ile uzun paragraf soruları için kelime sayısına göre otomatik eşik belirler.
- **Erken Çıkış (Early Exit) & Çoklu İş Parçacığı:** `QThread` mimarisi sayesinde tarama sırasında arayüz donmaz; tüm sorular bulunduğunda kalan videoları taramadan işlemi sonlandırır.
- **Gömülü Video Oynatıcı:** Sonuç tablosundan tek tıkla veya çift tıklamayla ilgili videoyu doğrudan uygulama içinde açar.
- **Tek Tıkla `.exe` Paketleme:** `build.bat` ile PyInstaller üzerinden taşınabilir Windows uygulaması üretir.

## 🚀 Kurulum

1. Projeyi bilgisayarına indir:
   ```bash
   git clone [https://github.com/elemozkan/QueSearch.git](https://github.com/elemozkan/QueSearch.git)
   cd QueSearch

1.Gerekli Python kütüphanelerini kur:
pip install -r requirements.txt

2.Tesseract-OCR Kurulumu:
Tesseract OCR (Windows) sürümünü indirip Türkçe (tur) dil paketiyle birlikte proje ana dizinine Tesseract-OCR/ klasörü olarak yerleştir.

💻 Kullanım

python main.py

1.Görsel Klasörü bölümünden aramak istediğin soru fotoğraflarının klasörünü seç.

2.Video Klasörü bölümünden taranacak videoların klasörünü seç.

3.Taramayı Başlat butonuna tıkla. Eşleşen videolar tabloda listelenecektir.

🛠️ Kullanılan Teknolojiler

Python 3

PySide6 (Qt6) — Koyu temalı arayüz ve gömülü medya oynatıcı

OpenCV & NumPy — Video kare çıkarma ve görüntü ön işleme

Tesseract OCR (pytesseract) — Türkçe metin tanıma

PyInstaller — Windows .exe paketleme
