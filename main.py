import sys
import ctypes
import logging
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

# GUI modülünü çağırıyoruz
from gui import MainWindow
import config

# Ana loglama ayarını başlat
logging.basicConfig(
    filename=config.LOG_FILE,
    level=logging.INFO,
    format=config.LOG_FORMAT
)
logger = logging.getLogger(__name__)

def main():
    """Uygulamanın ana giriş noktası (Entry Point)."""
    try:
        # --- 1. WINDOWS GÖREV ÇUBUĞU GRUPLAMA HİLESİ ---
        # Windows'a "Ben sıradan bir Python betiği değilim, özel bir uygulamayım" diyoruz.
        if sys.platform == 'win32':
            myappid = 'elem.sorubulucu.app.1.0'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

        logger.info("==================================================")
        logger.info(f"{config.APP_NAME} v{config.APP_VERSION} başlatılıyor...")
        logger.info("==================================================")

        # PySide6 uygulaması başlatılıyor
        app = QApplication(sys.argv)
        
        # --- 2. GLOBAL GÖREV ÇUBUĞU İKONU ---
        # İkonu sadece ana pencereye değil, tüm uygulamaya (görev çubuğu dahil) atıyoruz.
        icon_path = str(config.ASSETS_DIR / "app_icon.ico")
        app.setWindowIcon(QIcon(icon_path))
        
        # Ana penceremizi oluşturuyoruz
        window = MainWindow()
        window.show()

        # Uygulama döngüsünü (Event Loop) başlatıyoruz ve kapanana kadar beklemesini sağlıyoruz
        exit_code = app.exec()
        
        logger.info("Uygulama normal şekilde kapatıldı.")
        sys.exit(exit_code)

    except Exception as e:
        logger.critical(f"Kritik çökme hatası: {str(e)}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()