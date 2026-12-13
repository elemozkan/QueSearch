import os
from pathlib import Path

# ==========================================
# DİZİN VE YOL AYARLARI
# ==========================================
# Proje kök dizinini dinamik olarak alıyoruz (exe olarak çalıştığında da sorunsuz çalışması için)
BASE_DIR = Path(__file__).resolve().parent

# Alt klasör yolları
ASSETS_DIR = BASE_DIR / "assets"
VIDEOS_DIR = BASE_DIR / "videos"
CACHE_DIR = BASE_DIR / "cache"
INDEX_DIR = BASE_DIR / "index"

# Uygulama başlarken gerekli klasörlerin var olduğundan emin olalım
for directory in [ASSETS_DIR, VIDEOS_DIR, CACHE_DIR, INDEX_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ==========================================
# ARAYÜZ (UI) AYARLARI
# ==========================================
APP_NAME = "QueSearch"
APP_VERSION = "1.0.0-MVP"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800

COLORS = {
    "background": "#121212", # Derin siyah/koyu gri (Gözü en az yoran arka plan)
    "surface": "#1E1E1E",    # Grup kutuları için bir tık daha açık siyah (Derinlik katar)
    "primary": "#BD93F9",    # Vurgu rengi (İstersen bunu da değiştirebilirsin)
    "text": "#E0E0E0",       # Saf beyaz yerine kırık beyaz (Okumayı kolaylaştırır)
    "success": "#50FA7B",
    "warning": "#FFB86C",
    "error": "#FF5555",
    "border": "#333333"      # Dikkat dağıtmayan daha koyu ve sade kenarlıklar
}

# ==========================================
# GÖRÜNTÜ İŞLEME VE ARAMA AYARLARI
# ==========================================
# Videodan saniyede kaç frame alınacak (MVP için 1 idealdir)
FRAME_INTERVAL_SEC = 1  

# OpenCV SIFT/ORB Eşleştirme Ayarları
# ORB (Oriented FAST and Rotated BRIEF) ücretsiz ve hızlı olduğu için MVP'de tercih edeceğiz.
ORB_MAX_FEATURES = 1000
MIN_MATCH_COUNT = 15          # Doğru eşleşme sayılması için gereken minimum feature noktası
SIMILARITY_THRESHOLD = 60.0   # Yüzdelik olarak minimum kabul edilebilir benzerlik

# ==========================================
# LOGLAMA AYARLARI
# ==========================================
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
LOG_FILE = BASE_DIR / "app.log"