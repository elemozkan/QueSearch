@echo off
TITLE QueSearch - Exe Paketleme Araci
COLOR 0A

ECHO ==================================================
ECHO QueSearch - PyInstaller Paketleme Basliyor...
ECHO ==================================================
ECHO.

:: Python ve pip/pyinstaller kontrolu
python --version >nul 2>&1
if %errorlevel% neq 0 (
    COLOR 0C
    ECHO [HATA] Sistemde Python bulunamadi! Lutfen Python'u tekrar kurun ve PATH eklediginizden emin olun.
    PAUSE
    exit /b 1
)

ECHO [+] PyInstaller paketinin kurulu oldugundan emin olunuyor...
python -m pip install pyinstaller --upgrade >nul 2>&1

ECHO [+] Onceki build kalintilari temizleniyor...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.spec del /f /q *.spec

ECHO [+] Tek dosya (Standalone EXE) paketleniyor. Lutfen bekleyin...
:: --onefile: Tek bir .exe dosyasi olusturur
:: --noconsole: Arka planda siyah CMD penceresi acilmasini engeller (Sadece GUI calisir)
:: --clean: Onbellekleri temizleyerek derler
:: --name: Exe dosyasinin adini belirler
:: --icon: Exe dosyasina ozel ikon ekler (Not: .ico kullanilmasi Windows icin zorunludur)
python -m PyInstaller --onefile --noconsole --clean --name "QueSearch" --icon="assets\app_icon.ico" main.py

ECHO.
ECHO [+] Tesseract-OCR klasoru tasinabilirlik icin dist dizinine kopyalaniyor...
if exist "Tesseract-OCR" (
    xcopy /E /I /Y "Tesseract-OCR" "dist\Tesseract-OCR" >nul
    ECHO [+] Kopyalama basarili.
) else (
    COLOR 0E
    ECHO [UYARI] Ana dizinde Tesseract-OCR klasoru bulunamadi! 
    ECHO Exe dosyasinin calismasi icin bunu dist klasorune manuel eklemeniz gerekecek.
    COLOR 0A
)

ECHO.
ECHO ==================================================
ECHO Paketleme Basariyla Tamamlandi!
ECHO ==================================================
ECHO Olusturulan QueSearch.exe dosyasini ve Tesseract-OCR klasorunu 'dist' klasoru icinde bulabilirsin.
ECHO O klasoru zipleyip kime gonderirsen gonder, tiklayip calistirabilir!
ECHO.
PAUSE