"""
Video Studio Integration Layer for GEN-ART:
- yt-dlp: Fetch competitor & own video metadata, engagement stats, and captions from YouTube/Reels/TikTok
- edge-tts: Generate natural multilingual neural voiceovers (TR, EN, DE, AR, RU) as MP3
- ffmpeg (imageio-ffmpeg / system): Audio extraction & media processing
- faster-whisper: Local CPU speech-to-text transcription with timestamps
- HyperFrames: Generate ready-to-render 9:16 HTML/CSS/GSAP video compositions for GEN-ART
"""

import asyncio
import html as html_lib
import os
import shutil
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Tuple

try:
    import yt_dlp

    YTDLP_AVAILABLE = True
except ImportError:
    YTDLP_AVAILABLE = False

try:
    import edge_tts

    EDGETTS_AVAILABLE = True
except ImportError:
    EDGETTS_AVAILABLE = False

try:
    from faster_whisper import WhisperModel

    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

try:
    import imageio_ffmpeg

    FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG_BIN = shutil.which("ffmpeg")


EDGE_VOICES = {
    "🇹🇷 Türkçe — Emel (Kadın, Doğal)": "tr-TR-EmelNeural",
    "🇹🇷 Türkçe — Ahmet (Erkek, Otoriter)": "tr-TR-AhmetNeural",
    "🇬🇧 İngilizce (UK) — Sonia (Kadın)": "en-GB-SoniaNeural",
    "🇺🇸 İngilizce (US) — Guy (Erkek)": "en-US-GuyNeural",
    "🇩🇪 Almanca — Katja (Kadın)": "de-DE-KatjaNeural",
    "🇩🇪 Almanca — Conrad (Erkek)": "de-DE-ConradNeural",
    "🇸🇦 Arapça — Zariyah (Kadın)": "ar-SA-ZariyahNeural",
    "🇦🇪 Arapça — Hamdan (Erkek)": "ar-AE-HamdanNeural",
    "🇷🇺 Rusça — Svetlana (Kadın)": "ru-RU-SvetlanaNeural",
    "🇷🇺 Rusça — Dmitry (Erkek)": "ru-RU-DmitryNeural",
}


def get_tooling_status() -> Dict[str, Any]:
    return {
        "yt-dlp": YTDLP_AVAILABLE,
        "edge-tts": EDGETTS_AVAILABLE,
        "faster-whisper": WHISPER_AVAILABLE,
        "ffmpeg": bool(FFMPEG_BIN),
        "ffmpeg_path": FFMPEG_BIN or "",
        "hyperframes_skills": os.path.exists(
            os.path.expanduser("~/.gemini/config/skills/hyperframes/SKILL.md")
        ),
    }


def fetch_video_info_ytdlp(url: str) -> Dict[str, Any]:
    """Fetches video metadata & engagement metrics via yt-dlp without downloading the full video."""
    if not YTDLP_AVAILABLE:
        return {"ok": False, "error": "yt-dlp kütüphanesi bu ortamda kurulu değil."}

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": False,
        "noplaylist": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url.strip(), download=False)
        if not info:
            return {"ok": False, "error": "Video bilgisi alınamadı."}

        views = int(info.get("view_count") or 0)
        likes = int(info.get("like_count") or 0)
        comments = int(info.get("comment_count") or 0)
        duration = int(info.get("duration") or 0)

        like_rate = round((likes / views) * 100, 2) if views > 0 else 0.0
        comment_rate = round((comments / views) * 100, 2) if views > 0 else 0.0

        subs = list((info.get("subtitles") or {}).keys())
        auto_subs = list((info.get("automatic_captions") or {}).keys())

        return {
            "ok": True,
            "title": info.get("title") or "Başlıksız",
            "uploader": info.get("uploader") or info.get("channel") or "Bilinmiyor",
            "platform": info.get("extractor_key") or "Web",
            "duration_sec": duration,
            "views": views,
            "likes": likes,
            "comments": comments,
            "like_rate": like_rate,
            "comment_rate": comment_rate,
            "upload_date": info.get("upload_date") or "",
            "description": (info.get("description") or "")[:1200],
            "thumbnail": info.get("thumbnail") or "",
            "subtitles_langs": subs[:8],
            "auto_captions_langs": auto_subs[:8],
            "webpage_url": info.get("webpage_url") or url,
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def generate_edge_tts_mp3(text: str, voice: str, rate_pct: int = 0) -> Tuple[Optional[bytes], Optional[str]]:
    """Generates an MP3 voiceover using Microsoft Edge Neural TTS."""
    if not EDGETTS_AVAILABLE:
        return None, "edge-tts kütüphanesi bu ortamda kurulu değil."

    clean_text = text.strip()
    if not clean_text:
        return None, "Seslendirilecek metin boş olamaz."

    rate_str = f"+{rate_pct}%" if rate_pct >= 0 else f"{rate_pct}%"

    async def _run(out_path: str) -> None:
        communicate = edge_tts.Communicate(clean_text, voice=voice, rate=rate_str)
        await communicate.save(out_path)

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tmp_path = tmp.name
        asyncio.run(_run(tmp_path))
        with open(tmp_path, "rb") as f:
            audio_bytes = f.read()
        return audio_bytes, None
    except Exception as exc:
        return None, str(exc)
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def transcribe_media_whisper(media_path: str, model_size: str = "tiny") -> Tuple[Optional[str], Optional[str]]:
    """Extracts audio via ffmpeg (if available) and transcribes with faster-whisper."""
    if not WHISPER_AVAILABLE:
        return None, "faster-whisper bu ortamda kurulu değil (yerel Windows ortamında aktif)."

    wav_path = None
    target_audio = media_path
    try:
        if FFMPEG_BIN:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                wav_path = tmp.name
            cmd = [
                FFMPEG_BIN,
                "-y",
                "-i",
                media_path,
                "-ar",
                "16000",
                "-ac",
                "1",
                wav_path,
            ]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            target_audio = wav_path

        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        segments, info = model.transcribe(target_audio, beam_size=1)
        lines: List[str] = []
        for seg in segments:
            s0 = int(seg.start)
            s1 = int(seg.end)
            lines.append(f"[{s0 // 60:02d}:{s0 % 60:02d} - {s1 // 60:02d}:{s1 % 60:02d}] {seg.text.strip()}")
        header = f"Algılanan Dil: {info.language} (%{round(info.language_probability * 100, 1)})\n\n"
        return header + "\n".join(lines), None
    except Exception as exc:
        return None, str(exc)
    finally:
        if wav_path and os.path.exists(wav_path):
            try:
                os.remove(wav_path)
            except OSError:
                pass


def build_hyperframes_html(
    hook_text: str,
    loss_point: str,
    solution_point: str,
    voss_cta: str,
    duration_sec: int = 15,
) -> str:
    """Generates a ready-to-render 9:16 HyperFrames HTML composition for GEN-ART Reels/Shorts."""
    h = html_lib.escape(hook_text.strip() or "Bir başarısız IVF denemesi size kaç ay kaybettiriyor?")
    l = html_lib.escape(loss_point.strip() or "2 kez uçmak = €3.000+ ek masraf & çift iş izni kaybı")
    s = html_lib.escape(solution_point.strip() or "GEN-ART Ankara + Mikrogen Lab: 17 Günde Express NGS")
    c = html_lib.escape(voss_cta.strip() or "Raporlarınızı göstermeden yeni döngüye başlamak planlarınızı nasıl etkiler?")
    dur = max(10, min(int(duration_sec), 60))

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <title>GEN-ART HyperFrames 9:16 Composition</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 1080px; height: 1920px; overflow: hidden;
      background: radial-gradient(circle at 20% 20%, #09222B 0%, #051319 65%, #02080D 100%);
      color: #F8FAFC; font-family: 'Inter', 'Segoe UI', sans-serif;
    }}
    .stage {{ position: relative; width: 1080px; height: 1920px; padding: 120px 84px; display: flex; flex-direction: column; justify-content: space-between; }}
    .badge {{ display: inline-block; padding: 14px 28px; border-radius: 999px; border: 2px solid #00F0FF; color: #00F0FF; font-size: 28px; font-weight: 800; letter-spacing: 1px; background: rgba(0,240,255,0.1); }}
    .card {{ background: rgba(9, 34, 43, 0.85); border: 2px solid rgba(0, 240, 255, 0.35); border-radius: 36px; padding: 64px; box-shadow: 0 24px 80px rgba(0,0,0,0.55); }}
    .kicker {{ font-size: 30px; font-weight: 800; color: #F5821F; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 24px; }}
    .headline {{ font-size: 64px; font-weight: 900; line-height: 1.18; color: #FFFFFF; margin-bottom: 36px; }}
    .sub {{ font-size: 40px; line-height: 1.4; color: #CBD5E1; }}
    .cta {{ margin-top: 40px; padding: 36px; border-radius: 24px; background: linear-gradient(135deg, rgba(0,240,255,0.18), rgba(245,130,31,0.18)); border: 2px solid #00F0FF; font-size: 38px; font-weight: 700; color: #FFFFFF; }}
    .footer {{ display: flex; justify-content: space-between; font-size: 26px; color: #94A3B8; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="genart-reel-9x16" data-width="1080" data-height="1920" data-fps="30" data-duration="{dur}">
    <div class="stage">
      <div><span class="badge">GEN-ART ANKARA • ST-0625 • IN-HOUSE MİKROGEN LAB</span></div>
      <div class="card">
        <div class="kicker">⚡ İLK 3 SANİYE KANCASI</div>
        <div class="headline">{h}</div>
        <div class="sub">📉 <b>Ne Kaybedersiniz?</b> {l}<br/><br/>🧬 <b>GEN-ART Farkı:</b> {s}</div>
        <div class="cta">🎙️ {c}</div>
      </div>
      <div class="footer">
        <span>genart.com.tr • @genart.global</span>
        <span>İlk 4 Saat Çok Dilli WhatsApp SLA</span>
      </div>
    </div>
  </div>
</body>
</html>
"""
