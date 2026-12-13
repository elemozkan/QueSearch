from PySide6.QtCore import QThread, Signal
from pathlib import Path

# search.py içinden kendi yazdığımız fonksiyonları import ediyoruz
from search import search_in_video, prepare_targets 

class SearchWorker(QThread):
    # PySide6 Sinyalleri
    progress_video_changed = Signal(str, int, int)
    progress_frame_updated = Signal(int)
    result_found = Signal(dict)
    finished_search = Signal(list)
    error_occurred = Signal(str)
    cancelled_search = Signal()

    def __init__(self, query_images_dir, video_dir_path):
        super().__init__()
        self.query_images_dir = query_images_dir 
        self.video_dir_path = video_dir_path
        self._is_running = True

    def run(self):
        try:
            # Soruları bir kere RAM'e yüklüyoruz. Bu liste global "Aranacaklar" listemiz.
            active_targets = prepare_targets(self.query_images_dir)
            
            if not active_targets:
                self.error_occurred.emit("Seçilen klasörde uygun formatta görsel bulunamadı.")
                return

            dir_path = Path(self.video_dir_path)
            video_extensions = ['.mp4', '.avi', '.mkv', '.mov']
            video_files = [str(p) for p in dir_path.rglob("*") if p.suffix.lower() in video_extensions]
            
            total_videos = len(video_files)
            all_results = []

            if total_videos == 0:
                self.error_occurred.emit("Seçilen klasörde herhangi bir video dosyası bulunamadı.")
                return

            for idx, video_path in enumerate(video_files):
                # İptal edilip edilmediğini kontrol et
                if not self._is_running:
                    self.cancelled_search.emit()
                    return

                video_name = Path(video_path).name
                self.progress_video_changed.emit(video_name, idx + 1, total_videos)
                
                # Arama işlemini başlatıyoruz
                found_targets = search_in_video(active_targets, video_path, worker=self)

                for res in found_targets:
                    res_dict = {
                        "target_name": res["target_name"],
                        "video_name": video_name,
                        "video_path": video_path,
                        "similarity": round(res["score"], 1),
                        "timestamp": res["timestamp"]
                    }
                    all_results.append(res_dict)
                    self.result_found.emit(res_dict)

                # --- KRİTİK DÜZELTME ---
                # search_in_video listeyi bozmadığı için, bulduğumuz görselleri 
                # kendi active_targets listemizden çıkarıyoruz ki sonraki videoda tekrar aranmasın.
                found_names = [res["target_name"] for res in found_targets]
                active_targets = [t for t in active_targets if t["name"] not in found_names]

                # İlerleme (Progress) yüzdesini gönder
                progress_pct = int(((idx + 1) / total_videos) * 100)
                self.progress_frame_updated.emit(progress_pct)

                # --- ERKEN ÇIKIŞ (EARLY EXIT) ---
                # Eğer aranacak soru kalmadıysa (liste boşaldıysa), diğer videoları taramayı bırak ve işlemi bitir!
                if len(active_targets) == 0:
                    break

            # Döngü bittiğinde veya tüm sorular bulunduğunda, işlem iptal edilmemişse sonuçları gönder
            if self._is_running:
                self.finished_search.emit(all_results)

        except Exception as e:
            self.error_occurred.emit(f"Beklenmeyen Hata: {str(e)}")

    def cancel(self):
        self._is_running = False
        # Not: Eğer iptal et tuşuna bastığında uygulaman 1-2 saniye donuyorsa 
        # aşağıdaki self.wait() satırını silebilir veya yorum satırı yapabilirsin.
        self.wait()