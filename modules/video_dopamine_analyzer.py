"""
Module 12: Dopamine Video Retention, Drop-Off & Second-by-Second Edit Analyzer
Provides:
- REAL Uploaded Video Computer-Vision Analysis (OpenCV + FFmpeg):
  * Instant 0–100 Video Score + 5 Sub-Scores (3s Hook, Cut Pacing, Platform/Aspect Format, Visual Lighting/Sharpness, Audio/Subtitles)
  * Exact Scene-Cut Detection & Static/Boring Timestamp Detection (e.g. 00:08–00:15)
  * Concrete, Prioritized Recommendations tailored specifically to the uploaded video + Downloadable Editor Report (.TXT)
- "Başaracak mı?" (Will It Succeed / Viral Verdict & Completion Rate Forecast)
- Second-by-Second Viewer Drop-Off & Retention Curve (Mevcut vs Dopamine Kurgu)
- Weak Spot Detection & Re-Edit Fixes ("Zayıf Yerleri Kurgula")
- Director's Timeline ("Ne Zaman Ne Olsun: Zoom, Müzik/SFX, Grafik, Altyazı, B-Roll")
"""

import html
import os
import re
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from utils.video_studio_tools import (
    EDGE_VOICES,
    build_hyperframes_html,
    fetch_video_info_ytdlp,
    generate_edge_tts_mp3,
    get_tooling_status,
    transcribe_media_whisper,
)
from utils.loss_voss_framework import render_loss_and_voss_section
from utils.country_video_recommender import render_country_root_cause_video_studio

try:
    import cv2

    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    import imageio_ffmpeg

    FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG_EXE = None


DEFAULT_SAMPLE_SCRIPT = """0-3 sn: Embriyolar mikroskop altında kusursuz görünebilir; ancak Down sendromlu bir embriyo da mikroskopta tamamen sağlıklı görünür — PGT-A olmadan ne kaybediyorsunuz?
3-10 sn: Çoğu uluslararası hasta PGT-A için dış laboratuvara bağımlı kliniklerde 2 kez uçmak, 4 hafta beklemek ve ekstra 3.000 Euro harcamak zorunda kalıyor.
10-22 sn: Ankara'daki GEN-ART'ta Mikrogen genetik laboratuvarı aynı binada yer alıyor. Express PGT-A sonuçlarınız yalnızca 24 saat içinde hazır olur ve tek seyahatte transfer planlanır.
22-35 sn: Üstelik tedaviye başlamadan önce mevcut raporlarınızı online olarak Prof. Dr. Volkan Baltacı ve genetik ekibine iletebilirsiniz.
35-45 sn: Mevcut raporlarınızı bir genetik uzmanına göstermeden yeni bir denemeye başlamak planlarınızı nasıl etkiler? GEN-ART — Bilimin ışığında, geleceğe umutla."""


def _render_html(html_str: str) -> None:
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def _fmt_sec(sec: float) -> str:
    s = max(0, int(round(sec)))
    return f"{s // 60:02d}:{s % 60:02d}"


def _probe_audio_stream(video_path: str) -> Optional[bool]:
    """Quickly checks whether the uploaded video file contains an audio stream via ffmpeg."""
    if not FFMPEG_EXE or not os.path.exists(video_path):
        return None
    try:
        res = subprocess.run(
            [FFMPEG_EXE, "-i", video_path],
            capture_output=True,
            timeout=5,
        )
        stderr = (res.stderr or b"").decode("utf-8", errors="ignore")
        if "Audio:" in stderr:
            return True
        if "Video:" in stderr:
            return False
    except Exception:
        return None
    return None


def _analyze_uploaded_video_motion(
    video_path: str,
    file_name: str = "video.mp4",
    file_size_mb: float = 0.0,
) -> Tuple[Dict[str, Any], List[float], List[Tuple[str, bytes]]]:
    """
    Deeply analyzes an uploaded video file:
    - Duration, resolution, FPS, aspect ratio / orientation
    - Per-second motion energy, brightness, contrast, sharpness (Laplacian variance)
    - Real scene-cut timestamps & average cut frequency
    - Exact static/boring second intervals where viewers swipe away
    - First 3-second visual hook motion energy
    - Lower-third subtitle/text edge hint & audio track presence
    - 4 timestamped keyframe thumbnails
    """
    meta: Dict[str, Any] = {
        "file_name": file_name,
        "file_size_mb": round(file_size_mb, 2),
        "duration_sec": None,
        "width": None,
        "height": None,
        "fps": None,
        "orientation": "Bilinmiyor",
        "resolution_label": "Bilinmiyor",
        "avg_motion": 0.0,
        "hook_3s_motion": 0.0,
        "avg_brightness": 0.0,
        "avg_contrast": 0.0,
        "avg_sharpness": 0.0,
        "caption_edge_score": 0.0,
        "cut_seconds": [],
        "avg_cut_interval": 4.5,
        "static_ranges": [],
        "static_ratio": 0.0,
        "has_audio": None,
        "error": None,
    }
    motion_per_sec: List[float] = []
    thumbs: List[Tuple[str, bytes]] = []

    if not CV2_AVAILABLE or not os.path.exists(video_path):
        meta["error"] = "OpenCV (cv2) kurulu değil veya video dosyası okunamadı."
        return meta, motion_per_sec, thumbs

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        meta["error"] = "Video formatı/kodeği açılamadı. Lütfen standart H.264 .mp4 formatında yükleyin."
        return meta, motion_per_sec, thumbs

    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
        if fps <= 0 or fps > 240:
            fps = 25.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        duration = round(frame_count / fps, 1) if fps > 0 and frame_count > 0 else 0.0

        meta["duration_sec"] = duration
        meta["width"] = width
        meta["height"] = height
        meta["fps"] = round(fps, 1)

        if width > 0 and height > 0:
            ratio = width / height
            meta["orientation"] = "Dikey (9:16)" if ratio < 0.8 else ("Yatay (16:9)" if ratio > 1.3 else "Kare (1:1)")
            short_side = min(width, height)
            if short_side >= 2160:
                meta["resolution_label"] = "4K UHD"
            elif short_side >= 1080:
                meta["resolution_label"] = "1080p Full HD"
            elif short_side >= 720:
                meta["resolution_label"] = "720p HD"
            else:
                meta["resolution_label"] = f"Düşük ({width}x{height})"

        total_secs = min(max(int(round(duration)), 1), 180)
        prev_gray = None
        prev_hist = None

        brightness_vals: List[float] = []
        contrast_vals: List[float] = []
        sharpness_vals: List[float] = []
        caption_edge_vals: List[float] = []
        cut_seconds: List[int] = []

        for sec in range(total_secs):
            idx = min(int(sec * fps), max(frame_count - 1, 0))
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if not ok or frame is None:
                motion_per_sec.append(0.0)
                continue

            small = cv2.resize(frame, (240, 135))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
            cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)

            brightness_vals.append(float(np.mean(gray)))
            contrast_vals.append(float(np.std(gray)))
            sharpness_vals.append(float(cv2.Laplacian(gray, cv2.CV_64F).var()))

            # Check lower-third edge density (caption / on-screen graphic indicator)
            lower_zone = gray[int(gray.shape[0] * 0.62):, :]
            edges = cv2.Canny(lower_zone, 80, 180)
            caption_edge_vals.append(float(np.mean(edges > 0) * 100.0))

            if prev_gray is not None:
                diff = float(np.mean(cv2.absdiff(gray, prev_gray)))
                motion_per_sec.append(round(diff, 2))
                corr = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL))
                if (corr < 0.72 and diff > 10.0) or diff > 24.0:
                    cut_seconds.append(sec)
            else:
                motion_per_sec.append(0.0)

            prev_gray = gray
            prev_hist = hist

        # Fix first-second motion to match second 1 if available (instead of artificial 0)
        if len(motion_per_sec) >= 2:
            motion_per_sec[0] = motion_per_sec[1]

        meta["avg_motion"] = round(float(np.mean(motion_per_sec)) if motion_per_sec else 0.0, 2)
        hook_slice = motion_per_sec[: min(3, len(motion_per_sec))]
        meta["hook_3s_motion"] = round(float(np.mean(hook_slice)) if hook_slice else 0.0, 2)
        meta["avg_brightness"] = round(float(np.mean(brightness_vals)) if brightness_vals else 0.0, 1)
        meta["avg_contrast"] = round(float(np.mean(contrast_vals)) if contrast_vals else 0.0, 1)
        meta["avg_sharpness"] = round(float(np.mean(sharpness_vals)) if sharpness_vals else 0.0, 1)
        meta["caption_edge_score"] = round(float(np.mean(caption_edge_vals)) if caption_edge_vals else 0.0, 1)
        meta["cut_seconds"] = cut_seconds

        if len(cut_seconds) >= 1 and total_secs > 1:
            meta["avg_cut_interval"] = round(max(1.0, min(15.0, total_secs / (len(cut_seconds) + 1))), 1)
        else:
            meta["avg_cut_interval"] = round(min(15.0, max(5.0, float(total_secs))), 1)

        # Detect contiguous static / boring ranges (motion < 4.5 for >= 3 consecutive seconds)
        static_ranges: List[Tuple[int, int]] = []
        static_count = 0
        run_start: Optional[int] = None
        for sec_i, m_val in enumerate(motion_per_sec):
            if m_val < 4.5:
                static_count += 1
                if run_start is None:
                    run_start = sec_i
            else:
                if run_start is not None and (sec_i - run_start) >= 3:
                    static_ranges.append((run_start, sec_i - 1))
                run_start = None
        if run_start is not None and (len(motion_per_sec) - run_start) >= 3:
            static_ranges.append((run_start, len(motion_per_sec) - 1))

        meta["static_ranges"] = static_ranges
        meta["static_ratio"] = round((static_count / max(len(motion_per_sec), 1)) * 100.0, 1)

        # 4 Timestamped Keyframes
        if frame_count > 0:
            for pos in [0.02, 0.30, 0.62, 0.90]:
                idx = min(int(frame_count * pos), frame_count - 1)
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ok, frame = cap.read()
                if ok and frame is not None:
                    h, w = frame.shape[:2]
                    scale = 480 / max(h, w) if max(h, w) > 480 else 1.0
                    resized = cv2.resize(frame, (int(w * scale), int(h * scale)))
                    ok_enc, buf = cv2.imencode(".jpg", resized, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
                    if ok_enc:
                        thumbs.append((_fmt_sec(idx / fps), buf.tobytes()))
    finally:
        cap.release()

    meta["has_audio"] = _probe_audio_stream(video_path)
    return meta, motion_per_sec, thumbs


def _score_uploaded_video(meta: Dict[str, Any], motion_per_sec: List[float], platform: str) -> Dict[str, Any]:
    """
    Produces a real, video-driven 0–100 score, 5 sub-scores, strengths, prioritized concrete recommendations,
    and timestamped drop-off weak spots directly from the uploaded video's measured properties.
    """
    dur = float(meta.get("duration_sec") or 0.0)
    orient = meta.get("orientation", "Bilinmiyor")
    width = int(meta.get("width") or 0)
    height = int(meta.get("height") or 0)
    fps = float(meta.get("fps") or 0.0)
    hook_m = float(meta.get("hook_3s_motion") or 0.0)
    avg_m = float(meta.get("avg_motion") or 0.0)
    cut_int = float(meta.get("avg_cut_interval") or 10.0)
    cuts = meta.get("cut_seconds") or []
    static_ranges = meta.get("static_ranges") or []
    static_ratio = float(meta.get("static_ratio") or 0.0)
    bright = float(meta.get("avg_brightness") or 0.0)
    contrast = float(meta.get("avg_contrast") or 0.0)
    sharp = float(meta.get("avg_sharpness") or 0.0)
    cap_edge = float(meta.get("caption_edge_score") or 0.0)
    has_audio = meta.get("has_audio")

    strengths: List[str] = []
    recs: List[Dict[str, str]] = []  # {priority, title, action}
    real_weak_spots: List[Dict[str, Any]] = []

    is_vertical_platform = platform in ("Instagram Reels", "TikTok", "YouTube Shorts")

    # 1. İlk 3 Saniye Görsel Kanca Skoru (0-100)
    has_early_cut = any(c <= 3 for c in cuts)
    if hook_m >= 10.0 or has_early_cut:
        hook_3s_score = 88 if (hook_m >= 10.0 and has_early_cut) else 78
        strengths.append(f"🎣 İlk 3 saniyede görsel hareket/enerji güçlü (Hareket: {hook_m:.1f}{' + erken sahne kesimi var' if has_early_cut else ''}).")
    elif hook_m >= 5.0:
        hook_3s_score = 64
        recs.append({
            "priority": "🟠 ÖNEMLİ",
            "title": "00:00–00:03 İlk 3 Saniye Kancasını Sertleştirin",
            "action": "Açılış hareketi orta seviyede. İlk 0.5 sn nefes/beklemeyi kesin; 0.0s'de %115 hızlı zoom + büyük sarı/kırmızı 4 kelimelik kayıp başlığı ('Mikroskop Genetiği Göstermez!') ve Whoosh SFX ekleyin."
        })
        real_weak_spots.append({
            "Zaman Aralığı": "00:00 – 00:03",
            "Tahmini Kayıp": "-24%",
            "Neden Bırakıyor?": f"İlk 3 sn görsel hareket enerjisi orta/düşük ({hook_m:.1f}); kaydırmayı durduracak sert görsel geçiş yok.",
            "Nasıl Kurgula? (Aksiyon)": "İlk 1 saniyeyi kırpın, %115 punch-in zoom + Whoosh SFX + büyük Kayıp Çerçevesi altyazısıyla doğrudan girin."
        })
    else:
        hook_3s_score = 38
        recs.append({
            "priority": "🔴 KRİTİK",
            "title": "İlk 3 Saniye Çok Statik — İzleyici Hemen Kaydırır!",
            "action": f"00:00–00:03 arası hareket enerjisi çok düşük ({hook_m:.1f}). İzleyicinin %45+'ı daha ilk cümlede çıkar. Açılışa hemen hızlı zoom (%115), laboratuvar/embriyo B-roll kesiti veya büyük 'Ne Kaybeder?' ekran başlığı koyun."
        })
        real_weak_spots.append({
            "Zaman Aralığı": "00:00 – 00:03",
            "Tahmini Kayıp": "-38%",
            "Neden Bırakıyor?": f"Gerçek video ölçümü: 0–3 sn arası görüntü neredeyse sabit (hareket: {hook_m:.1f}).",
            "Nasıl Kurgula? (Aksiyon)": "Sabit başlangıcı tamamen kesin; 0.0s'de %115 punch-in zoom + büyük kontrastlı kayıp başlığı ('24 Saat Express PGT-A') ile girin."
        })

    # 2. Kurgu Temposu & Sahne Kesimi Skoru (0-100)
    if cut_int <= 3.5 and static_ratio < 20:
        pacing_cut_score = 92
        strengths.append(f"⚡ Kurgu temposu dinamik: Ortalama her {cut_int:.1f} saniyede bir görsel değişim ({len(cuts)} sahne kesimi) ve düşük statiklik (%{static_ratio:.0f}).")
    elif cut_int <= 6.0 and static_ratio < 40:
        pacing_cut_score = 72
        recs.append({
            "priority": "🟠 ÖNEMLİ",
            "title": f"Sahne Kesme Sıklığını Sıklaştırın (Şu an ~{cut_int:.1f} sn)",
            "action": f"Videoda toplam {len(cuts)} sahne geçişi tespit edildi (ortalama {cut_int:.1f} sn'de bir). Reels/Shorts için hedef 2.5–3.5 saniyede bir görsel kırılım (B-roll, %108 zoom veya bilgi kartı) olmalıdır."
        })
    else:
        pacing_cut_score = 42 if static_ratio >= 50 else 54
        recs.append({
            "priority": "🔴 KRİTİK",
            "title": f"Video Çok Tekdüze / Statik (Statik Oran: %{static_ratio:.0f} • Kesim: {len(cuts)} adet)",
            "action": f"Videonun %{static_ratio:.0f}'ı sabit tek açı ilerliyor (ortalama kesim {cut_int:.1f} sn). Her 3 saniyede bir Mikrogen genetik laboratuvarı B-roll, '24 Saat Express PGT-A' grafik kartı veya %110 jump-cut ekleyin."
        })

    # Add EVERY detected static/boring second range as a real timestamped recommendation!
    for st_s, st_e in static_ranges[:4]:
        span_len = st_e - st_s + 1
        est_drop = round(min(32.0, span_len * 3.1), 1)
        real_weak_spots.append({
            "Zaman Aralığı": f"{_fmt_sec(st_s)} – {_fmt_sec(st_e)}",
            "Tahmini Kayıp": f"-{est_drop}%",
            "Neden Bırakıyor?": f"Gerçek video ölçümü: Bu {span_len} saniyelik bölümde görüntü sabit/statik (Pattern Interrupt yok).",
            "Nasıl Kurgula? (Aksiyon)": f"{_fmt_sec(st_s)} saniyesinde %110 zoom-in veya 2 sn Mikrogen Lab / grafik kartı bindirin; boşluk varsa 1.12x hızlandırın."
        })
    if static_ranges:
        ranges_txt = ", ".join(f"{_fmt_sec(a)}–{_fmt_sec(b)}" for a, b in static_ranges[:4])
        recs.append({
            "priority": "🔴 KRİTİK",
            "title": f"Videonuzda Tespit Edilen Sıkıcı / Sabit Saniyeler: {ranges_txt}",
            "action": f"Kare kare hareket analizinde şu aralıklarda izleyici düşüş riski tespit edildi: **{ranges_txt}**. Tam bu saniyelere B-Roll (Mikrogen laboratuvarı, 24 saat sayaç grafiği, ST-0625 rozeti) veya %110 kamera yakınlaştırması koyun."
        })

    # 3. Platform, Format & Süre Uyumu Skoru (0-100)
    format_score = 88
    if is_vertical_platform and orient == "Yatay (16:9)":
        format_score -= 36
        recs.append({
            "priority": "🔴 KRİTİK",
            "title": f"Format Uyumsuz: {platform} İçin Yatay (16:9) Video Yüklediniz!",
            "action": f"Ölçülen boyut {width}x{height} ({orient}). {platform} algoritması dikey 9:16 (1080x1920) videoları öne çıkarır; yatay videoyu 9:16'ya kırpın veya üst/alta büyük başlık + dinamik altyazı şeridi ekleyin."
        })
    elif (not is_vertical_platform) and orient == "Dikey (9:16)":
        format_score -= 18
        recs.append({
            "priority": "🟠 ÖNEMLİ",
            "title": "YouTube Uzun Format İçin Dikey (9:16) Video",
            "action": f"Video {orient} formatında ({width}x{height}). Bu videoyu YouTube uzun video yerine doğrudan **YouTube Shorts, Instagram Reels ve TikTok** olarak yayınlayın!"
        })
    else:
        strengths.append(f"📱 Ekran oranı {platform} için uyumlu: **{orient}** ({width}x{height}, {meta.get('resolution_label')}).")

    if is_vertical_platform:
        if 20 <= dur <= 65:
            strengths.append(f"⏱️ Video süresi ({dur:.0f} sn) {platform} tamamlama oranı için ideal aralıkta (20–65 sn).")
        elif dur > 65:
            format_score -= 16
            recs.append({
                "priority": "🟠 ÖNEMLİ",
                "title": f"Kısa Video İçin Süre Uzun ({dur:.0f} sn)",
                "action": f"{platform}'da 65 sn üzerindeki tıbbi videolarda tamamlama oranı hızla düşer. Gereksiz nefes/duraklamaları kesip 40–55 saniyeye indirin veya iki bölümlü seri yapın."
            })
        elif dur < 12 and dur > 0:
            format_score -= 10
            recs.append({
                "priority": "🟢 İYİLEŞTİRME",
                "title": f"Video Çok Kısa ({dur:.0f} sn)",
                "action": "12 sn altı videolarda sadece güçlü bir kayıp kancası + '24 saat Express PGT-A — detaylar açıklamada/DM'de' loop kurgusu kullanın."
            })

    if min(width, height) < 720 and width > 0:
        format_score -= 18
        recs.append({
            "priority": "🟠 ÖNEMLİ",
            "title": f"Çözünürlük Düşük ({width}x{height})",
            "action": "Sağlık turizmi güven algısı için videoları mutlaka en az 1080p (1080x1920) ve 30 FPS olarak dışa aktarın."
        })
    format_score = int(np.clip(format_score, 25, 98))

    # 4. Görüntü Kalitesi, Işık & Netlik Skoru (0-100)
    visual_score = 84
    if bright < 68:
        visual_score -= 24
        recs.append({
            "priority": "🟠 ÖNEMLİ",
            "title": f"Görüntü Fazla Karanlık (Ortalama Parlaklık: {bright:.0f}/255)",
            "action": "Karanlık görüntü tıbbi güven hissini azaltır. Kurguda pozlamayı (Exposure/Highlights) +%15–20 artırın; sonraki çekimde yumuşak ön yüz ışığı (key light) kullanın."
        })
    elif bright > 225:
        visual_score -= 14
        recs.append({
            "priority": "🟢 İYİLEŞTİRME",
            "title": f"Görüntü Aşırı Parlak / Patlak ({bright:.0f}/255)",
            "action": "Beyaz alanlar ve yüz tonları aşırı parlak görünüyor; Highlights değerini hafif düşürerek daha temiz klinik ton yakalayın."
        })
    else:
        strengths.append(f"💡 Aydınlatma ve klinik ton dengeli (Parlaklık: {bright:.0f}/255, Kontrast: {contrast:.0f}).")

    if sharp < 35:
        visual_score -= 20
        recs.append({
            "priority": "🟠 ÖNEMLİ",
            "title": f"Görüntü Netliği / Keskinliği Düşük (Skor: {sharp:.0f})",
            "action": "Odak yumuşak veya sıkıştırma kaybı var. Kurguda hafif Sharpen (+12) uygulayın ve WhatsApp'tan sıkıştırılmış video yerine orijinal dosyadan montaj yapın."
        })
    else:
        strengths.append(f"🔎 Görüntü netliği ve odak kalitesi temiz (Keskinlik: {sharp:.0f}).")
    visual_score = int(np.clip(visual_score, 30, 96))

    # 5. Ses & Altyazı Hazırlığı Skoru (0-100)
    audio_caption_score = 80
    if has_audio is False:
        audio_caption_score -= 35
        recs.append({
            "priority": "🔴 KRİTİK",
            "title": "Videoda Ses Kanalı Tespit Edilemedi (Sessiz Video!)",
            "action": "Ses kanalı yok! Mutlaka net hekim/anlatıcı sesi, hafif arka plan ritmi (-18 dB) ve geçiş SFX'leri (Whoosh/Pop) ekleyin."
        })
    elif has_audio is True:
        strengths.append("🔊 Ses kanalı mevcut ve algılandı.")

    if cap_edge < 3.5:
        audio_caption_score -= 18
        recs.append({
            "priority": "🟠 ÖNEMLİ",
            "title": "Alt Ekranda Büyük Gömülü Altyazı Eksik Görünüyor",
            "action": "Tüp bebek hastalarının %75+'ı videoyu ilk başta sessiz izler. Alt-orta güvenli alana kontrastlı büyük gömülü altyazı (TR / DE / AR / EN) ve sonunda 'GEN-ART — Bilimin ışığında, geleceğe umutla.' + ST-0625 rozeti ekleyin."
        })
    else:
        strengths.append("📝 Alt ekranda yüksek kontrastlı görsel/altyazı yoğunluğu tespit edildi.")
    audio_caption_score = int(np.clip(audio_caption_score, 25, 96))

    # Always include 1 GEN-ART Clinical Conversion Recommendation
    recs.append({
        "priority": "🟢 GEN-ART DÖNÜŞÜM",
        "title": "Kapanışa Kayıp Çerçevesi + 24 Saat Express PGT-A + Chris Voss Sorusu Ekleyin",
        "action": "Son 5 saniyede klasik 'takip edin' yerine: 'Mikroskop genetiği göstermez — GEN-ART Express PGT-A ile 24 saatte emin olmak planınızı nasıl değiştirir? Raporunuzu WhatsApp'tan iletin (ST-0625).' + 'GEN-ART — Bilimin ışığında, geleceğe umutla.' ile bitirin."
    })

    # Weighted Overall Uploaded Video Score (0-100)
    video_score = int(
        np.clip(
            round(
                hook_3s_score * 0.28
                + pacing_cut_score * 0.27
                + format_score * 0.18
                + visual_score * 0.14
                + audio_caption_score * 0.13
            ),
            20,
            96,
        )
    )

    if video_score >= 76:
        verdict = "🟢 GÜÇLÜ VİDEO — YAYINA HAZIR"
        verdict_color = "#10B981"
        verdict_summary = "Yüklediğiniz video görsel tempo, format ve kalite açısından güçlü. Aşağıdaki küçük dokunuşlarla dönüşümü zirveye taşıyabilirsiniz."
    elif video_score >= 56:
        verdict = "🟡 ORTA SEVİYE — ÖNCE AŞAĞIDAKİ ÖNERİLERİ UYGULA"
        verdict_color = "#F5821F"
        verdict_summary = "İyi bir temel var ancak tespit edilen statik saniyeler, kesim temposu veya format eksikleri izleyici kaybı yaratır. Önerileri uygulayarak skoru 80+ bandına çıkarabilirsiniz."
    else:
        verdict = "🔴 ZAYIF / RİSKLİ — YAYINLAMADAN ÖNCE YENİDEN KURGULA"
        verdict_color = "#EF4444"
        verdict_summary = "Mevcut kurguyla ilk saniyelerde ve sabit bölümlerde yüksek kaydırma (drop-off) riski var. Aşağıdaki kırmızı KRİTİK önerileri mutlaka uygulayın."

    return {
        "video_score": video_score,
        "verdict": verdict,
        "verdict_color": verdict_color,
        "verdict_summary": verdict_summary,
        "sub_scores": {
            "hook_3s": hook_3s_score,
            "pacing_cut": pacing_cut_score,
            "format_platform": format_score,
            "visual_quality": visual_score,
            "audio_caption": audio_caption_score,
        },
        "strengths": strengths,
        "recommendations": recs,
        "real_weak_spots": real_weak_spots,
    }


def _build_retention_and_edit_plan(
    duration_sec: int,
    platform: str,
    hook_text: str,
    script_text: str,
    has_subtitles: bool,
    has_music_sfx: bool,
    cut_frequency_sec: float,
    has_open_loop: bool,
    motion_per_sec: Optional[List[float]] = None,
    video_eval: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Computes second-by-second retention, drop-off spots, success verdict, and edit timeline."""
    dur = max(10, min(int(duration_sec), 180))
    lower_hook = hook_text.lower()
    lower_script = script_text.lower()

    # Hook quality evaluation (0-100)
    hook_score = 45
    if hook_text.strip():
        hook_score += 15
        if any(ch in hook_text for ch in ["?", "!"]) or re.search(r"\d+", hook_text):
            hook_score += 15
        loss_or_voss = [
            "kaybet", "kayıp", "hata", "nasıl", "ne kadar", "neden", "risk", "gizli",
            "bilmiyor", "uçmak", "zaman", "mikroskop", "down", "24 saat", "how", "what", "lose", "mistake",
        ]
        if any(k in lower_hook for k in loss_or_voss):
            hook_score += 16
        if any(bad in lower_hook for bad in ["merhaba", "hoş geldiniz", "bugün sizlere", "hello everyone"]):
            hook_score -= 22
    hook_score = int(np.clip(hook_score, 15, 97))

    # Blend with real uploaded video 3s visual hook score when a video is uploaded!
    if video_eval:
        hook_score = int(round(video_eval["sub_scores"]["hook_3s"] * 0.65 + hook_score * 0.35))

    # Pacing & Dopamine score
    pacing_score = 52
    if cut_frequency_sec <= 3.0:
        pacing_score += 24
    elif cut_frequency_sec <= 5.0:
        pacing_score += 12
    else:
        pacing_score -= 14
    if has_subtitles:
        pacing_score += 12
    if has_music_sfx:
        pacing_score += 10
    if has_open_loop:
        pacing_score += 10
    pacing_score = int(np.clip(pacing_score, 20, 98))

    if video_eval:
        pacing_score = int(round(video_eval["sub_scores"]["pacing_cut"] * 0.70 + pacing_score * 0.30))

    # CTA / Payoff score
    cta_score = 45
    if any(w in lower_script for w in ["whatsapp", "yorum", "kaydet", "nasıl", "dm", "link", "sorun", "incele", "bilimin ışığında"]):
        cta_score += 32
    if "?" in script_text[-160:] if script_text else False:
        cta_score += 14
    cta_score = int(np.clip(cta_score, 25, 96))

    # Build second-by-second retention curve
    seconds = list(range(0, dur + 1))
    current_ret = [100.0]
    optimized_ret = [100.0]

    hook_3s_hold = 42.0 + (hook_score * 0.48)
    opt_3s_hold = min(92.0, hook_3s_hold + 11.0)

    for s in range(1, dur + 1):
        prev_c = current_ret[-1]
        prev_o = optimized_ret[-1]

        if s <= 3:
            step_c = (100.0 - hook_3s_hold) / 3.0
            step_o = (100.0 - opt_3s_hold) / 3.0
        else:
            base_decay = (55.0 / max(dur, 15)) * (1.25 if cut_frequency_sec > 4.5 else 0.85)
            if not has_subtitles:
                base_decay *= 1.18
            if not has_music_sfx:
                base_decay *= 1.10
            if not has_open_loop and s > dur * 0.35:
                base_decay *= 1.15

            if motion_per_sec and s - 1 < len(motion_per_sec):
                if motion_per_sec[s - 1] < 4.5:
                    base_decay *= 1.65
                elif motion_per_sec[s - 1] > 14.0:
                    base_decay *= 0.72
            else:
                if int(dur * 0.28) <= s <= int(dur * 0.42):
                    base_decay *= 1.50
                elif int(dur * 0.68) <= s <= int(dur * 0.80):
                    base_decay *= 1.35

            step_c = base_decay
            step_o = base_decay * 0.52

        current_ret.append(round(max(8.0, prev_c - step_c), 1))
        optimized_ret.append(round(max(18.0, prev_o - step_o), 1))

    # Weak Spots: Use REAL detected video weak spots first when video is uploaded!
    weak_spots: List[Dict[str, Any]] = []
    if video_eval and video_eval.get("real_weak_spots"):
        weak_spots.extend(video_eval["real_weak_spots"])
    else:
        if hook_3s_hold < 78:
            weak_spots.append(
                {
                    "Zaman Aralığı": "00:00 – 00:03",
                    "Tahmini Kayıp": f"-{round(100 - hook_3s_hold, 1)}%",
                    "Neden Bırakıyor?": "İlk 3 saniyede merak boşluğu / kayıp kancası yeterince keskin değil veya klasik selamlama var.",
                    "Nasıl Kurgula? (Aksiyon)": "İlk 1.5 sn nefes/selamlamayı kes. %115 hızlı punch-in zoom + Whoosh SFX + büyük sarı/kırmızı 4 kelimelik kayıp altyazısıyla doğrudan başla.",
                }
            )

        mid_start = max(5, int(dur * 0.28))
        mid_end = min(dur - 4, int(dur * 0.44))
        mid_loss = round(current_ret[mid_start] - current_ret[mid_end], 1)
        weak_spots.append(
            {
                "Zaman Aralığı": f"{_fmt_sec(mid_start)} – {_fmt_sec(mid_end)}",
                "Tahmini Kayıp": f"-{mid_loss}%",
                "Neden Bırakıyor?": "Konuşma tek açıda uzuyor (görsel yorgunluk / Pattern Interrupt eksikliği).",
                "Nasıl Kurgula? (Aksiyon)": "Bu aralığı 1.12x hızlandır veya 2 sn B-Roll (Mikrogen laboratuvarı / 24 Saat Express PGT-A kartı) bindir.",
            }
        )

    end_start = max(dur - 6, 1)
    weak_spots.append(
        {
            "Zaman Aralığı": f"{_fmt_sec(end_start)} – {_fmt_sec(dur)}",
            "Tahmini Kayıp": f"-{round(current_ret[end_start] - current_ret[dur], 1)}%",
            "Neden Bırakıyor?": "'Videoyu beğenip takip etmeyi unutmayın' klişesi anında çıkışı tetikler.",
            "Nasıl Kurgula? (Aksiyon)": "Kapanış jeneriğini sil! Chris Voss Calibrated Question + 'GEN-ART — Bilimin ışığında, geleceğe umutla.' ile keskin bitir.",
        }
    )

    completion_est = current_ret[-1]
    opt_completion_est = optimized_ret[-1]
    script_score = int(
        np.clip(
            round(hook_score * 0.36 + pacing_score * 0.34 + cta_score * 0.15 + completion_est * 0.30),
            18,
            96,
        )
    )
    overall_score = video_eval["video_score"] if video_eval else script_score

    if overall_score >= 75:
        verdict = "🟢 BAŞARACAK — YAYINA HAZIR"
        verdict_detail = "İlk 3 saniye tutma ve tempo dengesi güçlü. Aşağıdaki mikro SFX/zoom dokunuşlarıyla tamamlama oranını daha da yukarı taşıyabilirsiniz."
    elif overall_score >= 55:
        verdict = "🟡 POTANSİYEL VAR — ÖNCE ZAYIF YERLERİ KURGULA"
        verdict_detail = f"Konu güçlü ancak tespit edilen zayıf saniyelerde izleyici kaybı var. Zayıf noktaları kurgulayarak tamamlama oranını %{completion_est} → %{opt_completion_est} bandına çıkarabilirsiniz."
    else:
        verdict = "🔴 RİSKLİ — HOOK & TEMPOYU YENİDEN KURGULA"
        verdict_detail = "Mevcut haliyle ilk 3–8 saniyede ve statik bölümlerde yüksek izleyici kaybı beklenir. Yayınlamadan önce açılış kancasını ve kesim sıklığını mutlaka güçlendirin."

    # Build Second-by-Second Director's Edit Timeline
    timeline_blocks = [
        (
            0,
            min(3, dur),
            "🎣 HOOK (Kaydırmayı Durdur)",
            "%115 Hızlı Punch-In Zoom (0.0s → 0.4s)",
            "Whoosh + Deep Bass Hit (0.0s), Müzik sessiz başlasın",
            "Büyük Sarı/Kırmızı 3-5 Kelimelik Kayıp Altyazısı (Ekran Ortası)",
            "İzleyiciye 3 saniyede ne kaybedeceğini göster; 'Merhaba' deme!",
        ),
        (
            min(3, dur),
            min(9, dur),
            "🔓 OPEN LOOP (Merak Döngüsü)",
            "Hafif Zoom-Out (%100) + 2.5 sn'de Jump-Cut",
            "Merak / Gerilim Ritmi Girişi (-18 dB) + Pop SFX",
            "Kayıp Vurgusu Grafik Kartı ('Mikroskop ≠ Genetik' / '€3.000+ Ek Uçuş')",
            "Sonunda vereceğin çözümü işaret et: '24 saatte Express PGT-A ile...'",
        ),
        (
            min(9, dur),
            int(dur * 0.48),
            "⚡ PATTERN INTERRUPT #1 (Görsel Şok)",
            "B-Roll Geçişi + Yavaş Ken Burns Zoom-In (%108)",
            "Whoosh Geçiş SFX + Tempo Artışı",
            "Mikrogen Lab / Embriyo B-Roll + '24 SAATTE SONUÇ' Sayaç Kartı",
            "Tek açı konuşmayı kır; statik beyin yorgunluğunu sıfırla.",
        ),
        (
            int(dur * 0.48),
            int(dur * 0.78),
            "🧬 KANIT & ÇÖZÜM (Payoff Hazırlığı)",
            "Sıkı Yakın Çekim (Close-Up) + 3 sn'de Bir Açı Değişimi",
            "Riser SFX → Pozitif / Güven Veren Melodiye Geçiş (-16 dB)",
            "Karşılaştırma Grafiği (4 Hafta Dış Lab vs. 24 Saat Express PGT-A)",
            "Otorite + Bilimsel Kanıt (ST-0625, Prof. Dr. Volkan Baltacı) ver.",
        ),
        (
            int(dur * 0.78),
            dur,
            "🎙️ CHRIS VOSS KAPANIŞ & SLOGAN CTA",
            "%112 Odak Zoom (Göz Teması) — Jeneriksiz Keskin Bitiş",
            "Müzik 1.5 sn Önce Kesilsin (Sessizlik Dikkat Çeker) + Ding SFX",
            "Sabit WhatsApp / Ön Test Kartı + 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
            "Kapanışta soru sorarak yorum/DM ve tekrar izleme (loop) tetikle.",
        ),
    ]

    timeline_rows = []
    for t0, t1, stage, cam, audio, gfx, goal in timeline_blocks:
        if t1 <= t0:
            continue
        timeline_rows.append(
            {
                "Zaman": f"{_fmt_sec(t0)} – {_fmt_sec(t1)}",
                "Aşama": stage,
                "📷 Kamera & Zoom": cam,
                "🎵 Müzik & SFX": audio,
                "🎨 Grafik / Altyazı / B-Roll": gfx,
                "🧠 Dopamine & Tutma Amacı": goal,
            }
        )

    return {
        "overall_score": overall_score,
        "hook_score": hook_score,
        "pacing_score": pacing_score,
        "cta_score": cta_score,
        "hook_3s_hold": round(hook_3s_hold, 1),
        "completion_est": completion_est,
        "opt_completion_est": opt_completion_est,
        "verdict": verdict,
        "verdict_detail": verdict_detail,
        "seconds": seconds,
        "current_ret": current_ret,
        "optimized_ret": optimized_ret,
        "weak_spots": pd.DataFrame(weak_spots),
        "timeline_df": pd.DataFrame(timeline_rows),
    }


def render_video_dopamine_analyzer():
    # Safe prefill from Country Video Recommender 1-click handoff
    if st.session_state.get("pending_dop_hook"):
        st.session_state["dop_hook"] = st.session_state.pop("pending_dop_hook")
    if st.session_state.get("pending_dop_script"):
        st.session_state["dop_script"] = st.session_state.pop("pending_dop_script")

    _render_html("""
    <div style="margin-bottom: 14px;">
        <h2 style="color: #FFFFFF; font-size: 20px; font-weight: 700; margin: 0;">
            🎬 Dopamine Video Retention, Kurgu &amp; Ülke Bazlı Video Öneri Stüdyosu
        </h2>
        <div style="font-size: 13px; color: #94A3B8; margin-top: 4px;">
            <b>Videonuzu yükleyin</b> → sistem saniye saniye kare analizi yapıp anında <b>0–100 Video Skoru, Güçlü/Zayıf Saniyeler ve Özel Kurgu Önerileri</b> üretsin; ayrıca ülke bazlı hazır senaryoları ve "Ne Kaybeder?" kancalarını tek ekranda yönetin.
        </div>
    </div>
    """)

    tab_dop_analyze, tab_dop_country, tab_dop_loss, tab_dop_url, tab_dop_studio = st.tabs([
        "🎬 1. Video Yükle, Canlı Skor & Kurgu Analizi",
        "🎯 2. Ülke Kapasitesi & Geliş Kök Nedenine Göre Video Önerileri (12 Pazar)",
        "📉 3. Hasta Ne Kaybeder? (Loss Framing) & Chris Voss Kancaları",
        "🔎 4. Rakip & Kendi Video URL Analizi (yt-dlp + Whisper)",
        "🎙️ 5. EdgeTTS Seslendirme & HyperFrames Stüdyosu",
    ])

    with tab_dop_country:
        render_country_root_cause_video_studio(key_prefix="m12_cvr")

    with tab_dop_loss:
        render_loss_and_voss_section(channel="video", key_prefix="m12_lv")

    with tab_dop_analyze:
        _render_dopamine_core_analyzer()

    with tab_dop_url:
        _render_competitor_url_and_whisper_tab()

    with tab_dop_studio:
        _render_edgetts_and_hyperframes_tab()


def _render_dopamine_core_analyzer():
    # ------------------------------------------------------------------
    # STEP 1: TOP-LEVEL VIDEO UPLOAD & PLATFORM SELECTOR (ALWAYS FIRST!)
    # ------------------------------------------------------------------
    up_c1, up_c2 = st.columns([1.45, 1.0])
    with up_c1:
        st.markdown("#### 📤 1. Videonuzu Yükleyin — Anında Canlı Skor & Özel Öneriler Alın")
        up_vid = st.file_uploader(
            "Video dosyası seçin veya sürükleyin (.mp4, .mov, .webm, .mkv)",
            type=["mp4", "mov", "webm", "mkv"],
            key="dop_video_upload",
        )
    with up_c2:
        st.markdown("#### 🎯 Yayınlanacak Hedef Platform")
        v_plat = st.selectbox(
            "Video hangi platformda paylaşılacak? (Format & süre skoru buna göre hesaplanır)",
            ["Instagram Reels", "TikTok", "YouTube Shorts", "YouTube (Uzun)"],
            key="dop_platform",
        )
        st.caption("💡 Video yüklediğiniz anda sistem kare kare sahne kesimi, ilk 3 sn kanca enerjisi, statik saniyeler, format (9:16/16:9), ışık, netlik ve ses analizi yapıp **anında Skor + Özel Öneriler** verir.")

    motion_per_sec: List[float] = []
    video_meta: Dict[str, Any] = {}
    thumbs: List[Tuple[str, bytes]] = []
    video_eval: Optional[Dict[str, Any]] = None

    if up_vid is not None:
        vid_bytes = up_vid.getvalue()
        vid_sig = f"{up_vid.name}_{len(vid_bytes)}"
        file_size_mb = len(vid_bytes) / (1024 * 1024)

        cache = st.session_state.get("uploaded_video_analysis_cache")
        if cache and cache.get("sig") == vid_sig:
            video_meta = cache["meta"]
            motion_per_sec = cache["motion"]
            thumbs = cache["thumbs"]
        else:
            suffix = os.path.splitext(up_vid.name)[1] or ".mp4"
            temp_path = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(vid_bytes)
                    temp_path = tmp.name
                with st.spinner(f"🎬 '{up_vid.name}' kare kare analiz ediliyor (sahne kesimleri, ilk 3 sn kanca, statik saniyeler, ışık, netlik ve ses)..."):
                    video_meta, motion_per_sec, thumbs = _analyze_uploaded_video_motion(
                        temp_path,
                        file_name=up_vid.name,
                        file_size_mb=file_size_mb,
                    )
                st.session_state["uploaded_video_analysis_cache"] = {
                    "sig": vid_sig,
                    "meta": video_meta,
                    "motion": motion_per_sec,
                    "thumbs": thumbs,
                }
                # Auto-sync duration & cut interval widgets to the uploaded video's REAL measurements!
                if video_meta.get("duration_sec"):
                    st.session_state["dop_dur"] = max(10, min(int(round(video_meta["duration_sec"])), 180))
                if video_meta.get("avg_cut_interval"):
                    st.session_state["dop_cut"] = float(max(1.0, min(15.0, video_meta["avg_cut_interval"])))
            finally:
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except OSError:
                        pass

        if video_meta.get("error"):
            st.error(f"⚠️ Video Analiz Hatası: {video_meta['error']}")
        elif video_meta.get("duration_sec"):
            video_eval = _score_uploaded_video(video_meta, motion_per_sec, v_plat)
            sub = video_eval["sub_scores"]

            # ------------------------------------------------------------------
            # INSTANT UPLOADED VIDEO SCORE & RECOMMENDATIONS HERO CARD (ABOVE THE FOLD!)
            # ------------------------------------------------------------------
            _render_html(f"""
            <div style="background: linear-gradient(135deg, rgba(9, 34, 43, 0.96), rgba(14, 47, 59, 0.94)); border: 2px solid {video_eval['verdict_color']}; box-shadow: 0 6px 26px rgba(0, 240, 255, 0.18); border-radius: 14px; padding: 18px 20px; margin: 10px 0 14px 0;">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; border-bottom: 1px solid rgba(255,255,255,0.12); padding-bottom: 12px; margin-bottom: 12px;">
                    <div>
                        <div style="font-size: 11.5px; color: #00F0FF; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px;">
                            🎬 YÜKLENEN VİDEO CANLI ANALİZ RAPORU • {html.escape(video_meta['file_name'])}
                        </div>
                        <div style="font-size: 18px; font-weight: 900; color: #FFFFFF; margin-top: 3px;">
                            {video_eval['verdict']}
                        </div>
                        <div style="font-size: 12.5px; color: #CBD5E1; margin-top: 3px;">
                            {video_eval['verdict_summary']}
                        </div>
                    </div>
                    <div style="text-align: center; background: rgba(5, 19, 25, 0.78); border: 2px solid {video_eval['verdict_color']}; border-radius: 12px; padding: 10px 18px; min-width: 130px;">
                        <div style="font-size: 10.5px; color: #94A3B8; font-weight: 700; text-transform: uppercase;">VİDEO SKORU</div>
                        <div style="font-size: 30px; font-weight: 900; color: {video_eval['verdict_color']}; line-height: 1.1;">{video_eval['video_score']}<span style="font-size: 15px; color: #94A3B8;">/100</span></div>
                    </div>
                </div>
                <div style="display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; font-size: 11.5px;">
                    <div style="background: rgba(5,19,25,0.58); border-radius: 8px; padding: 8px 10px;">
                        <div style="color:#94A3B8;">🎣 İlk 3 sn Kanca</div>
                        <div style="font-size:17px; font-weight:800; color:#00F0FF;">{sub['hook_3s']}/100</div>
                    </div>
                    <div style="background: rgba(5,19,25,0.58); border-radius: 8px; padding: 8px 10px;">
                        <div style="color:#94A3B8;">⚡ Tempo &amp; Kesim</div>
                        <div style="font-size:17px; font-weight:800; color:#FFA34D;">{sub['pacing_cut']}/100</div>
                    </div>
                    <div style="background: rgba(5,19,25,0.58); border-radius: 8px; padding: 8px 10px;">
                        <div style="color:#94A3B8;">📱 Format &amp; Süre</div>
                        <div style="font-size:17px; font-weight:800; color:#6EE7B7;">{sub['format_platform']}/100</div>
                    </div>
                    <div style="background: rgba(5,19,25,0.58); border-radius: 8px; padding: 8px 10px;">
                        <div style="color:#94A3B8;">💡 Işık &amp; Netlik</div>
                        <div style="font-size:17px; font-weight:800; color:#E2E8F0;">{sub['visual_quality']}/100</div>
                    </div>
                    <div style="background: rgba(5,19,25,0.58); border-radius: 8px; padding: 8px 10px;">
                        <div style="color:#94A3B8;">🔊 Ses &amp; Altyazı</div>
                        <div style="font-size:17px; font-weight:800; color:#A78BFA;">{sub['audio_caption']}/100</div>
                    </div>
                </div>
            </div>
            """)

            # Video Preview + Concrete Uploaded-Video Recommendations Side-by-Side
            pv_col, rec_col = st.columns([0.9, 1.35])
            with pv_col:
                st.video(vid_bytes)
                m1, m2, m3 = st.columns(3)
                m1.metric("Süre", f"{video_meta['duration_sec']} sn")
                m2.metric("Format", video_meta["orientation"])
                m3.metric("Sahne Kesimi", f"{len(video_meta['cut_seconds'])} kesim")
                m4, m5, m6 = st.columns(3)
                m4.metric("Çözünürlük", f"{video_meta['width']}x{video_meta['height']}")
                m5.metric("Statik Oran", f"%{video_meta['static_ratio']:.0f}")
                m6.metric("Ses Kanalı", "Var ✅" if video_meta["has_audio"] else ("Yok ❌" if video_meta["has_audio"] is False else "Kontrol"))
                if thumbs:
                    st.caption("Kilit Kareler (Başlangıç → Orta → Final):")
                    tcols = st.columns(len(thumbs))
                    for col, (ts_lbl, tb) in zip(tcols, thumbs):
                        col.image(tb, caption=ts_lbl, use_container_width=True)

            with rec_col:
                st.markdown("#### 🛠️ Yüklediğiniz Video İçin Özel İyileştirme Önerileri")
                for rec in video_eval["recommendations"]:
                    p_tag = rec["priority"]
                    b_col = "#EF4444" if "KRİTİK" in p_tag else ("#F5821F" if "ÖNEMLİ" in p_tag else "#10B981")
                    _render_html(f"""
                    <div style="background: rgba(9, 34, 43, 0.85); border: 1px solid rgba(255,255,255,0.12); border-left: 4px solid {b_col}; border-radius: 8px; padding: 10px 13px; margin-bottom: 8px;">
                        <div style="font-size: 12.6px; font-weight: 800; color: #FFFFFF; margin-bottom: 3px;">
                            <span style="color: {b_col};">[{p_tag}]</span> {html.escape(rec['title'])}
                        </div>
                        <div style="font-size: 12px; color: #CBD5E1; line-height: 1.5;">{rec['action']}</div>
                    </div>
                    """)

                if video_eval["strengths"]:
                    str_li = "".join([f"<li style='margin-bottom:3px;'>{s}</li>" for s in video_eval["strengths"]])
                    _render_html(f"""
                    <div style="background: rgba(6, 78, 59, 0.25); border: 1px solid rgba(16, 185, 129, 0.45); border-radius: 8px; padding: 10px 13px; margin-top: 8px; font-size: 12px; color: #ECFDF5;">
                        <div style="font-weight: 800; color: #6EE7B7; margin-bottom: 4px;">✅ Videonuzda Tespit Edilen Güçlü Yanlar:</div>
                        <ul style="margin: 0; padding-left: 17px; line-height: 1.5;">{str_li}</ul>
                    </div>
                    """)

                # Downloadable Editor Report (.TXT)
                rep_lines = [
                    f"GEN-ART VIDEO ANALİZ & KURGU ÖNERİ RAPORU",
                    f"Dosya: {video_meta['file_name']} | Platform: {v_plat}",
                    f"Genel Video Skoru: {video_eval['video_score']}/100 — {video_eval['verdict']}",
                    f"Süre: {video_meta['duration_sec']} sn | Boyut: {video_meta['width']}x{video_meta['height']} ({video_meta['orientation']}) | FPS: {video_meta['fps']}",
                    f"Sahne Kesimi: {len(video_meta['cut_seconds'])} adet (Ort. {video_meta['avg_cut_interval']} sn) | Statik Oran: %{video_meta['static_ratio']}",
                    f"Alt Skorlar: Kanca {sub['hook_3s']} | Tempo {sub['pacing_cut']} | Format {sub['format_platform']} | Işık/Netlik {sub['visual_quality']} | Ses/Altyazı {sub['audio_caption']}",
                    "=" * 60,
                    "\nÖZEL ÖNERİLER:",
                ]
                for idx_r, rec in enumerate(video_eval["recommendations"], 1):
                    rep_lines.append(f"{idx_r}. [{rec['priority']}] {rec['title']}\n   -> {rec['action'].replace('**', '')}")
                if video_eval["strengths"]:
                    rep_lines.append("\nGÜÇLÜ YANLAR:")
                    for s in video_eval["strengths"]:
                        rep_lines.append(f"- {s.replace('**', '')}")

                st.download_button(
                    "📥 Bu Videonun Analiz & Kurgucu Öneri Raporunu İndir (.TXT)",
                    data="\n".join(rep_lines).encode("utf-8"),
                    file_name=f"GEN_ART_Video_Analiz_{os.path.splitext(video_meta['file_name'])[0]}.txt",
                    mime="text/plain",
                    use_container_width=True,
                    key="dl_uploaded_vid_report",
                )

            # Real Measured Motion & Static Energy Chart
            if motion_per_sec:
                st.markdown("#### 📈 Videonuzun Saniye Saniye Gerçek Görsel Hareket & Statiklik Ölçümü")
                fig_m = go.Figure()
                bar_colors = [
                    "#EF4444" if m < 4.5 else ("#00F0FF" if i in video_meta["cut_seconds"] else "#18AEBB")
                    for i, m in enumerate(motion_per_sec)
                ]
                fig_m.add_trace(
                    go.Bar(
                        x=list(range(len(motion_per_sec))),
                        y=motion_per_sec,
                        marker_color=bar_colors,
                        name="Görsel Hareket Enerjisi",
                        hovertemplate="Saniye %{x}s → Hareket: %{y:.1f}<extra></extra>",
                    )
                )
                fig_m.add_hline(
                    y=4.5,
                    line_dash="dot",
                    line_color="#FCA5A5",
                    annotation_text="Statik/Sıkıcı Eşik (Altı = Kırmızı, B-Roll/Zoom Gerekir)",
                    annotation_position="top right",
                )
                fig_m.update_layout(
                    xaxis_title="Video Saniyesi (sn)",
                    yaxis_title="Görsel Hareket Enerjisi",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(9,34,43,0.45)",
                    font=dict(color="#F8FAFC"),
                    height=240,
                    margin=dict(t=20, b=35, l=45, r=15),
                )
                st.plotly_chart(fig_m, use_container_width=True)

            st.markdown("---")

    # ------------------------------------------------------------------
    # STEP 2: SCRIPT & EDIT PARAMETERS (AUTO-SYNCED WHEN VIDEO UPLOADED)
    # ------------------------------------------------------------------
    with st.expander("✍️ 2. Senaryo, Kanca & İnce Kurgu Parametreleri (İsteğe Bağlı Düzenle)", expanded=(up_vid is None)):
        p2, p3 = st.columns(2)
        default_dur = int(round(video_meta.get("duration_sec") or 45))
        default_cut = float(video_meta.get("avg_cut_interval") or 4.5)
        v_dur = p2.number_input(
            "Video Süresi (sn)", min_value=10, max_value=180, value=max(10, min(default_dur, 180)), step=5, key="dop_dur"
        )
        v_cut = p3.number_input(
            "Görsel Kesme Sıklığı (sn)", min_value=1.0, max_value=15.0, value=max(1.0, min(default_cut, 15.0)), step=0.5, key="dop_cut"
        )

        v_hook = st.text_input(
            "İlk 3 Saniye Kancası (Hook)",
            value="Embriyolar mikroskop altında kusursuz görünebilir; ancak Down sendromlu bir embriyo da mikroskopta sağlıklı görünür — PGT-A olmadan ne kaybediyorsunuz?",
            key="dop_hook",
        )
        v_script = st.text_area(
            "Video Senaryosu / Akışı",
            value=DEFAULT_SAMPLE_SCRIPT,
            height=125,
            key="dop_script",
        )

        chk1, chk2, chk3 = st.columns(3)
        f_sub = chk1.checkbox("Dinamik Büyük Altyazı Var", value=True, key="dop_sub")
        f_sfx = chk2.checkbox("Müzik + SFX (Whoosh/Hit) Var", value=False, key="dop_sfx")
        f_loop = chk3.checkbox("Open-Loop (Merak Döngüsü) Var", value=False, key="dop_loop")

    # Run retention & director's timeline model (grounded in uploaded video if present!)
    res = _build_retention_and_edit_plan(
        duration_sec=int(v_dur),
        platform=v_plat,
        hook_text=v_hook,
        script_text=v_script,
        has_subtitles=f_sub,
        has_music_sfx=f_sfx,
        cut_frequency_sec=float(v_cut),
        has_open_loop=f_loop,
        motion_per_sec=motion_per_sec if motion_per_sec else None,
        video_eval=video_eval,
    )

    # ------------------------------------------------------------------
    # SECTION A: "Başaracak mı?" Verdict & KPIs
    # ------------------------------------------------------------------
    if not video_eval:
        if "🟢" in res["verdict"]:
            st.success(f"**Başaracak mı? → {res['verdict']}** — {res['verdict_detail']}")
        elif "🟡" in res["verdict"]:
            st.warning(f"**Başaracak mı? → {res['verdict']}** — {res['verdict_detail']}")
        else:
            st.error(f"**Başaracak mı? → {res['verdict']}** — {res['verdict_detail']}")

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("🔥 Dopamine Skoru", f"{res['overall_score']} / 100")
    k2.metric("🎣 3. Saniye Tutma", f"%{res['hook_3s_hold']}")
    k3.metric("🏁 Mevcut Tamamlama", f"%{res['completion_est']}")
    k4.metric(
        "🚀 Kurgu Sonrası Hedef",
        f"%{res['opt_completion_est']}",
        delta=f"+%{round(res['opt_completion_est'] - res['completion_est'], 1)}",
    )
    k5.metric("⚡ Tempo / Kurgu", f"{res['pacing_score']} / 100")

    # ------------------------------------------------------------------
    # SECTION B: Second-by-Second Viewer Drop-Off Curve
    # ------------------------------------------------------------------
    st.markdown("#### 📉 İzleyici Kaçıncı Saniyede Bırakıyor? (Saniye Bazlı Tutma Eğrisi)")
    fig_ret = go.Figure()
    fig_ret.add_trace(
        go.Scatter(
            x=res["seconds"],
            y=res["current_ret"],
            mode="lines",
            name="Mevcut Kurgu (% İzleyici)",
            line=dict(color="#F5821F", width=3),
            fill="tozeroy",
            fillcolor="rgba(245, 130, 31, 0.12)",
        )
    )
    fig_ret.add_trace(
        go.Scatter(
            x=res["seconds"],
            y=res["optimized_ret"],
            mode="lines",
            name="Dopamine Kurgu Sonrası Hedef (%)",
            line=dict(color="#00F0FF", width=3, dash="dash"),
        )
    )
    fig_ret.update_layout(
        xaxis_title="Video Saniyesi (sn)",
        yaxis_title="İzlemeye Devam Eden İzleyici (%)",
        yaxis=dict(range=[0, 105]),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F8FAFC"),
        height=310,
        margin=dict(t=15, b=35, l=45, r=15),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_ret, use_container_width=True)

    # ------------------------------------------------------------------
    # SECTION C: Weak Spots & Re-Edit Fixes
    # ------------------------------------------------------------------
    st.markdown("#### ✂️ Zayıf Yerleri Kurgula (Tespit Edilen Düşüş Noktaları & Çözüm)")
    st.dataframe(res["weak_spots"], use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # SECTION D: Director's Second-by-Second Timeline (Zoom, Music, Graphics)
    # ------------------------------------------------------------------
    st.markdown("#### 🎞️ Saniye Saniye Video Kurgu Planı (Ne Zaman Zoom, Müzik, SFX, Grafik, B-Roll?)")
    st.dataframe(res["timeline_df"], use_container_width=True, hide_index=True)

    st.download_button(
        "📥 Saniye Saniye Kurgu Planını Kurgucu İçin CSV İndir",
        data=res["timeline_df"].to_csv(index=False).encode("utf-8-sig"),
        file_name=f"genart_dopamine_kurgu_plani_{v_dur}sn.csv",
        mime="text/csv",
    )

    _render_html("""
    <div class="section-card" style="margin-top: 12px;">
        <div class="section-header">
            <span>🏆 Videonun Sonuna Kadar İzlenmesi İçin 5 Altın Dopamine Kuralı</span>
            <span class="tag">dopamine skill</span>
        </div>
        <div style="font-size: 12.8px; color: #CBD5E1; line-height: 1.65;">
            1. <b>Sıfır Isınma (0.0s Kuralı):</b> "Merhaba, ben Dr..." girişini tamamen kesin; ilk karede doğrudan <b>Kayıp Çerçevesi (Ne Kaybeder?)</b> ile girin.<br/>
            2. <b>Her 2.5–3 Saniyede Pattern Interrupt:</b> Göz aynı çerçeveye 3 saniyeden fazla bakarsa beyin kaydırma refleksi üretir — %110 punch-in zoom, B-roll veya grafik kartıyla çerçeveyi kırın.<br/>
            3. <b>Open Loop (Açık Merak Döngüsü):</b> 5. saniyede cevabın en kritik parçasını sona sakladığınızı söyleyin (<i>"Ama hastaların %80'inin atladığı asıl detay videonun sonunda..."</i>).<br/>
            4. <b>Ses Tasarımı (SFX &amp; Sessizlik):</b> Önemli geçişlerde Whoosh/Pop SFX kullanın; son Chris Voss sorusundan 1 saniye önce müziği aniden keserek tüm dikkati cümleye kilitleyin.<br/>
            5. <b>Jeneriksiz Loop Kapanış:</b> "Takip etmeyi unutmayın" demek yerine son cümleyi ilk cümleye bağlayın ve <b>Chris Voss Calibrated Question</b> ile yorum/DM tetikleyin.
        </div>
    </div>
    """)


def _render_competitor_url_and_whisper_tab():
    _render_html("""
    <div class="section-card">
        <div class="section-header">
            <span>🔎 Rakip &amp; Kendi Videolarınızı URL ile Çekip Analiz Edin (yt-dlp + FFmpeg + Whisper)</span>
            <span class="tag">Agent Reach • yt-dlp • Whisper</span>
        </div>
        <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
            YouTube, Instagram Reels veya TikTok linkini yapıştırın; <b>yt-dlp</b> ile gerçek izlenme, beğeni, yorum, süre ve altyazı bilgilerini çekip <b>GEN-ART karşı hamlesini</b> çıkarın. İsterseniz video/ses dosyası yükleyip <b>FFmpeg + Whisper</b> ile saniye bazlı transkript alın.
        </div>
    </div>
    """)

    u1, u2 = st.columns([3.0, 1.0])
    vid_url = u1.text_input(
        "Rakip veya Kendi Video URL'niz (YouTube, Shorts, Reels, TikTok)",
        placeholder="https://www.youtube.com/watch?v=... veya https://www.youtube.com/shorts/...",
        key="ytdlp_target_url",
    )
    fetch_btn = u2.button("📥 Video Verisini Çek (yt-dlp)", type="primary", use_container_width=True)

    if fetch_btn:
        if not vid_url.strip():
            st.warning("Lütfen geçerli bir video URL'si girin.")
        else:
            with st.spinner("yt-dlp ile video metrikleri ve altyazı izleri çekiliyor..."):
                st.session_state["last_ytdlp_info"] = fetch_video_info_ytdlp(vid_url)

    info = st.session_state.get("last_ytdlp_info")
    if info:
        if info.get("ok"):
            st.success(f"Video verisi alındı: **{info['title']}** ({info['uploader']} • {info['platform']})")
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("👁️ İzlenme", f"{info['views']:,}")
            m2.metric("👍 Beğeni", f"{info['likes']:,}", delta=f"%{info['like_rate']}")
            m3.metric("💬 Yorum", f"{info['comments']:,}", delta=f"%{info['comment_rate']}")
            m4.metric("⏱️ Süre", f"{info['duration_sec']} sn")
            m5.metric("📝 Altyazı Dili", f"{len(info['subtitles_langs']) + len(info['auto_captions_langs'])} kanal")

            c_img, c_diag = st.columns([0.9, 1.5])
            with c_img:
                if info.get("thumbnail"):
                    st.image(info["thumbnail"], use_container_width=True)
            with c_diag:
                dur = info["duration_sec"]
                eng_note = (
                    "🟢 Güçlü beğeni etkileşimi (%3+)"
                    if info["like_rate"] >= 3.0
                    else "🟡 Ortalama / geliştirilebilir etkileşim"
                )
                pacing_note = (
                    "Kısa/Reels formatına uygun (≤60 sn)"
                    if dur <= 60
                    else "Uzun format — ilk 15 sn'de yüksek drop-off riski; GEN-ART bunu 45 sn dikey özetle geçebilir."
                )
                st.markdown(f"**Etkileşim Teşhisi:** {eng_note}")
                st.markdown(f"**Format & Tempo:** {pacing_note}")
                st.markdown(
                    "**GEN-ART Karşı Hamle Önerisi:** Bu videonun konusunu **'GEN-ART'ta Olmazsa Ne Kaybeder?' (2. uçuş + €3.000+ maliyet + biyolojik zaman)** açısıyla 35–45 sn dikey videoya çevirip sonuna **Chris Voss Calibrated Question** ekleyin."
                )
                if info.get("description"):
                    with st.expander("📄 Video Açıklaması", expanded=False):
                        st.write(info["description"])
        else:
            st.error(f"Video bilgisi çekilemedi: {info.get('error')}")

    st.markdown("---")
    st.markdown("#### 🎙️ Video / Ses Dosyasını Metne Çevir (FFmpeg + Faster-Whisper)")
    w_file = st.file_uploader(
        "Transkript çıkarılacak video veya ses dosyası (.mp4, .mov, .mp3, .wav, .m4a)",
        type=["mp4", "mov", "mp3", "wav", "m4a", "webm"],
        key="whisper_upload",
    )
    w_model = st.selectbox("Whisper Model Boyutu (CPU Hızı)", ["tiny", "base"], index=0, key="whisper_model_size")
    if st.button("🗣️ Sesi Metne Çevir (Whisper)", key="run_whisper_btn"):
        if w_file is None:
            st.warning("Önce bir video veya ses dosyası yükleyin.")
        else:
            suffix = os.path.splitext(w_file.name)[1] or ".mp4"
            tmp_media = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(w_file.read())
                    tmp_media = tmp.name
                with st.spinner("FFmpeg + Faster-Whisper transkripsiyon yapıyor (ilk çalışmada model indirilebilir)..."):
                    transcript, err = transcribe_media_whisper(tmp_media, model_size=w_model)
                if err:
                    st.error(f"Transkripsiyon hatası: {err}")
                else:
                    st.success("Transkripsiyon tamamlandı!")
                    st.text_area("Zaman Damgalı Transkript", value=transcript, height=220, key="whisper_result_box")
            finally:
                if tmp_media and os.path.exists(tmp_media):
                    try:
                        os.remove(tmp_media)
                    except OSError:
                        pass


def _render_edgetts_and_hyperframes_tab():
    status = get_tooling_status()
    _render_html("""
    <div class="section-card">
        <div class="section-header">
            <span>🎙️ EdgeTTS Çok Dilli Seslendirme &amp; HyperFrames Video Üretim Stüdyosu</span>
            <span class="tag">EdgeTTS • HyperFrames • FFmpeg</span>
        </div>
        <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
            Video senaryonuzu <b>TR, EN, DE, AR, RU</b> dillerinde doğal yapay zeka sesiyle anında <b>MP3</b> olarak seslendirin ve <b>HyperFrames (HTML-to-Video)</b> 9:16 dikey şablonunu indirip kurgu/render sürecini hızlandırın.
        </div>
    </div>
    """)

    # Live Tooling Status Badges
    st_cols = st.columns(5)
    st_cols[0].metric("yt-dlp", "✅ Aktif" if status["yt-dlp"] else "⚠️ Yok")
    st_cols[1].metric("EdgeTTS", "✅ Aktif" if status["edge-tts"] else "⚠️ Yok")
    st_cols[2].metric("FFmpeg", "✅ Aktif" if status["ffmpeg"] else "⚠️ Yok")
    st_cols[3].metric("Whisper", "✅ Yerel Aktif" if status["faster-whisper"] else "ℹ️ Sadece Yerel")
    st_cols[4].metric("HyperFrames", "✅ Skill Kurulu" if status["hyperframes_skills"] else "ℹ️ Şablon Hazır")

    c_tts, c_hf = st.columns([1.05, 1.05])

    with c_tts:
        st.markdown("#### 🔊 1. Çok Dilli Neural Seslendirme (EdgeTTS)")
        voice_label = st.selectbox("Ses & Dil Seçimi", list(EDGE_VOICES.keys()), key="edgetts_voice")
        rate_pct = st.slider("Konuşma Hızı (%)", min_value=-15, max_value=25, value=5, step=5, key="edgetts_rate")
        tts_text = st.text_area(
            "Seslendirilecek Video Metni",
            value=(
                "Bir başarısız tüp bebek denemesi size sadece bütçe değil, kaç aylık biyolojik zaman kaybettiriyor? "
                "Ankara'daki GEN-ART'ta aynı binadaki Mikrogen genetik laboratuvarı sayesinde 17 günde tek seyahatte Express NGS planlanabiliyor. "
                "Mevcut raporlarınızı göstermeden yeni bir denemeye başlamak planlarınızı nasıl etkiler?"
            ),
            height=140,
            key="edgetts_text",
        )
        if st.button("🎙️ MP3 Seslendirme Üret (EdgeTTS)", type="primary", use_container_width=True):
            with st.spinner("EdgeTTS neural seslendirme üretiyor..."):
                audio_bytes, err = generate_edge_tts_mp3(
                    text=tts_text, voice=EDGE_VOICES[voice_label], rate_pct=rate_pct
                )
            if err:
                st.error(f"Seslendirme hatası: {err}")
            elif audio_bytes:
                st.session_state["last_edgetts_mp3"] = audio_bytes
                st.success("MP3 seslendirme hazır!")

        if st.session_state.get("last_edgetts_mp3"):
            st.audio(st.session_state["last_edgetts_mp3"], format="audio/mp3")
            st.download_button(
                "📥 Seslendirmeyi MP3 Olarak İndir",
                data=st.session_state["last_edgetts_mp3"],
                file_name="genart_edgetts_voiceover.mp3",
                mime="audio/mpeg",
            )

    with c_hf:
        st.markdown("#### 🎬 2. HyperFrames 9:16 Video Kompozisyonu Üretici")
        hf_hook = st.text_input(
            "Hook (0–3 sn)",
            value="PGT-A için neden 2 kez uçup €3.000+ ekstra harcayasınız?",
            key="hf_hook",
        )
        hf_loss = st.text_input(
            "Kayıp Çerçevesi (Ne Kaybeder?)",
            value="Dış laboratuvara bağımlı kliniklerde 2. uçuş, çift iş izni ve 2 ay bekleme kaybı.",
            key="hf_loss",
        )
        hf_sol = st.text_input(
            "GEN-ART Farkı",
            value="Aynı binada Mikrogen Genetik Lab • 17 Günde Express NGS Taze Transfer (ST-0625)",
            key="hf_sol",
        )
        hf_cta = st.text_input(
            "Chris Voss Kapanış Sorusu",
            value="Mevcut raporlarınızı göstermeden yeni denemeye başlamak planlarınızı nasıl etkiler?",
            key="hf_cta",
        )
        hf_dur = st.slider("Kompozisyon Süresi (sn)", min_value=10, max_value=45, value=15, step=5, key="hf_dur")

        hf_html = build_hyperframes_html(hf_hook, hf_loss, hf_sol, hf_cta, duration_sec=hf_dur)
        st.download_button(
            "📥 HyperFrames index.html İndir (npx hyperframes render için)",
            data=hf_html.encode("utf-8"),
            file_name="index.html",
            mime="text/html",
            use_container_width=True,
        )
        st.caption(
            "Yerelde MP4 render almak için: `npx hyperframes preview` veya `npx hyperframes render` (Node.js v26 + FFmpeg hazır)."
        )
