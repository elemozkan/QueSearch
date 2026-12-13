import cv2
import numpy as np
import pytesseract
from pathlib import Path
import os
import sys

# ==========================================
# AYARLAR VE TESSERACT BAĞLANTISI
# ==========================================
MAX_WIDTH = 800  

if getattr(sys, 'frozen', False):
    application_path = os.path.dirname(sys.executable)
else:
    application_path = os.path.dirname(os.path.abspath(__file__))

tesseract_path = os.path.join(application_path, "Tesseract-OCR", "tesseract.exe")
pytesseract.pytesseract.tesseract_cmd = tesseract_path
os.environ["TESSDATA_PREFIX"] = os.path.join(application_path, "Tesseract-OCR", "tessdata")

def get_words_from_image(image):
    """Gölgeli fotoğrafları bile kusursuz okuyacak OCR fonksiyonu."""
    if image is None: return set()
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    h, w = gray.shape
    if w != 1500:
        ratio = 1500.0 / w
        gray = cv2.resize(gray, (1500, int(h * ratio)), interpolation=cv2.INTER_CUBIC)
        
    # GÖLGE YOK EDİCİ: Adaptive Threshold.
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 25, 6)
    
    try:
        custom_config = r'--oem 3 --psm 4 -l tur'
        text = pytesseract.image_to_string(thresh, config=custom_config)
        
        text = text.lower()
        for p in [',', '.', '!', '?', ';', ':', '(', ')', '[', ']', '{', '}', '"', "'", '-', '_', '\n', '=']:
            text = text.replace(p, ' ')
            
        # SAYISAL BRANŞLAR İÇİN: 4 harf yerine 3 harfli kelimeleri de alıyoruz (açı, kaç, vb.)
        words = set([w.strip() for w in text.split() if len(w.strip()) >= 3])
        return words
    except Exception:
        return set()

def safe_imread(path):
    try:
        with open(path, "rb") as f:
            arr = np.asarray(bytearray(f.read()), dtype=np.uint8)
        return cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
    except Exception:
        return cv2.imread(path, cv2.IMREAD_GRAYSCALE)

def resize_for_speed(image, max_w=MAX_WIDTH):
    if image is None: return None
    h, w = image.shape[:2]
    if w > max_w:
        ratio = max_w / float(w)
        return cv2.resize(image, (max_w, int(h * ratio)), interpolation=cv2.INTER_AREA)
    return image

def prepare_targets(target_dir):
    targets = []
    valid_exts = ['.png', '.jpg', '.jpeg']
    
    for img_path in Path(target_dir).rglob('*'):
        if img_path.suffix.lower() in valid_exts:
            img_array = np.fromfile(str(img_path), dtype=np.uint8)
            img_color = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            
            if img_color is not None:
                word_set = get_words_from_image(img_color)
                
                if len(word_set) > 0:
                    targets.append({
                        "name": img_path.name,
                        "words": word_set,
                    })
    return targets

def search_in_video(active_targets_input, video_path, worker=None):
    active_targets = active_targets_input[:]
    if not active_targets: return []

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened(): return []
    
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    
    frames_to_check = [int(fps * 0.5), int(fps * 1.5), int(fps * 3.0)]
    extracted_frames = []
    
    for f_idx in frames_to_check:
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ret, frame = cap.read()
        if ret and frame is not None:
            extracted_frames.append(frame)
            
    cap.release()

    if not extracted_frames: return []

    frame_word_sets = [get_words_from_image(f) for f in extracted_frames]
    found_results = []

    for t in active_targets[:]:
        if worker and not getattr(worker, "_is_running", True): break
        
        is_found = False
        final_score = 0.0
        target_count = len(t["words"])

        # Eğer hedef görselden hiç kelime okunamamışsa atla
        if target_count == 0:
            continue

        for frame_words in frame_word_sets:
            common_words = t["words"].intersection(frame_words)
            common_count = len(common_words)
            match_ratio = common_count / target_count
            
            # === DİNAMİK BARAJ SİSTEMİ ===
            
            # DURUM 1: Sözel / Paragraf Soruları (15 kelime ve üzeri)
            if target_count >= 15:
                # Tesadüfleri önlemek için en az 7 kelime tutmalı VEYA metnin %30'u birebir aynı olmalı
                if common_count >= 7 or match_ratio >= 0.30:
                    is_found = True
                    final_score = max(80.0, match_ratio * 100)
                    break
                    
            # DURUM 2: Orta Uzunluktaki Sorular (6 ile 14 kelime arası)
            elif target_count >= 6:
                # En az 4 kelime tutmalı VEYA metnin %45'i aynı olmalı
                if common_count >= 4 or match_ratio >= 0.45:
                    is_found = True
                    final_score = max(85.0, match_ratio * 100)
                    break
                    
            # DURUM 3: Sayısal / Geometri Kısa Soruları (5 kelime ve altı)
            else:
                # Topu topu 3-5 kelime var, o yüzden en az 2 kelimenin KESİN tutması ve oranın yüksek olması lazım
                if common_count >= 2 and match_ratio >= 0.60:
                    is_found = True
                    final_score = 95.0
                    break

        if is_found:
            found_results.append({
                "target_name": t["name"],
                "score": final_score,
                "timestamp": 0
            })
            active_targets.remove(t)

    return found_results