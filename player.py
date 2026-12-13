import logging
from pathlib import Path
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QSlider, QLabel, QStyle)
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtCore import QUrl, Qt

logger = logging.getLogger(__name__)

class VideoPlayerDialog(QDialog):
    """
    Uygulama içine gömülü, belirli bir saniyeden başlatılabilen mini video oynatıcı arayüzü.
    """
    def __init__(self, video_path: str, timestamp_sec: float, parent=None):
        super().__init__(parent)
        self.video_path = video_path
        
        # Saniyeyi milisaniyeye çeviriyoruz (QMediaPlayer ms cinsinden çalışır)
        self.timestamp_ms = int(timestamp_sec * 1000)
        
        # Pencere ayarları
        video_name = Path(video_path).name
        self.setWindowTitle(f"Video Oynatıcı - {video_name}")
        self.resize(800, 600)
        
        # Ana Düzen (Layout)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        
        # 1. Video Gösterme Alanı (Video Widget)
        self.video_widget = QVideoWidget()
        self.layout.addWidget(self.video_widget, stretch=1)
        
        # 2. Kontrol Çubuğu Alanı
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(10, 10, 10, 10)
        
        # Oynat / Duraklat Butonu (İkonu sistemden otomatik alır)
        self.play_btn = QPushButton()
        self.play_btn.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
        self.play_btn.clicked.connect(self.toggle_playback)
        controls_layout.addWidget(self.play_btn)
        
        # İlerleme Çubuğu (Slider)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.sliderMoved.connect(self.set_position)
        controls_layout.addWidget(self.slider)
        
        # Zaman Etiketi (00:00 / 00:00 formatı)
        self.time_label = QLabel("00:00 / 00:00")
        controls_layout.addWidget(self.time_label)
        
        self.layout.addLayout(controls_layout)
        
        # 3. Medya Oynatıcı (Player) Ayarları
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        
        self.player.setAudioOutput(self.audio_output)
        self.player.setVideoOutput(self.video_widget)
        
        # Sinyal-Slot bağlantıları (Slider ve süreyi güncellemek için)
        self.player.positionChanged.connect(self.position_changed)
        self.player.durationChanged.connect(self.duration_changed)
        self.player.playingChanged.connect(self.update_play_button)
        
        # Video yüklendiğinde hedef saniyeye atlamak için durumu dinliyoruz
        self.player.mediaStatusChanged.connect(self.handle_media_status)
        
        # Videoyu yükle ve oynat
        self.load_and_play()

    def load_and_play(self):
        """Video dosyasını QUrl'e çevirip oynatıcıya yükler."""
        file_url = QUrl.fromLocalFile(self.video_path)
        self.player.setSource(file_url)
        self.player.play()

    def handle_media_status(self, status):
        """Video hafızaya yüklendiği an hedef saniyeye (timestamp_ms) atlar."""
        if status == QMediaPlayer.MediaStatus.LoadedMedia:
            if self.timestamp_ms > 0:
                self.player.setPosition(self.timestamp_ms)
            
            # Sadece ilk yüklemede atlaması için bağlantıyı koparıyoruz
            self.player.mediaStatusChanged.disconnect(self.handle_media_status)

    def toggle_playback(self):
        """Oynat/Duraklat butonunun işlevi."""
        if self.player.isPlaying():
            self.player.pause()
        else:
            self.player.play()

    def update_play_button(self, is_playing):
        """Video oynarken veya durduğunda butondaki ikonu değiştirir."""
        if is_playing:
            self.play_btn.setIcon(self.style().standardIcon(QStyle.SP_MediaPause))
        else:
            self.play_btn.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))

    def position_changed(self, position):
        """Video oynarken slider'ı ve zaman etiketini günceller."""
        self.slider.setValue(position)
        self.update_time_label()

    def duration_changed(self, duration):
        """Videonun toplam süresi bulunduğunda slider'ın sınırlarını ayarlar."""
        self.slider.setRange(0, duration)
        self.update_time_label()

    def set_position(self, position):
        """Kullanıcı slider'ı sürüklediğinde videoyu o saniyeye sardırır."""
        self.player.setPosition(position)

    def update_time_label(self):
        """Milisaniyeleri okunabilir MM:SS / MM:SS formatına çevirir."""
        current = self.player.position() // 1000
        total = self.player.duration() // 1000
        
        current_str = f"{current // 60:02d}:{current % 60:02d}"
        total_str = f"{total // 60:02d}:{total % 60:02d}"
        
        self.time_label.setText(f"{current_str} / {total_str}")

    def closeEvent(self, event):
        """Kullanıcı pencereyi kapattığında videoyu arka planda çalmaya devam etmesin diye durdururuz."""
        self.player.stop()
        super().closeEvent(event)