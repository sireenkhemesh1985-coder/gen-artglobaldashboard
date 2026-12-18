"""
Module 12: Dopamine Video Retention, Drop-Off & Second-by-Second Edit Analyzer
Provides:
- "Başaracak mı?" (Will It Succeed / Viral Verdict & Completion Rate Forecast)
- Second-by-Second Viewer Drop-Off & Retention Curve (Mevcut vs Dopamine Kurgu)
- Weak Spot Detection & Re-Edit Fixes ("Zayıf Yerleri Kurgula")
- Director's Timeline ("Ne Zaman Ne Olsun: Zoom, Müzik/SFX, Grafik, Altyazı, B-Roll")
- Optional real .mp4/.mov frame & motion-energy analysis via OpenCV (when available)
"""

import os
import re
import tempfile
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from utils.loss_voss_framework import render_loss_and_voss_section
from utils.country_video_recommender import render_country_root_cause_video_studio

try:
    import cv2

    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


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


def _analyze_uploaded_video_motion(video_path: str) -> Tuple[Dict[str, Any], List[float], List[bytes]]:
    """Extracts duration, resolution, per-second motion energy, and 4 keyframe thumbnails."""
    meta: Dict[str, Any] = {
        "duration_sec": None,
        "width": None,
        "height": None,
        "fps": None,
        "orientation": "Bilinmiyor",
    }
    motion_per_sec: List[float] = []
    thumbs: List[bytes] = []

    if not CV2_AVAILABLE or not os.path.exists(video_path):
        return meta, motion_per_sec, thumbs

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return meta, motion_per_sec, thumbs

    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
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

        total_secs = min(int(duration), 120)
        prev_gray = None
        for sec in range(max(total_secs, 1)):
            idx = min(int(sec * fps), max(frame_count - 1, 0))
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if not ok or frame is None:
                motion_per_sec.append(0.0)
                continue
            small = cv2.resize(frame, (160, 90))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            if prev_gray is not None:
                diff = float(np.mean(cv2.absdiff(gray, prev_gray)))
                motion_per_sec.append(round(diff, 2))
            else:
                motion_per_sec.append(12.0)
            prev_gray = gray

        # 4 keyframes
        if frame_count > 0:
            for pos in [0.02, 0.30, 0.62, 0.90]:
                idx = min(int(frame_count * pos), frame_count - 1)
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ok, frame = cap.read()
                if ok and frame is not None:
                    h, w = frame.shape[:2]
                    scale = 480 / max(h, w) if max(h, w) > 480 else 1.0
                    resized = cv2.resize(frame, (int(w * scale), int(h * scale)))
                    ok_enc, buf = cv2.imencode(".jpg", resized, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                    if ok_enc:
                        thumbs.append(buf.tobytes())
    finally:
        cap.release()

    return meta, motion_per_sec, thumbs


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
            "bilmiyor", "uçmak", "zaman", "how", "what", "lose", "mistake",
        ]
        if any(k in lower_hook for k in loss_or_voss):
            hook_score += 16
        if any(bad in lower_hook for bad in ["merhaba", "hoş geldiniz", "bugün sizlere", "hello everyone"]):
            hook_score -= 22
    hook_score = int(np.clip(hook_score, 15, 97))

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

    # CTA / Payoff score
    cta_score = 45
    if any(w in lower_script for w in ["whatsapp", "yorum", "kaydet", "nasıl", "dm", "link", "sorun", "incele"]):
        cta_score += 32
    if "?" in script_text[-140:] if script_text else False:
        cta_score += 14
    cta_score = int(np.clip(cta_score, 25, 96))

    # Build second-by-second retention curve
    seconds = list(range(0, dur + 1))
    current_ret = [100.0]
    optimized_ret = [100.0]

    # Initial 0-3s drop depends heavily on hook_score
    hook_3s_hold = 42.0 + (hook_score * 0.48)  # ~50% to ~88%
    opt_3s_hold = min(92.0, hook_3s_hold + 11.0)

    # Identify weak spots (seconds where viewer drops fastest)
    weak_spots: List[Dict[str, Any]] = []

    for s in range(1, dur + 1):
        prev_c = current_ret[-1]
        prev_o = optimized_ret[-1]

        if s <= 3:
            step_c = (100.0 - hook_3s_hold) / 3.0
            step_o = (100.0 - opt_3s_hold) / 3.0
        else:
            # Base decay per second
            base_decay = (55.0 / max(dur, 15)) * (1.25 if cut_frequency_sec > 4.5 else 0.85)
            if not has_subtitles:
                base_decay *= 1.18
            if not has_music_sfx:
                base_decay *= 1.10
            if not has_open_loop and s > dur * 0.35:
                base_decay *= 1.15

            # Extra drop if uploaded video has low visual motion (static talking head)
            if motion_per_sec and s - 1 < len(motion_per_sec):
                if motion_per_sec[s - 1] < 3.5:
                    base_decay *= 1.55
            else:
                # Simulated mid-video dip around 30%-45% and 70%-82%
                if int(dur * 0.28) <= s <= int(dur * 0.42):
                    base_decay *= 1.50
                elif int(dur * 0.68) <= s <= int(dur * 0.80):
                    base_decay *= 1.35

            step_c = base_decay
            step_o = base_decay * 0.52

        current_ret.append(round(max(8.0, prev_c - step_c), 1))
        optimized_ret.append(round(max(18.0, prev_o - step_o), 1))

    # Populate weak spots with concrete re-edit instructions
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
            "Nasıl Kurgula? (Aksiyon)": "Bu aralığı 1.12x hızlandır veya 2 sn B-Roll (Mikrogen laboratuvarı / grafik kartı) bindir. 'Ama asıl gizli kayıp birazdan anlatacağım 3. madde...' open-loop cümlesini ekle.",
        }
    )

    late_start = max(mid_end + 2, int(dur * 0.66))
    late_end = min(dur - 2, int(dur * 0.82))
    late_loss = round(current_ret[late_start] - current_ret[late_end], 1)
    weak_spots.append(
        {
            "Zaman Aralığı": f"{_fmt_sec(late_start)} – {_fmt_sec(late_end)}",
            "Tahmini Kayıp": f"-{late_loss}%",
            "Neden Bırakıyor?": "İzleyici ana cevabı aldığını düşünüp videonun bitmesini beklemeden kaydırıyor.",
            "Nasıl Kurgula? (Aksiyon)": "Riser + Beat Drop SFX ile tempo değiştir; ekrana somut karşılaştırma grafiği ('2 Uçuş vs 17 Gün Tek Seyahat') getirerek son saniyeye kadar bağla.",
        }
    )

    end_start = max(late_end, dur - 6)
    weak_spots.append(
        {
            "Zaman Aralığı": f"{_fmt_sec(end_start)} – {_fmt_sec(dur)}",
            "Tahmini Kayıp": f"-{round(current_ret[end_start] - current_ret[dur], 1)}%",
            "Neden Bırakıyor?": "'Videoyu beğenip takip etmeyi unutmayın' klişesi anında çıkışı tetikler.",
            "Nasıl Kurgula? (Aksiyon)": "Kapanış jeneriğini tamamen sil! Chris Voss Calibrated Question ('Mevcut raporlarınızı göstermeden yeni denemeye başlamak planlarınızı nasıl etkiler?') ile keskin bitir ve döngüye (loop) bağla.",
        }
    )

    completion_est = current_ret[-1]
    opt_completion_est = optimized_ret[-1]
    overall_score = int(
        np.clip(
            round(hook_score * 0.36 + pacing_score * 0.34 + cta_score * 0.15 + completion_est * 0.30),
            18,
            96,
        )
    )

    if overall_score >= 75:
        verdict = "🟢 BAŞARACAK — YAYINA HAZIR"
        verdict_detail = "İlk 3 saniye tutma ve tempo dengesi güçlü. Aşağıdaki mikro SFX/zoom dokunuşlarıyla tamamlama oranını daha da yukarı taşıyabilirsiniz."
    elif overall_score >= 55:
        verdict = "🟡 POTANSİYEL VAR — ÖNCE ZAYIF YERLERİ KURGULA"
        verdict_detail = f"Konu güçlü ancak orta bölümde izleyici kaybı var. Zayıf noktaları kurgulayarak sonuna kadar izlenme oranını %{completion_est} → %{opt_completion_est} bandına çıkarabilirsiniz."
    else:
        verdict = "🔴 RİSKLİ — HOOK & TEMPOYU YENİDEN KURGULA"
        verdict_detail = "Mevcut haliyle ilk 3–8 saniyede yüksek izleyici kaybı beklenir. Yayınlamadan önce açılış kancasını değiştirin ve 2.5–3 saniyede bir görsel kesme ekleyin."

    # Build Second-by-Second Director's Edit Timeline ("Ne Zaman Ne Olsun")
    timeline_blocks = [
        (
            0,
            min(3, dur),
            "🎣 HOOK (Kaydırmayı Durdur)",
            "%115 Hızlı Punch-In Zoom (0.0s → 0.4s)",
            "Whoosh + Deep Bass Hit (0.0s), Müzik sessiz başlasın",
            "Büyük Sarı/Kırmızı 3-5 Kelimelik Altyazı (Ekran Ortası)",
            "İzleyiciye 3 saniyede ne kaybedeceğini göster; 'Merhaba' deme!",
        ),
        (
            min(3, dur),
            min(9, dur),
            "🔓 OPEN LOOP (Merak Döngüsü)",
            "Hafif Zoom-Out (%100) + 2.5 sn'de Jump-Cut",
            "Merak / Gerilim Ritmi Girişi (-18 dB) + Pop SFX",
            "Kayıp Vurgusu Grafik Kartı ('€3.000+ Ek Uçuş' / '6-12 Ay Zaman')",
            "Sonunda vereceğin çözümü işaret et: 'Bunu önlemenin 17 günlük yolu...'",
        ),
        (
            min(9, dur),
            int(dur * 0.48),
            "⚡ PATTERN INTERRUPT #1 (Görsel Şok)",
            "B-Roll Geçişi + Yavaş Ken Burns Zoom-In (%108)",
            "Whoosh Geçiş SFX + Tempo Artışı",
            "Mikrogen Lab / Klinik B-Roll + Ekranda 1-2-3 Madde İkonları",
            "Tek açı konuşmayı kır; statik beyin yorgunluğunu sıfırla.",
        ),
        (
            int(dur * 0.48),
            int(dur * 0.78),
            "🧬 KANIT & ÇÖZÜM (Payoff Hazırlığı)",
            "Sıkı Yakın Çekim (Close-Up) + 3 sn'de Bir Açı Değişimi",
            "Riser SFX → Pozitif / Güven Veren Melodiye Geçiş (-16 dB)",
            "Karşılaştırma Grafiği (Standart 2 Seyahat vs GEN-ART 17 Gün Express NGS)",
            "Otorite + Bilimsel Kanıt (ST-0625, Prof. Dr. Volkan Baltacı) ver.",
        ),
        (
            int(dur * 0.78),
            dur,
            "🎙️ CHRIS VOSS KAPANIŞ & LOOP CTA",
            "%112 Odak Zoom (Göz Teması) — Jeneriksiz Keskin Bitiş",
            "Müzik 1.5 sn Önce Kesilsin (Sessizlik Dikkat Çeker) + Ding SFX",
            "Sabit WhatsApp / Ön Test Listesi Kartı + Ekranda Kalibre Soru",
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
            <b>dopamine</b> skilli + izleyici tutma mühendisliği: Videonun <b>başarıp başarmayacağını</b>, <b>kaçıncı saniyede bırakıldığını</b>, <b>ülke kapasitesi &amp; geliş kök nedenine göre hazır video senaryolarını</b> ve <b>"Ne Kaybeder?" (Loss Framing)</b> kancalarını tek ekranda yönetin.
        </div>
    </div>
    """)

    tab_dop_analyze, tab_dop_country, tab_dop_loss = st.tabs([
        "🎬 1. Saniye Saniye Retention & Kurgu Analizi",
        "🎯 2. Ülke Kapasitesi & Geliş Kök Nedenine Göre Video Önerileri (12 Pazar)",
        "📉 3. Hasta Ne Kaybeder? (Loss Framing) & Chris Voss Kancaları"
    ])

    with tab_dop_country:
        render_country_root_cause_video_studio(key_prefix="m12_cvr")

    with tab_dop_loss:
        render_loss_and_voss_section(channel="video", key_prefix="m12_lv")

    with tab_dop_analyze:
        _render_dopamine_core_analyzer()


def _render_dopamine_core_analyzer():

    c_in, c_prev = st.columns([1.25, 0.95])

    motion_per_sec: List[float] = []
    video_meta: Dict[str, Any] = {}
    thumbs: List[bytes] = []
    temp_path: Optional[str] = None

    with c_prev:
        st.markdown("#### 1. Video Yükle (Opsiyonel — Gerçek Hareket Analizi)")
        up_vid = st.file_uploader(
            "Video dosyası (.mp4, .mov, .webm)",
            type=["mp4", "mov", "webm", "mkv"],
            key="dop_video_upload",
        )
        if up_vid is not None:
            suffix = os.path.splitext(up_vid.name)[1] or ".mp4"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(up_vid.read())
                temp_path = tmp.name
            st.video(temp_path)
            video_meta, motion_per_sec, thumbs = _analyze_uploaded_video_motion(temp_path)
            if video_meta.get("duration_sec"):
                vm1, vm2, vm3 = st.columns(3)
                vm1.metric("Süre", f"{video_meta['duration_sec']} sn")
                vm2.metric("Format", video_meta.get("orientation", "-"))
                vm3.metric("FPS", f"{video_meta.get('fps', '-')}")
            if thumbs:
                st.caption("Otomatik çıkarılan kilit kareler (Hook → Orta → Final):")
                tcols = st.columns(len(thumbs))
                for col, tb in zip(tcols, thumbs):
                    col.image(tb, use_container_width=True)
        else:
            st.info(
                "💡 Video yüklemeden de aşağıdaki senaryo ve kurgu parametreleriyle anlık **Drop-Off, Başarı Tahmini ve Saniye Saniye Kurgu Planı** alabilirsiniz. `.mp4` yüklerseniz her saniyenin gerçek görsel hareket/statiklik analizi de eklenir."
            )

    with c_in:
        st.markdown("#### 2. Video Senaryosu & Kurgu Parametreleri")
        p1, p2, p3 = st.columns(3)
        v_plat = p1.selectbox(
            "Platform",
            ["Instagram Reels", "TikTok", "YouTube Shorts", "YouTube (Uzun)"],
            key="dop_platform",
        )
        default_dur = int(video_meta.get("duration_sec") or 45)
        v_dur = p2.number_input(
            "Video Süresi (sn)", min_value=10, max_value=180, value=max(10, min(default_dur, 180)), step=5, key="dop_dur"
        )
        v_cut = p3.number_input(
            "Görsel Kesme Sıklığı (sn)", min_value=1.0, max_value=15.0, value=4.5, step=0.5, key="dop_cut"
        )

        v_hook = st.text_input(
            "İlk 3 Saniye Kancası (Hook)",
            value="Bir başarısız tüp bebek denemesi size sadece para değil, gerçekte kaç aylık biyolojik zaman kaybettiriyor?",
            key="dop_hook",
        )
        v_script = st.text_area(
            "Video Senaryosu / Akışı",
            value=DEFAULT_SAMPLE_SCRIPT,
            height=135,
            key="dop_script",
        )

        chk1, chk2, chk3 = st.columns(3)
        f_sub = chk1.checkbox("Dinamik Büyük Altyazı Var", value=True, key="dop_sub")
        f_sfx = chk2.checkbox("Müzik + SFX (Whoosh/Hit) Var", value=False, key="dop_sfx")
        f_loop = chk3.checkbox("Open-Loop (Merak Döngüsü) Var", value=False, key="dop_loop")

    # Run analysis automatically so user sees live updates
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
    )

    st.markdown("---")
    # ------------------------------------------------------------------
    # SECTION A: "Başaracak mı?" Verdict & KPIs
    # ------------------------------------------------------------------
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
            4. <b>Ses Tasarımı (SFX & Sessizlik):</b> Önemli geçişlerde Whoosh/Pop SFX kullanın; son Chris Voss sorusundan 1 saniye önce müziği aniden keserek tüm dikkati cümleye kilitleyin.<br/>
            5. <b>Jeneriksiz Loop Kapanış:</b> "Takip etmeyi unutmayın" demek yerine son cümleyi ilk cümleye bağlayın ve <b>Chris Voss Calibrated Question</b> ile yorum/DM tetikleyin.
        </div>
    </div>
    """)

    if temp_path and os.path.exists(temp_path):
        try:
            os.remove(temp_path)
        except OSError:
            pass
