import sys
import logging
from pathlib import Path
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QLineEdit, QPushButton, QFileDialog, 
                               QProgressBar, QTextEdit, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QGroupBox, QMessageBox, QAbstractItemView)
from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QIcon

# Proje bileşenlerini dahil ediyoruz
import config
from workers import SearchWorker
from player import VideoPlayerDialog

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.init_ui()

    def init_ui(self):
        """Arayüz bileşenlerini ve düzenini oluşturur."""
        self.setWindowTitle(f"{config.APP_NAME} - {config.APP_VERSION}")
        self.resize(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)

        # --- YENİ İKON KODU ---
        icon_path = str(config.ASSETS_DIR / "app_icon.ico")
        self.setWindowIcon(QIcon(icon_path))
        
        # Global Koyu Tema Stil Şablonu (QSS)
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {config.COLORS['background']};
            }}
            QWidget {{
                color: {config.COLORS['text']};
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
            }}
            QGroupBox {{
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
                margin-top: 15px;
                padding-top: 15px;
                font-weight: bold;
                background-color: {config.COLORS['surface']};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 10px;
                left: 10px;
            }}
            QLineEdit {{
                background-color: {config.COLORS['background']};
                border: 1px solid {config.COLORS['border']};
                border-radius: 6px;
                padding: 6px 10px;
                color: {config.COLORS['text']};
            }}
            QLineEdit:focus {{
                border: 1px solid {config.COLORS['primary']};
            }}
            QPushButton {{
                background-color: {config.COLORS['border']};
                border: none;
                border-radius: 6px;
                padding: 7px 15px;
                font-weight: bold;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background-color: {config.COLORS['primary']};
                color: {config.COLORS['background']};
            }}
            QPushButton:disabled {{
                background-color: #343746;
                color: #6272A4;
            }}
            QProgressBar {{
                border: 1px solid {config.COLORS['border']};
                border-radius: 6px;
                text-align: center;
                background-color: {config.COLORS['background']};
                font-weight: bold;
                height: 20px;
            }}
            QProgressBar::chunk {{
                background-color: {config.COLORS['primary']};
                border-radius: 5px;
            }}
            QTableWidget {{
                background-color: {config.COLORS['background']};
                border: 1px solid {config.COLORS['border']};
                gridline-color: {config.COLORS['border']};
                border-radius: 6px;
                alternate-background-color: #21222C;
            }}
            QHeaderView::section {{
                background-color: {config.COLORS['surface']};
                color: {config.COLORS['text']};
                padding: 6px;
                border: 1px solid {config.COLORS['border']};
                font-weight: bold;
            }}
            QTextEdit {{
                background-color: {config.COLORS['background']};
                border: 1px solid {config.COLORS['border']};
                border-radius: 6px;
                font-family: 'Consolas', monospace;
                font-size: 12px;
            }}
        """)

        # Ana Merkezi Widget ve Dikey Düzenleyici
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)

        # =================================================================
        # 1. GİRİŞ SEÇİM ALANI (GROUPBOX)
        # =================================================================
        input_group = QGroupBox("Girdi Ayarları")
        input_layout = QVBoxLayout(input_group)
        
        # Soru Görseli Seçimi
        img_layout = QHBoxLayout()
        img_layout.addWidget(QLabel("Görsel Klasörü:", minimumWidth=130)) # Yazı değişti
        self.txt_img_path = QLineEdit()
        self.txt_img_path.setPlaceholderText("İçinde aranacak soruların bulunduğu klasörü seçin...") # Yazı değişti
        self.btn_browse_img = QPushButton("Klasör Seç") # Buton ismi değişti
        self.btn_browse_img.clicked.connect(self.browse_image)
        img_layout.addWidget(self.txt_img_path)
        img_layout.addWidget(self.btn_browse_img)
        input_layout.addLayout(img_layout)

        # Video Klasörü Seçimi
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("Video Klasörü:", minimumWidth=130))
        self.txt_dir_path = QLineEdit()
        self.txt_dir_path.setPlaceholderText("İçinde arama yapılacak videoların klasörünü seçin")
        self.btn_browse_dir = QPushButton("Klasör Seç")
        self.btn_browse_dir.clicked.connect(self.browse_folder)
        dir_layout.addWidget(self.txt_dir_path)
        dir_layout.addWidget(self.btn_browse_dir)
        input_layout.addLayout(dir_layout)
        
        main_layout.addWidget(input_group)

        # =================================================================
        # 2. KONTROL VE İLERLEME ALANI
        # =================================================================
        control_layout = QHBoxLayout()
        self.btn_start = QPushButton("Taramayı Başlat")
        self.btn_start.setStyleSheet(f"background-color: {config.COLORS['success']}; color: #1E1E2E;")
        self.btn_start.clicked.connect(self.start_search)
        
        self.btn_cancel = QPushButton("İptal Et")
        self.btn_cancel.setStyleSheet(f"background-color: {config.COLORS['error']}; color: #F8F8F2;")
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self.cancel_search)
        
        control_layout.addWidget(self.btn_start)
        control_layout.addWidget(self.btn_cancel)
        main_layout.addLayout(control_layout)

        # Durum ve İlerleme Göstergeleri
        self.lbl_status = QLabel("Durum: Hazır")
        main_layout.addWidget(self.lbl_status)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        main_layout.addWidget(self.progress_bar)

        # =================================================================
        # 3. SONUÇLAR VE LOGLAR (YAN YANA VEYA ALT ALTA - ALT ALTA MVP İÇİN UYGUNDUR)
        # =================================================================
        # Sonuç Tablosu
        table_group = QGroupBox("Eşleşen Sonuçlar")
        table_layout = QVBoxLayout(table_group)
        
        self.table_results = QTableWidget(0, 5)
        self.table_results.setHorizontalHeaderLabels(["Bulunan Soru", "Video Adı", "Geçtiği Süre", "Benzerlik", "Aksiyon"])
        self.table_results.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table_results.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table_results.setAlternatingRowColors(True)
        
        # Tablo sütun genişliklerini otomatik ayarla
        header = self.table_results.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        
        # Çift tıklama ile videoyu açma özelliği
        self.table_results.itemDoubleClicked.connect(self.on_table_double_click)
        
        table_layout.addWidget(self.table_results)
        main_layout.addWidget(table_group, stretch=2)

        # Log Konsolu
        log_group = QGroupBox("İşlem Logları")
        log_layout = QVBoxLayout(log_group)
        self.txt_logs = QTextEdit()
        self.txt_logs.setReadOnly(True)
        log_layout.addWidget(self.txt_logs)
        main_layout.addWidget(log_group, stretch=1)

        self.log_message("Uygulama başarıyla başlatıldı. Görsel ve klasör seçimi yapabilirsiniz.")

    # =================================================================
    # BUTON AKSİYONLARI (SLOTS)
    # =================================================================
    def browse_image(self):
        # Artık dosya değil, doğrudan klasör seçtiriyoruz
        dir_path = QFileDialog.getExistingDirectory(self, "Hedef Görsellerin Klasörünü Seç", "")
        if dir_path:
            self.txt_img_path.setText(dir_path)
            self.log_message(f"Hedef soru klasörü seçildi: {dir_path}")

    def browse_folder(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Video Klasörü Seç", "")
        if dir_path:
            self.txt_dir_path.setText(dir_path)
            self.log_message(f"Video klasörü seçildi: {dir_path}")

    def log_message(self, text: str):
        """Arayüzdeki log ekranına ve app.log dosyasına güvenli şekilde kayıt ekler."""
        self.txt_logs.append(text)
        # Otomatik aşağı kaydır
        self.txt_logs.ensureCursorVisible()
        logger.info(text)

    def start_search(self):
        img_path = self.txt_img_path.text().strip()
        dir_path = self.txt_dir_path.text().strip()

        if not img_path or not dir_path:
            QMessageBox.warning(self, "Eksik Bilgi", "Lütfen hem hedef görseli hem de video klasörünü seçin.")
            return

        # Temizlik işlemleri
        self.table_results.setRowCount(0)
        self.progress_bar.setValue(0)
        
        # Arayüz elemanlarını kilitle/aç
        self.btn_start.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self.btn_browse_img.setEnabled(False)
        self.btn_browse_dir.setEnabled(False)

        # Thread (Worker) Başlatma
        self.worker = SearchWorker(img_path, dir_path)
        
        # Sinyalleri fonksiyonlara bağlıyoruz
        self.worker.progress_video_changed.connect(self.on_video_changed)
        self.worker.progress_frame_updated.connect(self.on_frame_progress)
        self.worker.result_found.connect(self.on_result_found)
        self.worker.finished_search.connect(self.on_search_finished)
        self.worker.error_occurred.connect(self.on_search_error)
        self.worker.cancelled_search.connect(self.on_search_cancelled)
        
        self.worker.start()

    def cancel_search(self):
        if self.worker and self.worker.isRunning():
            self.lbl_status.setText("Durum: İptal ediliyor...")
            self.worker.cancel()

    # =================================================================
    # THREAD HABERLEŞME SLOTLARI (WORKER SIGNALS)
    # =================================================================
    @Slot(str, int, int)
    def on_video_changed(self, video_name: str, current: int, total: int):
        msg = f"[{current}/{total}] Taranıyor: {video_name}"
        self.lbl_status.setText(msg)
        self.log_message(msg)

    @Slot(int)
    def on_frame_progress(self, percent: int):
        self.progress_bar.setValue(percent)

    @Slot(dict)
    def on_result_found(self, result: dict):
        total_seconds = int(result["timestamp"])
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        time_str = f"{minutes:02d}:{seconds:02d}"

        row_position = self.table_results.rowCount()
        self.table_results.insertRow(row_position)

        # Tabloya Target Name (Bulunan Soru) kolonunu ekledik
        item_target = QTableWidgetItem(result["target_name"])
        item_video = QTableWidgetItem(result["video_name"])
        item_time = QTableWidgetItem(time_str)
        item_score = QTableWidgetItem(f"%{result['similarity']}")
        
        item_time.setTextAlignment(Qt.AlignCenter)
        item_score.setTextAlignment(Qt.AlignCenter)

        # Kolon indekslerini 0, 1, 2, 3, 4 olarak sırayla diziyoruz
        self.table_results.setItem(row_position, 0, item_target)
        self.table_results.setItem(row_position, 1, item_video)
        self.table_results.setItem(row_position, 2, item_time)
        self.table_results.setItem(row_position, 3, item_score)

        btn_open = QPushButton("Videoyu Aç")
        btn_open.clicked.connect(lambda checked=False, p=result["video_path"], t=result["timestamp"]: self.play_video(p, t))
        self.table_results.setCellWidget(row_position, 4, btn_open) # Buton artık 4. indekste
        
        item_target.setData(Qt.UserRole, result)

        self.log_message(f"★ {result['target_name']} bulundu! (Video: {result['video_name']}, Süre: {time_str}, Skor: %{result['similarity']})")


    def play_video(self, video_path: str, timestamp_sec: float):
        """Gömülü oynatıcı dialog penceresini açar."""
        self.log_message(f"Video oynatılıyor: {Path(video_path).name} -> {int(timestamp_sec)}s")
        player_dialog = VideoPlayerDialog(video_path, timestamp_sec, self)
        player_dialog.exec()

    def on_table_double_click(self, item):
        """Tablodaki satıra çift tıklandığında ilgili videoyu tetikler."""
        # İlk sütundaki item'dan gizlediğimiz veriyi geri alıyoruz
        first_column_item = self.table_results.item(item.row(), 0)
        result_data = first_column_item.data(Qt.UserRole)
        if result_data:
            self.play_video(result_data["video_path"], result_data["timestamp"])

    @Slot(list)
    def on_search_finished(self, all_results: list):
        self.log_message(f"Arama işlemi tamamlandı. Toplam {len(all_results)} video eşleşti.")
        self.reset_ui_controls()
        self.lbl_status.setText("Durum: Tamamlandı")
        self.progress_bar.setValue(100)
        QMessageBox.information(self, "Bitti", f"Tarama bitti! Toplam {len(all_results)} sonuç bulundu.")

    @Slot()
    def on_search_cancelled(self):
        self.log_message("Tarama kullanıcı isteğiyle yarıda kesildi.")
        self.reset_ui_controls()
        self.lbl_status.setText("Durum: İptal Edildi")
        self.progress_bar.setValue(0)

    @Slot(str)
    def on_search_error(self, error_msg: str):
        self.log_message(f"HATA: {error_msg}")
        self.reset_ui_controls()
        self.lbl_status.setText("Durum: Hata Oluştu")
        QMessageBox.critical(self, "Hata", error_msg)

    def reset_ui_controls(self):
        """Arama bitince buton durumlarını varsayılana getirir."""
        self.btn_start.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.btn_browse_img.setEnabled(True)
        self.btn_browse_dir.setEnabled(True)
        if self.worker:
            self.worker.deleteLater()
            self.worker = None