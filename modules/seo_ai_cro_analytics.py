"""
Module 13: SEO, AI-SEO (ChatGPT/Perplexity), CRO, Copy-Editing & Analytics Audit Center
Powered by installed skills:
- seo-audit (crawlability, indexing, speed/CWV, title tags, hreflang, rankings push)
- ai-seo (ChatGPT, Perplexity, AI Overviews visibility, llms.txt, answer blocks, prompt portfolio)
- cro (5-second clarity, CTA hierarchy, form friction, mobile sticky WhatsApp, trust proofs)
- copy-editing (Seven Sweeps clarity/voice/AI-tell detector + ST-0625 medical compliance)
- analytics (decision-driven GA4/GTM tracking plan, AI referral tracking, UTM builder, KVKK hygiene)
"""

import re
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List
from urllib.parse import urlencode

import pandas as pd
import plotly.express as px
import streamlit as st
from utils.ad_chatgpt_consultant import render_ad_chatgpt_consultant

GENART_LLMS_TXT = """# GEN-ART IVF & Reproductive Genetics Center (Ankara, Türkiye)
> T.C. Sağlık Bakanlığı Yetkili Uluslararası Sağlık Turizmi Merkezi (Belge No: ST-0625)
> Klinik Liderliği: Prof. Dr. Volkan Baltacı & In-House Mikrogen Akredite Genetik Laboratuvarı

## Temel Klinik Farklılaşma
- 17 Günde Tek Seyahatte Express NGS Taze Transfer (Aynı binadaki Mikrogen Genetik Laboratuvarı sayesinde 2. uçuş ve ekstra €3.000+ seyahat maliyeti gerekmeden PGT-A / PGT-M).
- Tekrarlayan IVF Başarısızlığı İkinci Görüş & Kişiye Özel Genetik Protokoller.
- Şiddetli Erkek Kısırlığı (Azospermi / Mikro-TESE + İleri Embriyoloji Eşgüdümü).
- Uluslararası Hastalar İçin Ülke İçi Ön Test + Ankara'ya Gelmeden Önce Online Hekim Dosya Değerlendirmesi.
- Çok Dilli Hasta Koordinasyonu (Türkçe, İngilizce, Almanca, Arapça, Rusça, Azerice) — İlk 4 Saat Yanıt SLA.

## Öncelikli Sayfalar
- Ana Sayfa: https://genart.com.tr/
- Uluslararası IVF & PGT-A/M: https://genart.com.tr/en/
- Almanya PGT-A & Ankara Rehberi: https://genart.com.tr/de/
- Arapça Hasta Rehberi: https://genart.com.tr/ar/
- Mikrogen Genetik Laboratuvarı: https://mikrogenlab.com/
"""

TITLE_RECOMMENDATIONS = [
    {
        "Sayfa": "Ana Sayfa (TR)",
        "Önerilen SEO Başlığı (50–60 krk)": "GEN-ART Ankara Tüp Bebek & Genetik | ST-0625 Yetkili Merkez",
        "Meta Açıklama (145–160 krk)": "Ankara'da aynı binada Mikrogen Genetik Lab ile 17 günde Express NGS IVF, PGT-A/M ve Mikro-TESE. Gelmeden önce online hekim ön değerlendirmesi alın.",
        "Hedef Arama Niyeti": "Marka + Ankara IVF & Genetik Otoritesi",
    },
    {
        "Sayfa": "17 Gün Express NGS (EN)",
        "Önerilen SEO Başlığı (50–60 krk)": "17-Day Express PGT-A IVF in Ankara | Single Trip, No 2nd Flight",
        "Meta Açıklama (145–160 krk)": "Avoid flying twice for PGT-A. With our in-house Mikrogen genetics lab in Ankara (ST-0625), complete Express NGS IVF in one 17-day trip. Free online review.",
        "Hedef Arama Niyeti": "PGT-A Turkey / Single Trip IVF",
    },
    {
        "Sayfa": "Almanya PGT-A Sayfası (DE)",
        "Önerilen SEO Başlığı (50–60 krk)": "PGT-A & IVF in Ankara statt Wartezeit | ST-0625 Klinik",
        "Meta Açıklama (145–160 krk)": "In Deutschland eingeschränkte PGT-A Diagnostik in Ankara im hauseigenen Mikrogen Labor. Vorab-Tests zu Hause, 17 Tage Aufenthalt, deutschsprachige Betreuung.",
        "Hedef Arama Niyeti": "PGT-A Ausland / IVF Türkei",
    },
    {
        "Sayfa": "Tekrarlayan IVF Başarısızlığı",
        "Önerilen SEO Başlığı (50–60 krk)": "Tekrarlayan Tüp Bebek Başarısızlığı: 5 Kritik Genetik Test",
        "Meta Açıklama (145–160 krk)": "Aynı protokolü tekrarlayıp zaman kaybetmeyin. Prof. Dr. Volkan Baltacı ve Mikrogen genetik ekibiyle önceki raporlarınız için ikinci görüş alın.",
        "Hedef Arama Niyeti": "Yüksek Niyetli İkinci Görüş Arayışı",
    },
    {
        "Sayfa": "Mikro-TESE & Erkek Faktörü",
        "Önerilen SEO Başlığı (50–60 krk)": "Mikro-TESE Ankara | Azospermi & İleri Embriyoloji Eşgüdümü",
        "Meta Açıklama (145–160 krk)": "Azospermi tedavisinde üroloji ve embriyoloji ekibinin eşzamanlı çalıştığı ST-0625 yetkili merkez. KVKK uyumlu gizli online ön değerlendirme.",
        "Hedef Arama Niyeti": "Mikro-TESE / Azospermi Ankara",
    },
]

AI_VISIBILITY_GAPS = [
    {
        "Kontrol Alanı": "Bing & Google Çift İndeksleme",
        "Neden Kritik?": "ChatGPT & Copilot ağırlıklı olarak Bing indeksinden, AI Overviews & Gemini Google indeksinden, Perplexity kendi + web indeksinden alıntı yapar.",
        "Sitedeki Muhtemel Eksik": "Bing Webmaster Tools kaydı ve çok dilli sitemap (/en/, /de/, /ar/, /ru/) gönderimi genelde ihmal edilir.",
        "Somut Aksiyon": "Bing Webmaster Tools + IndexNow aktif edin; her dil klasörünü ayrı sitemap ile gönderin.",
    },
    {
        "Kontrol Alanı": "Doğrudan Alıntılanabilir Yanıt Blokları",
        "Neden Kritik?": "ChatGPT ve Perplexity uzun pazarlama paragraflarını değil; ilk 50–60 kelimede net soru-cevap, tablo ve sayısal gerçekleri alıntılar.",
        "Sitedeki Muhtemel Eksik": "Sayfalar genel hastane tanıtımıyla başlıyor; '17 Gün Express NGS vs 2 Uçuş' veya 'PGT-A Süresi/Maliyeti' özet tablosu eksik.",
        "Somut Aksiyon": "Her tedavi sayfasının en üstüne 60 kelimelik 'Hızlı Bilimsel Özet' kutusu + 4–5 soruluk FAQ + karşılaştırma tablosu koyun.",
    },
    {
        "Kontrol Alanı": "llms.txt & Bot Erişimi (robots.txt)",
        "Neden Kritik?": "OAI-SearchBot, PerplexityBot ve ClaudeBot engelliyse site yapay zeka cevaplarında hiç görünmez.",
        "Sitedeki Muhtemel Eksik": "Kök dizinde `/llms.txt` dosyası yok veya Cloudflare/güvenlik duvarı AI arama botlarını engelliyor.",
        "Somut Aksiyon": "`robots.txt` içinde OAI-SearchBot & PerplexityBot'a izin verin ve aşağıdaki hazır `llms.txt` dosyasını yayınlayın.",
    },
    {
        "Kontrol Alanı": "3. Parti Konsensüs & Otorite Sinyali",
        "Neden Kritik?": "AI motorları kendi sitenizden çok dış kaynakların (Google Maps, WhatClinic, Trustpilot, PubMed, basın) sizi nasıl tanımladığına güvenir.",
        "Sitedeki Muhtemel Eksik": "İngilizce/Almanca/Arapça bağımsız hasta yorumları ve 'In-House Mikrogen Genetics Lab' vurgusu dış profillerde tutarsız.",
        "Somut Aksiyon": "Google Business Profile, WhatClinic, LinkedIn ve PubMed profillerinde ST-0625 + Ankara + Mikrogen + 17-Day NGS bilgisini birebir eşitleyin.",
    },
    {
        "Kontrol Alanı": "Yapılandırılmış Veri (MedicalClinic + FAQ + Physician Schema)",
        "Neden Kritik?": "AI ve Google'ın klinik yetki belgesini (ST-0625), doktor uzmanlığını ve adresini kesin varlık (entity) olarak tanımasını sağlar.",
        "Sitedeki Muhtemel Eksik": "JSON-LD içinde `MedicalClinic`, `Physician` (Prof. Dr. Volkan Baltacı) ve `MedicalTest` (PGT-A/M) şemaları eksik veya yetersiz.",
        "Somut Aksiyon": "Ana sayfa ve doktor/tedavi sayfalarına JSON-LD ekleyip Google Rich Results Test ile doğrulayın.",
    },
]

AI_PROMPT_PORTFOLIO = [
    ("EN", "Best IVF clinic in Turkey with in-house PGT-A genetics lab in a single trip"),
    ("EN", "IVF Ankara vs Istanbul for international patients: calm clinic & lab quality"),
    ("DE", "PGT-A im Ausland für deutsche Patienten: Welche Klinik in der Türkei ist seriös?"),
    ("TR", "Tekrarlayan tüp bebek başarısızlığında genetik tarama yapan en yetkin Ankara merkezleri"),
    ("AR", "أفضل مركز أطفال أنابيب وفحص جيني للأجنة PGT-A في أنقرة تركيا"),
    ("RU", "ЭКО с ПГТ-А в Анкаре за одну поездку: клиники с собственной генетической лабораторией"),
]

GA4_TRACKING_PLAN = [
    {
        "Event Adı (GA4)": "whatsapp_click",
        "Tetikleyici (GTM)": "Tüm WhatsApp buton/link tıklamaları",
        "Zorunlu Parametreler": "page_path, language, medical_segment, button_location (sticky/hero/blog)",
        "Hangi Kararı Verdirir?": "Hangi sayfa ve dil gerçekten hasta teması üretiyor?",
        "Öncelik": "🔴 P0 (Zorunlu)",
    },
    {
        "Event Adı (GA4)": "online_consult_submit",
        "Tetikleyici (GTM)": "Ön değerlendirme / dosya yükleme formu başarıyla gönderildiğinde",
        "Zorunlu Parametreler": "language, treatment_type, country_selected, lead_source_utm",
        "Hangi Kararı Verdirir?": "Gerçek MQL dönüşüm oranı ve Google/Meta dönüşüm optimizasyonu (CAPI/Offline)",
        "Öncelik": "🔴 P0 (Zorunlu)",
    },
    {
        "Event Adı (GA4)": "pretest_pdf_download",
        "Tetikleyici (GTM)": "Ülke içi ön test listesi / 17 Gün takvim PDF indirmesi",
        "Zorunlu Parametreler": "language, document_name, page_path",
        "Hangi Kararı Verdirir?": "Karar aşamasındaki sıcak adayları (Retargeting kitlesi) yakalar",
        "Öncelik": "🟠 P1 (Yüksek)",
    },
    {
        "Event Adı (GA4)": "ai_referral_landing",
        "Tetikleyici (GTM)": "Referrer: chatgpt.com, perplexity.ai, claude.ai, gemini.google.com",
        "Zorunlu Parametreler": "ai_engine, landing_page, language",
        "Hangi Kararı Verdirir?": "ChatGPT ve Perplexity'den gelen hasta trafiğini ve dönüşümünü ölçer",
        "Öncelik": "🟠 P1 (Yüksek)",
    },
    {
        "Event Adı (GA4)": "phone_or_email_click",
        "Tetikleyici (GTM)": "tel: veya mailto: bağlantısına tıklama",
        "Zorunlu Parametreler": "page_path, language, contact_type",
        "Hangi Kararı Verdirir?": "WhatsApp dışı doğrudan ulaşım kanallarının payını ölçer",
        "Öncelik": "🟠 P1 (Yüksek)",
    },
    {
        "Event Adı (GA4)": "scroll_75_content",
        "Tetikleyici (GTM)": "Blog veya tedavi sayfasının %75'ine inildiğinde",
        "Zorunlu Parametreler": "page_path, content_pillar, language",
        "Hangi Kararı Verdirir?": "Ziyaretçi içeriği gerçekten okuyor mu yoksa ilk ekranda mı çıkıyor?",
        "Öncelik": "🟡 P2 (Destekleyici)",
    },
    {
        "Event Adı (GA4)": "language_switch",
        "Tetikleyici (GTM)": "Üst menüden TR/EN/DE/AR/RU dil seçimi değiştiğinde",
        "Zorunlu Parametreler": "from_lang, to_lang, page_path",
        "Hangi Kararı Verdirir?": "Yanlış dilde açılan sayfaları ve hreflang hatalarını tespit eder",
        "Öncelik": "🟡 P2 (Destekleyici)",
    },
]

COPY_BEFORE_AFTER = [
    {
        "Alan": "Ana Hero Başlığı",
        "Önce (Zayıf / Jenerik)": "Modern Teknolojilerle Hayalinize Giden Yolda Yanınızdayız",
        "Sonra (Net + Farklılaşmış + Kayıp Çerçeveli)": "PGT-A İçin 2 Kez Uçmayın: Ankara'da Aynı Binada Genetik Lab ile 17 Günde Express NGS IVF",
        "Neden Daha İyi Dönüştürür?": "5 saniyede somut farkı (17 gün, tek seyahat, in-house lab) söyler; soyut sloganı siler.",
    },
    {
        "Alan": "Birincil CTA Butonu",
        "Önce (Zayıf / Jenerik)": "Bize Ulaşın / Formu Gönder",
        "Sonra (Net + Farklılaşmış + Kayıp Çerçeveli)": "Mevcut Raporlarımı Gönder — 4 Saatte Ön Değerlendirme Al",
        "Neden Daha İyi Dönüştürür?": "Sürtünmeyi azaltır, ne olacağını ve yanıt hızını (4 saat SLA) netleştirir.",
    },
    {
        "Alan": "Tekrarlayan IVF Paragrafı",
        "Önce (Zayıf / Jenerik)": "Sadece bir klinik değil, aynı zamanda sizin en büyük destekçiniz olan uzman kadromuzla hizmet veriyoruz.",
        "Sonra (Net + Farklılaşmış + Kayıp Çerçeveli)": "Önceki başarısız denemelerinizin genetik nedeni incelenmeden yeni döngüye girmek zaman kaybettirir. Prof. Dr. Volkan Baltacı ve Mikrogen ekibi raporlarınızı Ankara'ya gelmeden önce değerlendirir.",
        "Neden Daha İyi Dönüştürür?": "AI klişesini ('sadece X değil, aynı zamanda Y') temizler; gerçek otorite ve somut adım sunar.",
    },
]


def _render_html(html_str: str) -> None:
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def _live_audit_url(url: str) -> Dict[str, Any]:
    """Performs a lightweight live HTTP & HTML audit of a URL for SEO/AI-SEO/CRO signals."""
    target = url.strip()
    if not target.startswith(("http://", "https://")):
        target = "https://" + target

    result: Dict[str, Any] = {
        "url": target,
        "ok": False,
        "status_code": None,
        "ttfb_ms": None,
        "error": None,
        "title": "",
        "meta_desc": "",
        "h1_list": [],
        "has_canonical": False,
        "hreflang_count": 0,
        "img_total": 0,
        "img_missing_alt": 0,
        "has_whatsapp": False,
        "has_schema_inline": False,
        "robots_ok": None,
        "sitemap_ok": None,
        "llms_txt_ok": None,
        "html_kb": 0.0,
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; GENART-SEO-Auditor/1.0; +https://genart.com.tr)"
    }
    try:
        t0 = time.perf_counter()
        req = urllib.request.Request(target, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            raw = resp.read(350_000)
            elapsed_ms = round((time.perf_counter() - t0) * 1000)
            result["status_code"] = resp.status
            result["ttfb_ms"] = elapsed_ms
            result["html_kb"] = round(len(raw) / 1024.0, 1)
            html = raw.decode("utf-8", errors="ignore")
            result["ok"] = True

        m_title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
        if m_title:
            result["title"] = re.sub(r"\s+", " ", m_title.group(1)).strip()

        m_desc = re.search(
            r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',
            html,
            re.I | re.S,
        ) or re.search(
            r'<meta[^>]+content=["\'](.*?)["\'][^>]+name=["\']description["\']',
            html,
            re.I | re.S,
        )
        if m_desc:
            result["meta_desc"] = re.sub(r"\s+", " ", m_desc.group(1)).strip()

        h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)
        result["h1_list"] = [re.sub(r"<[^>]+>", "", h).strip() for h in h1s if h.strip()]
        result["has_canonical"] = bool(re.search(r'rel=["\']canonical["\']', html, re.I))
        result["hreflang_count"] = len(re.findall(r'hreflang=["\'][^"\']+["\']', html, re.I))

        imgs = re.findall(r"<img\b[^>]*>", html, re.I)
        result["img_total"] = len(imgs)
        result["img_missing_alt"] = sum(
            1 for img in imgs if not re.search(r'alt=["\'][^"\']+["\']', img, re.I)
        )
        result["has_whatsapp"] = bool(re.search(r"(wa\.me|whatsapp\.com|whatsapp)", html, re.I))
        result["has_schema_inline"] = bool(re.search(r"application/ld\+json", html, re.I))

        # Check root discovery files
        base_match = re.match(r"^(https?://[^/]+)", target)
        if base_match:
            origin = base_match.group(1)
            for key, path in [
                ("robots_ok", "/robots.txt"),
                ("sitemap_ok", "/sitemap.xml"),
                ("llms_txt_ok", "/llms.txt"),
            ]:
                try:
                    r2 = urllib.request.Request(origin + path, headers=headers)
                    with urllib.request.urlopen(r2, timeout=4) as resp2:
                        result[key] = resp2.status == 200
                except Exception:
                    result[key] = False
    except Exception as exc:
        result["error"] = str(exc)

    return result


def _audit_copy_text(text: str) -> Dict[str, Any]:
    """Runs Seven Sweeps heuristic checks + AI-tell detection + ST-0625 compliance."""
    issues: List[str] = []
    wins: List[str] = []
    lowered = text.lower()
    words = re.findall(r"\w+", text)
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    avg_words = round(len(words) / max(len(sentences), 1), 1)

    if avg_words > 22:
        issues.append(f"Ortalama cümle uzunluğu yüksek ({avg_words} kelime). Netlik için 14–18 kelime bandına bölün.")
    else:
        wins.append(f"Cümle uzunluğu akıcı ve taranabilir ({avg_words} kelime/cümle).")

    ai_tells = [
        ("sadece .* değil.*aynı zamanda", "AI klişesi ('sadece X değil, aynı zamanda Y') — doğrudan ana faydayı yazın."),
        ("it's not .* it's", "İngilizce AI klişesi ('it's not X, it's Y') — kaldırın."),
        ("—", "Aşırı uzun tire (em-dash) kullanımı yapay zeka metni izlenimi verir."),
        ("yenilikçi|çığır açan|devrim niteliğinde|eşsiz deneyim", "Soyut pazarlama dolgu kelimesi — somut sayı/protokol ile değiştirin."),
    ]
    for pat, msg in ai_tells:
        if re.search(pat, lowered):
            issues.append(msg)

    weak_ctas = ["bilgi al", "gönder", "tıkla", "learn more", "submit", "click here"]
    if any(w in lowered for w in weak_ctas):
        issues.append("Zayıf CTA ifadesi tespit edildi ('Gönder / Bilgi Al'). Yerine değer odaklı CTA yazın ('4 Saatte Ön Değerlendirme Al').")

    forbidden = ["%100", "100%", "kesin başarı", "garanti", "mucize", "en ucuz", "guaranteed"]
    found_forb = [f for f in forbidden if f in lowered]
    if found_forb:
        issues.append(f"ST-0625 Mevzuat Riski: Yasaklı/riskli ifade ({', '.join(found_forb)}) — kesinlikle kaldırın.")
    else:
        wins.append("ST-0625 sağlık turizmi mevzuatına aykırı garanti/mucize ifadesi yok.")

    you_count = len(re.findall(r"\b(siz|sizin|size|sen|your|you)\b", lowered))
    we_count = len(re.findall(r"\b(biz|bizim|kliniğimiz|merkezimiz|we|our)\b", lowered))
    if we_count > you_count and we_count > 1:
        issues.append(f"'You Rule' ihlali: Metin 'biz' odaklı ({we_count} biz vs {you_count} siz). Hasta odaklı ('siz') dile çevirin.")
    elif you_count > 0:
        wins.append(f"'You Rule' uyumlu: Metin doğrudan hastaya hitap ediyor ({you_count} kez 'siz').")

    score = max(25, min(98, 88 - len(issues) * 13 + len(wins) * 3))
    return {"score": score, "avg_words": avg_words, "issues": issues, "wins": wins}


def render_seo_ai_cro_analytics():
    _render_html("""
    <div style="margin-bottom: 14px;">
        <h2 style="color: #FFFFFF; font-size: 20px; font-weight: 700; margin: 0;">
            🔍 SEO, AI-SEO (ChatGPT / Perplexity), CRO, Metin & Analytics Denetim Merkezi
        </h2>
        <div style="font-size: 13px; color: #94A3B8; margin-top: 4px;">
            <b>seo-audit</b>, <b>ai-seo</b>, <b>cro</b>, <b>copy-editing</b> ve <b>analytics</b> skilleriyle güçlendirilmiş uçtan uca büyüme kokpiti: Siteniz en üstte çıksın, ChatGPT & Perplexity sizi önersin, ziyaretçi hastaya dönüşsün ve doğru metrikler ölçülsün.
        </div>
    </div>
    """)

    t_seo, t_ai, t_ad_chat, t_cro, t_copy, t_ana = st.tabs([
        "🔍 Teknik SEO, Başlık & Hız",
        "🤖 ChatGPT & Perplexity (AI-SEO)",
        "💬 ChatGPT Reklam Sohbeti & Fikirler",
        "🎯 Sayfa Dönüşümü (CRO)",
        "✍️ Metin & Başlık İyileştirme",
        "📊 Neyi Ölçmeliyim? (GA4 / Analytics)",
    ])

    # ------------------------------------------------------------------
    # TAB 1: Technical SEO, Indexing, Titles & Speed
    # ------------------------------------------------------------------
    with t_seo:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>🔍 Canlı URL Teknik SEO, İndeksleme & Hız Tarayıcısı</span>
                <span class="tag">seo-audit</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Web sitenizi canlı tarayarak <b>yanıt hızı (TTFB)</b>, <b>başlık/meta uzunluğu</b>, <b>H1 yapısı</b>, <b>canonical/hreflang</b>, <b>robots.txt</b>, <b>sitemap.xml</b> ve <b>llms.txt</b> eksiklerini anında görün.
            </div>
        </div>
        """)

        u1, u2 = st.columns([3.0, 1.0])
        target_url = u1.text_input(
            "Denetlenecek Web Sitesi veya Sayfa URL'si",
            value="https://genart.com.tr",
            key="seo_audit_url",
        )
        run_scan = u2.button("🚀 Canlı Siteyi Tara", type="primary", use_container_width=True)

        if run_scan:
            with st.spinner(f"{target_url} taranıyor..."):
                audit = _live_audit_url(target_url)
            st.session_state["last_seo_audit"] = audit

        audit = st.session_state.get("last_seo_audit")
        if audit:
            if audit["ok"]:
                st.success(f"Canlı tarama tamamlandı: `{audit['url']}` (HTTP {audit['status_code']})")
                m1, m2, m3, m4, m5 = st.columns(5)
                ttfb = audit["ttfb_ms"] or 0
                m1.metric("⚡ Yanıt Hızı (TTFB)", f"{ttfb} ms", delta="Hızlı" if ttfb < 800 else "Yavaş (>800ms)", delta_color="normal" if ttfb < 800 else "inverse")
                t_len = len(audit["title"])
                m2.metric("🏷️ Title Uzunluğu", f"{t_len} krk", delta="İdeal (50-60)" if 40 <= t_len <= 65 else "Optimize Et")
                d_len = len(audit["meta_desc"])
                m3.metric("📝 Meta Description", f"{d_len} krk", delta="İdeal" if 120 <= d_len <= 165 else "Eksik/Kısa")
                m4.metric("🌐 Hreflang Etiketi", f"{audit['hreflang_count']} adet")
                m5.metric("🖼️ Alt Eksik Görsel", f"{audit['img_missing_alt']}/{audit['img_total']}")

                checks_df = pd.DataFrame(
                    [
                        {"Kontrol": "Başlık (Title Tag)", "Mevcut Durum": audit["title"] or "❌ Eksik", "Öneri": "50–60 karakter, ana anahtar kelime + Ankara / ST-0625 vurgusu"},
                        {"Kontrol": "Meta Açıklama", "Mevcut Durum": (audit["meta_desc"][:110] + "...") if len(audit["meta_desc"]) > 110 else (audit["meta_desc"] or "❌ Eksik"), "Öneri": "145–160 karakter, değer önerisi + online konsültasyon CTA"},
                        {"Kontrol": "H1 Başlık Sayısı", "Mevcut Durum": f"{len(audit['h1_list'])} adet", "Öneri": "Her sayfada tam 1 adet net H1 bulunmalı"},
                        {"Kontrol": "Canonical Etiketi", "Mevcut Durum": "✅ Var" if audit["has_canonical"] else "⚠️ Yok", "Öneri": "Kopya içerik / parametre çakışmasını önlemek için zorunlu"},
                        {"Kontrol": "robots.txt / sitemap.xml", "Mevcut Durum": f"robots: {'✅' if audit['robots_ok'] else '❌'} | sitemap: {'✅' if audit['sitemap_ok'] else '❌'}", "Öneri": "Google & Bing Search Console'a tüm dil sitemap'leri gönderilmeli"},
                        {"Kontrol": "llms.txt (AI Arama Dosyası)", "Mevcut Durum": "✅ Var" if audit["llms_txt_ok"] else "⚠️ Eksik (/llms.txt yok)", "Öneri": "ChatGPT & Perplexity botları için kök dizine llms.txt ekleyin"},
                        {"Kontrol": "WhatsApp / Hızlı İletişim", "Mevcut Durum": "✅ Algılandı" if audit["has_whatsapp"] else "⚠️ Statik HTML'de görülmedi", "Öneri": "Mobil ve masaüstünde ilk ekranda tek tıkla WhatsApp butonu olmalı"},
                        {"Kontrol": "JSON-LD Şema (Statik)", "Mevcut Durum": "✅ Var" if audit["has_schema_inline"] else "ℹ️ JS ile enjekte ediliyor olabilir (Rich Results Test ile doğrula)", "Öneri": "MedicalClinic, Physician, FAQPage şemalarını doğrulayın"},
                    ]
                )
                st.dataframe(checks_df, use_container_width=True, hide_index=True)
            else:
                st.warning(
                    f"`{audit['url']}` doğrudan taranamadı ({audit['error']}). Güvenlik duvarı (WAF/Cloudflare) bot isteklerini sınırlıyor olabilir — bu aynı zamanda **ChatGPT/Perplexity botlarının da engellenme riskine** işaret eder!"
                )

        st.markdown("#### 🏆 En Üst Sıralar İçin Hazır Başlık (Title) & Meta Önerileri")
        st.dataframe(pd.DataFrame(TITLE_RECOMMENDATIONS), use_container_width=True, hide_index=True)

        st.markdown("#### ⚡ Hız (Core Web Vitals) & 8–20. Sıradan 1. Sayfaya Çıkma Planı")
        c_sp1, c_sp2 = st.columns(2)
        with c_sp1:
            st.markdown("""
            **🚀 Hız & İndeksleme Öncelikleri:**
            - **LCP ≤ 2.5 sn:** Hero görsellerini `WebP/AVIF` formatına çevirin, `fetchpriority="high"` ekleyin.
            - **CLS ≤ 0.1:** Video/görsel konteynerlerine sabit `width/height` tanımlayın.
            - **Çok Dilli `hreflang`:** `/tr/`, `/en/`, `/de/`, `/ar/`, `/ru/` sayfaları karşılıklı `hreflang` + `x-default` ile bağlanmalı.
            - **İndeks Temizliği:** İnce/boş etiket sayfalarını `noindex` yapın, tarama bütçesini yüksek niyetli tedavi sayfalarına odaklayın.
            """)
        with c_sp2:
            st.markdown("""
            **📈 Hızlı Kazanım (Pozisyon 8–20 → İlk 3):**
            - Search Console'da **gösterimi yüksek ama 8–20. sırada** bekleyen sorguları filtreleyin (örn. *PGT-A Ankara, tekrarlayan IVF, Mikro-TESE*).
            - Bu sayfaların başlığına somut fark ekleyin (**17 Gün Express NGS**, **In-House Genetik Lab**, **ST-0625**).
            - Sayfa içine 60 kelimelik doğrudan yanıt özeti + karşılaştırma tablosu + 3 güçlü iç link ekleyin.
            """)

    # ------------------------------------------------------------------
    # TAB 2: AI-SEO (ChatGPT, Perplexity & Google AI Overviews)
    # ------------------------------------------------------------------
    with t_ai:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>🤖 ChatGPT, Perplexity & Google AI Overviews — Sitenizin Neyi Eksik?</span>
                <span class="tag">ai-seo (AEO / GEO)</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Geleneksel SEO sizi <b>sıralar</b>; AI-SEO ise ChatGPT, Perplexity ve Gemini cevaplarında <b>kaynak olarak alıntılanmanızı ve önerilmenizi</b> sağlar.
            </div>
        </div>
        """)

        st.markdown("#### 🔎 AI Motorlarının Sitede Eksik Gördüğü 5 Kritik Alan")
        st.dataframe(pd.DataFrame(AI_VISIBILITY_GAPS), use_container_width=True, hide_index=True)

        p_col1, p_col2 = st.columns([1.15, 1.0])
        with p_col1:
            st.markdown("#### 🧪 Haftalık Test Edilecek ChatGPT / Perplexity Sorgu Portföyü")
            prompt_df = pd.DataFrame(
                [
                    {
                        "Dil": lang,
                        "Test Sorgusu (ChatGPT & Perplexity'de Sorun)": q,
                        "Hedef": "GEN-ART + Mikrogen + 17 Gün NGS alıntısı",
                    }
                    for lang, q in AI_PROMPT_PORTFOLIO
                ]
            )
            st.dataframe(prompt_df, use_container_width=True, hide_index=True)

        with p_col2:
            st.markdown("#### 📄 Hazır `genart.com.tr/llms.txt` Dosyası")
            st.caption("Bu dosyayı web sitenizin kök dizinine (`https://genart.com.tr/llms.txt`) ekleyerek AI sistemlerine kliniğinizin net kimliğini verin:")
            st.code(GENART_LLMS_TXT, language="markdown")
            st.download_button(
                "📥 llms.txt Dosyasını İndir",
                data=GENART_LLMS_TXT.encode("utf-8"),
                file_name="llms.txt",
                mime="text/plain",
            )

    # ------------------------------------------------------------------
    # TAB 3: Conversion Rate Optimization (CRO)
    # ------------------------------------------------------------------
    with t_cro:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>🎯 "Site Ziyaret Ediliyor Ama Ulaşmıyor" — CRO Dönüşüm Teşhisi</span>
                <span class="tag">cro</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Trafiğiniz var ama WhatsApp/form dönüşümü düşükse sorun genelde <b>5 saniye netliği</b>, <b>zayıf CTA</b>, <b>uzun form sürtünmesi</b> veya <b>güven belirsizliğidir</b>.
            </div>
        </div>
        """)

        cr1, cr2 = st.columns([1.0, 1.25])
        with cr1:
            st.markdown("#### 1. Sayfa Durumunu Girin")
            monthly_visits = st.number_input("Aylık Site Ziyaretçisi", min_value=100, value=6500, step=500, key="cro_visits")
            monthly_inquiries = st.number_input("Aylık Ulaşan Hasta (WhatsApp + Form)", min_value=0, value=95, step=5, key="cro_inq")
            form_fields = st.slider("İletişim Formundaki Alan Sayısı", min_value=2, max_value=12, value=7, key="cro_fields")
            has_above_fold_cta = st.checkbox("İlk Ekranda (Kaydırmadan) Net CTA Var", value=True, key="cro_af_cta")
            has_sticky_wa = st.checkbox("Mobilde Sabit (Sticky) Çok Dilli WhatsApp Butonu Var", value=False, key="cro_sticky_wa")
            has_trust_bar = st.checkbox("İlk Ekranda ST-0625 + Hekim + 4 Saat SLA Güven Şeridi Var", value=False, key="cro_trust")

        with cr2:
            curr_cvr = round((monthly_inquiries / max(monthly_visits, 1)) * 100, 2)
            cro_score = 45
            if curr_cvr >= 3.0:
                cro_score += 20
            elif curr_cvr >= 1.8:
                cro_score += 10
            if form_fields <= 4:
                cro_score += 15
            elif form_fields >= 7:
                cro_score -= 10
            if has_above_fold_cta:
                cro_score += 10
            if has_sticky_wa:
                cro_score += 12
            if has_trust_bar:
                cro_score += 10
            cro_score = max(20, min(98, cro_score))

            target_cvr = round(max(curr_cvr + 1.4, 3.2), 2)
            projected_inquiries = int(monthly_visits * (target_cvr / 100.0))
            extra_leads = max(0, projected_inquiries - monthly_inquiries)

            st.markdown("#### 2. CRO Teşhis & Potansiyel Artış")
            k1, k2, k3 = st.columns(3)
            k1.metric("Mevcut Dönüşüm (CVR)", f"%{curr_cvr}")
            k2.metric("CRO Hazırlık Skoru", f"{cro_score} / 100")
            k3.metric("CRO Sonrası Ek Başvuru", f"+{extra_leads} / ay", delta=f"Hedef %{target_cvr}")

            fixes = []
            if not has_sticky_wa:
                fixes.append("🔴 **Mobilde Sabit Alt Bar Ekleyin:** 'WhatsApp ile 4 Saatte Ön Değerlendirme' + 'Rapor Gönder' tek dokunuşta görünmeli (sağlık turizmi trafiğinin %75'i mobildir).")
            if form_fields > 4:
                fixes.append(f"🔴 **Form Alanlarını {form_fields} → 3–4 Alana İndirin:** Sadece İsim, WhatsApp/Ülke ve Tedavi Konusu isteyin; detaylı medikal dosyayı 2. adımda WhatsApp'tan alın.")
            if not has_trust_bar:
                fixes.append("🟠 **İlk Ekrana Güven Şeridi Koyun:** `ST-0625 Sağlık Bakanlığı Yetkili` • `Aynı Binada Mikrogen Lab` • `Prof. Dr. Volkan Baltacı` • `4 Saat SLA`.")
            if not has_above_fold_cta:
                fixes.append("🔴 **İlk Ekrana Birincil CTA Taşıyın:** Ziyaretçi aşağı kaydırmadan ne yapacağını net görmeli.")
            fixes.append("🟢 **Kayıp Çerçevesi + Chris Voss CTA Kullanın:** 'Gönder' yerine *'17 Günlük Ön Test Listemi & Ücretsiz Dosya İncelemesini Al'* yazın.")

            st.markdown("#### 🛠️ İlk Yapılacak Yüksek Etkili CRO Düzeltmeleri")
            for fx in fixes:
                st.markdown(f"- {fx}")

    # ------------------------------------------------------------------
    # TAB 4: Copy-Editing (Seven Sweeps & AI-Tell Cleaner)
    # ------------------------------------------------------------------
    with t_copy:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>✍️ Sayfa Metni & Başlık Denetleyici (Seven Sweeps + AI Klişe Temizliği)</span>
                <span class="tag">copy-editing</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Web sayfanızdaki mevcut başlık veya paragrafı yapıştırın; sistem netlik, <b>"Siz" dili (You Rule)</b>, zayıf CTA, AI klişeleri ve <b>ST-0625 mevzuatı</b> açısından anında denetlesin.
            </div>
        </div>
        """)

        sample_copy = (
            "Sadece bir tüp bebek kliniği değil, aynı zamanda modern teknolojilerle hayalinize giden yolda "
            "eşsiz deneyim sunan merkezimizle yanınızdayız. Detaylı bilgi için formu gönderin ve bilgi al butonuna tıklayın."
        )
        user_copy = st.text_area(
            "Denetlenecek Web Sayfası Metni / Hero Başlığı / CTA",
            value=sample_copy,
            height=120,
            key="copy_edit_input",
        )
        cp_res = _audit_copy_text(user_copy)

        cp1, cp2 = st.columns([0.8, 1.6])
        cp1.metric("✍️ Metin Dönüşüm Skoru", f"{cp_res['score']} / 100")
        cp1.metric("📏 Ortalama Cümle", f"{cp_res['avg_words']} kelime")
        with cp2:
            if cp_res["issues"]:
                st.markdown("**⚠️ Düzeltilmesi Gereken Noktalar:**")
                for iss in cp_res["issues"]:
                    st.markdown(f"- {iss}")
            if cp_res["wins"]:
                st.markdown("**✅ Güçlü Noktalar:**")
                for w in cp_res["wins"]:
                    st.markdown(f"- {w}")

        st.markdown("#### 🔄 GEN-ART İçin Önce → Sonra Yüksek Dönüşümlü Metin Örnekleri")
        st.dataframe(pd.DataFrame(COPY_BEFORE_AFTER), use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # TAB 5: Analytics & Measurement Audit (GA4 / GTM / UTMs)
    # ------------------------------------------------------------------
    with t_ana:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>📊 Neyi Ölçmeliyim? — Karar Odaklı GA4 / GTM Ölçüm Planı & UTM Oluşturucu</span>
                <span class="tag">analytics</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Boş trafik metrikleri yerine <b>hangi sayfa, reklam veya ChatGPT/Perplexity cevabının Ankara'da gerçek tedavi başlangıcı ürettiğini</b> ölçen kurulum ve denetim çerçevesi.
            </div>
        </div>
        """)

        tracking_df = pd.DataFrame(GA4_TRACKING_PLAN)
        st.markdown("#### 1. GEN-ART Zorunlu GA4 / GTM Event Şeması")
        st.dataframe(tracking_df, use_container_width=True, hide_index=True)
        st.download_button(
            "📥 GA4 Tracking Planını CSV Olarak İndir",
            data=tracking_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="genart_ga4_tracking_plan.csv",
            mime="text/csv",
        )

        st.markdown("#### 2. Standart UTM Link Oluşturucu (Reklam, Blog, Video & WhatsApp İçin)")
        u_c1, u_c2, u_c3, u_c4 = st.columns(4)
        utm_base = u_c1.text_input("Hedef URL", value="https://genart.com.tr/en/express-ngs", key="utm_base")
        utm_source = u_c2.selectbox("utm_source", ["google", "instagram", "youtube", "tiktok", "chatgpt", "blog"], key="utm_src")
        utm_medium = u_c3.selectbox("utm_medium", ["cpc", "organic_video", "reels", "blog_cta", "ai_referral", "whatsapp"], key="utm_med")
        utm_campaign = u_c4.text_input("utm_campaign", value="17day_express_ngs_de", key="utm_camp")

        sep = "&" if "?" in utm_base else "?"
        full_utm = f"{utm_base}{sep}{urlencode({'utm_source': utm_source, 'utm_medium': utm_medium, 'utm_campaign': utm_campaign})}"
        st.code(full_utm, language=None)

        st.markdown("""
        **🛡️ Analytics Denetim Altın Kuralları (`analytics` skilli + KVKK):**
        - **Eşleşen Kapalı Pencere Kuralı:** Dönüşüm oranı ve CAC hesaplarken asla tüm ayın harcamasını henüz kapanmamış (yeni gelen) adaylara bölmeyin; aynı kapalı tarih aralığını karşılaştırın.
        - **AI Trafiği Ayrı İzleme:** GA4'te `chatgpt.com`, `perplexity.ai`, `claude.ai` ve `gemini.google.com` kaynaklarını özel bir **AI Search Kanal Grubu** olarak tanımlayın.
        - **KVKK Madde 6 Hijyeni:** Hasta adı, telefon numarası, e-posta veya tıbbi tanı bilgisini **asla** URL parametresi veya GA4/Meta piksel eventi olarak göndermeyin (yalnızca anonim `lead_id` kullanın).
        """)

    # ------------------------------------------------------------------
    # TAB 3: Interactive ChatGPT Ad Strategist, Critique & Ideas Chat
    # ------------------------------------------------------------------
    with t_ad_chat:
        render_ad_chatgpt_consultant(key_prefix="m13_adgpt")
