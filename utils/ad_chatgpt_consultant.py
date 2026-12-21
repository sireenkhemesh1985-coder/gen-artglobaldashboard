"""
GEN-ART Global Patient Intelligence — Interactive ChatGPT Ad Strategist, Critique & Idea Studio
Supports:
1. Live OpenAI ChatGPT API (gpt-4o-mini / gpt-4o) with full multi-turn conversation history
2. Optional Gemini API fallback
3. Zero-key GEN-ART Built-in Ad Critique, Rewrite & Brainstorming Engine (ST-0625 + Loss Framing + 24h Express PGT-A + Persistent Memory)
4. 1-Click 'ChatGPT.com Super-Prompt' generator for users who also use ChatGPT Plus in the browser.
"""

import os
import re
import json
import urllib.request
import urllib.error
import streamlit as st
from utils.ai_memory_store import load_ai_memories, add_ai_memory, find_relevant_memories


FORBIDDEN_ST0625_TERMS = [
    "%100", "100%", "kesin başarı", "kesin gebelik", "garanti", "garantili",
    "mucize", "en ucuz", "şok fiyat", "kampanya indirimi", "guaranteed", "100% success", "miracle"
]

PLATFORM_LIMITS = {
    "📸 Instagram / Meta Reels & Feed": {"headline": 40, "body": 125, "best_format": "30–45 sn dikey Reels + büyük gömülü altyazı + WhatsApp Click-to-Chat"},
    "🔍 Google Search Ads (Arama Ağı)": {"headline": 30, "body": 90, "best_format": "Yüksek niyetli arama kelimeleri + 30 krk başlık / 90 krk açıklama (RSA)"},
    "🎵 TikTok (Keşif & Spark Ads)": {"headline": 60, "body": 150, "best_format": "İlk 3 sn kayıp kancası + samimi hekim/koordinatör anlatımı (Irak/Körfez/AB)"},
    "▶️ YouTube Ads & Shorts": {"headline": 45, "body": 120, "best_format": "İlk 5 sn atlanmayan (Non-Skippable) kanca + 24 saat Express PGT-A kanıtı"},
    "💼 LinkedIn (B2B Hekim & Klinik)": {"headline": 70, "body": 150, "best_format": "B2B hekimden hekime ortak takip + Mikrogen dış lab iş birliği PDF carousel"},
}

MARKET_AD_INTEL = {
    "🇩🇪 Almanya (Germany)": {
        "volume": "243 vaka (1. Pazar)",
        "root_cause": "Embryonenschutzgesetz nedeniyle rutin PGT-A yasağı; embriyoların yalnızca mikroskop görünümüne göre seçilmesi",
        "best_time_tsi": "Salı & Perşembe 20:00–22:00 TSİ (18:00–20:00 CET)",
        "keywords": "`Präimplantationsdiagnostik Türkei`, `PGT-A 24 Stunden Ergebnis Ankara`, `Embryo Chromosomenanalyse Türkei`, `IVF Ankara direkt`",
        "hook_sample": "Unter dem Mikroskop sehen Embryonen oft perfekt aus – doch selbst ein Embryo mit Down-Syndrom kann unter dem Mikroskop gesund wirken. Mit GEN-ART Express PGT-A liegt das Ergebnis in nur 24 Stunden vor.",
        "channel_tip": "Google Search (Almanca/Türkçe) %55 + Meta Reels (Türk diasporası & Alman çiftler) %35 + Retargeting %10."
    },
    "🇮🇶 Irak (Iraq)": {
        "volume": "117 vaka (2. Pazar)",
        "root_cause": "Akraba evliliği kaynaklı tek gen hastalıkları (Talasemi/SMA — PGT-M), şiddetli erkek faktörü (Mikro-TESE) ve yerel genetik lab açığı",
        "best_time_tsi": "Perşembe & Cuma 20:30–23:00 TSİ",
        "keywords": "`فحص جيني للأجنة تركيا`, `أطفال أنابيب أنقرة`, `تفتيش مجهري Mikro-TESE أنقرة`, `PGT-M الثلاسيميا تركيا`",
        "hook_sample": "لا تكرر نفس البروتوكول وتخسر وقتك وأملك: في GEN-ART أنقرة تصدر نتائج Express PGT-A خلال 24 ساعة فقط مع مختبر ميكروجين الداخلي.",
        "channel_tip": "Irak lehçesine uygun Arapça TikTok + Instagram Reels + Google Search, doğrudan Arapça koordinatör WhatsApp hattına bağlanmalı."
    },
    "🇦🇿 Azerbaycan (Azerbaijan)": {
        "volume": "98 vaka (3. Pazar)",
        "root_cause": "Kimlikle vizesiz 2 saat direkt Bakü–Ankara uçuşu; İstanbul zincirlerinin yüksek fiyatından (€5.500+) ve 2. seyahatten kaçış",
        "best_time_tsi": "Salı, Çarşamba, Pazar 18:30–20:30 TSİ (Bakü 19:30–21:30)",
        "keywords": "`Ankara süni mayalanma`, `PGT-A genetik test Türkiyə`, `Bakı Ankara IVF 17 gün`",
        "hook_sample": "Bakıdan 2 saatlıq uçuşla şəxsiyyət vəsiqəsi ilə Ankaraya gəlin — 2 dəfə uçmaq və €3.000+ artıq ödəmək əvəzinə 24 saatda Express PGT-A nəticəsi alın.",
        "channel_tip": "Meta Reels (hekim anlatımlı) %50 + Google Search %35 + Bakü jinekolog B2B LinkedIn %15."
    },
    "🇺🇸 ABD (United States)": {
        "volume": "77 vaka (4. Pazar)",
        "root_cause": "ABD'de $18.000–$28.000 IVF+PGT maliyeti vs. Ankara'da 5'te 1 fiyat; 2. kez kıtalararası uçamama → 24 saat Express PGT-A tek seyahat zorunluluğu",
        "best_time_tsi": "Salı–Cuma 20:30–23:00 TSİ (US East 12:30–15:00 EST)",
        "keywords": "`IVF with PGT-A abroad single trip`, `24 hour PGT-A Turkey`, `affordable IVF genetics Ankara`",
        "hook_sample": "Why pay $25,000 in the US—or fly overseas twice for slow outside genetics labs? GEN-ART Ankara delivers Express PGT-A results in 24 hours.",
        "channel_tip": "YouTube Ads + Google Search (İngilizce) + şeffaf maliyet & 17 gün tek seyahat karşılaştırma landing sayfası."
    },
    "🇬🇧 İngiltere (UK)": {
        "volume": "Yüksek Büyüme Koridoru",
        "root_cause": "NHS 12–18 ay bekleme kuyruğu + Londra özel kliniklerinde £9.000–£14.000 maliyet + İstanbul karmaşasından kaçış",
        "best_time_tsi": "Salı–Cuma 20:30–22:30 TSİ (Londra 17:30–19:30 GMT)",
        "keywords": "`IVF PGT-A Turkey vs UK NHS`, `single trip IVF Ankara`, `ST-0625 licensed IVF clinic Turkey`",
        "hook_sample": "Waiting 18 months on an NHS list silently costs ovarian reserve. Get 24-hour in-house Express PGT-A in calm Ankara at a third of London private prices.",
        "channel_tip": "Google Search (UK) + YouTube/Instagram karşılaştırmalı eğitim videoları + ST-0625 & İngilizce ön test PDF."
    },
    "🇦🇪 BAE & Körfez (MENA)": {
        "volume": "15+ vaka (Çok Yüksek Gelir)",
        "root_cause": "Körfez'de Google Ads IVF kısıtı nedeniyle sosyal keşif; VIP mahremiyet ve 24 saat Express PGT-A + PGT-M hızı",
        "best_time_tsi": "Perşembe & Cuma 19:00–21:30 TSİ (Dubai 20:00–22:30 GST)",
        "keywords": "⚠️ BAE/Suudi/Kuveyt'te Google IVF reklamı kısıtlıdır — Meta Reels, TikTok ve WhatsApp Lead Ads kullanın!",
        "hook_sample": "VIP privacy in Ankara without waiting 4 weeks for an external genetics lab: 24-hour Express PGT-A & PGT-M under one roof.",
        "channel_tip": "Meta Reels + TikTok (%75) + Arapça/İngilizce VIP WhatsApp koordinatör hattı (%25)."
    },
    "🇫🇷🇳🇱 Fransa & Hollanda (AB)": {
        "volume": "95 vaka toplam (50 FR + 45 NL)",
        "root_cause": "Fransa'da DPI-A (PGT-A) yasağı + 18 ay bekleme; Hollanda'da 3 sigorta hakkı sonrası genetik taramasız başarısızlıklar",
        "best_time_tsi": "Salı–Perşembe 20:00–22:00 TSİ (CET 18:00–20:00)",
        "keywords": "`DPI-A PGT-A Turquie Ankara`, `IVF genetisch onderzoek Turkije`, `24h Express PGT-A`",
        "hook_sample": "3 deneme bitti ama size hâlâ 'embriyolar mikroskopta iyi görünüyordu' mu dendi? 24 saatte Express PGT-A ile genetik netliğe ulaşın.",
        "channel_tip": "Meta Reels (Türkçe + Fransızca/İngilizce altyazılı) + Google Search yüksek niyetli ikinci görüş kampanyası."
    },
    "🇰🇿🇺🇿 Kazakistan & Özbekistan (CIS)": {
        "volume": "13+ vaka (Hızlı Büyüme)",
        "root_cause": "Tekrarlayan IVF başarısızlıkları, yerel NGS/PGT-M açığı, Rusça/Türkçe koordinasyon kolaylığı",
        "best_time_tsi": "Salı, Çarşamba, Pazar 16:30–19:00 TSİ",
        "keywords": "`ЭКО с ПГТ-А Анкара Турция`, `генетический анализ эмбрионов 24 часа`",
        "hook_sample": "Микроскоп не показывает хромосомы эмбриона. В GEN-ART Анкара результаты Express PGT-A готовы всего за 24 часа.",
        "channel_tip": "Instagram Reels (Rusça/Türkçe) + Google Search + ön testlerin ülkede yapılıp 15–17 günde Ankara planı."
    },
    "🇹🇷 Türkiye (Yurtiçi)": {
        "volume": "Ankara & Çevre İller",
        "root_cause": "Prof. Dr. Volkan Baltacı genetik liderliği, 24 saat Express PGT-A, tekrarlayan başarısızlıkta ikinci görüş",
        "best_time_tsi": "Salı–Perşembe & Pazar 19:30–21:30 TSİ",
        "keywords": "⚠️ Türkiye içi sağlık tanıtım mevzuatı (12 Kasım 2025): Sadece bilgilendirme & farkındalık odaklı içerik; reklam yasağına dikkat!",
        "hook_sample": "Embriyolar mikroskop altında güzel görünebilir; ancak kromozomal sağlığı yalnızca PGT-A gösterir. GEN-ART — Bilimin ışığında, geleceğe umutla.",
        "channel_tip": "Yurtiçinde ücretli sponsorlu reklam yerine organik hekim bilgilendirme Reels/YouTube + SEO blog + Google Haritalar otoritesi."
    }
}


def _render_html(html_str: str) -> None:
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def _load_env_var(var_name: str) -> str:
    """Safely loads an API key from environment, Streamlit secrets, or gitignored local .env file."""
    val = os.getenv(var_name, "").strip()
    if val:
        return val
    try:
        if var_name in st.secrets:
            s_val = str(st.secrets[var_name]).strip()
            if s_val:
                return s_val
    except Exception:
        pass
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for raw_line in f:
                    line = raw_line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    if k.strip() == var_name:
                        return v.strip().strip('"').strip("'")
        except Exception:
            pass
    return ""


def _resolve_openai_key() -> str:
    """Returns active OpenAI API key from session override or local .env / env."""
    sess_val = st.session_state.get("openai_user_api_key", "").strip()
    return sess_val or _load_env_var("OPENAI_API_KEY")


def _build_ad_system_prompt(market: str, platform: str, language: str, budget_eur: int) -> str:
    """Builds a comprehensive, GEN-ART-grounded system prompt for OpenAI ChatGPT / Gemini."""
    memories = load_ai_memories()
    mem_block = ""
    if memories:
        mem_lines = [f"- [{m.get('id')}] ({m.get('market')}): {m.get('content')}" for m in memories[:5]]
        mem_block = "\n\nKULLANICININ KALICI HAFIZASINDAKI MARKA NOTLARI (MUTLAKA DIKKATE AL):\n" + "\n".join(mem_lines)

    return (
        "Sen GEN-ART Tüp Bebek ve Mikrogen Genetik Merkezi (Ankara, T.C. Sağlık Bakanlığı Yetkili Sağlık Turizmi Merkezi ST-0625) için çalışan kıdemli bir Performans Reklam Stratejisti, Kreatif Direktör ve Davranışsal Pazarlama Uzmanısın.\n"
        "KLİNİK GERÇEKLER:\n"
        "- Kurucu/Liderlik: Prof. Dr. Volkan Baltacı & In-House Mikrogen Akredite Genetik Laboratuvarı (embriyoloji ile aynı binada).\n"
        "- EN GÜÇLÜ FARK: GEN-ART Express PGT-A ile genetik analiz sonuçları YALNIZCA 24 SAAT içinde hazır olur! Dış lab kullanan rakiplerde 3–4 hafta sürer ve hasta 2. kez uçmak zorunda kalır (€3.000–€4.500 ek maliyet).\n"
        "- Bilimsel Kanca: Embriyolar mikroskop altında güzel görünebilir (örneğin Down sendromlu embriyo da mikroskopta sağlıklı görünür) ama mikroskop genetik yapıyı göstermez.\n"
        "- Kalış Süreleri: Tek seyahat Express NGS/PGT-A 17 gün; 2 aşamalı IVF+PGT 15 gün + Uzaktan Takip 2 gün. Ön testlerde Kadın Karyotip (MUST) ve Erkek Spermiogram (MUST).\n"
        "- Resmi Slogan: 'GEN-ART — Bilimin ışığında, geleceğe umutla.'\n"
        "- Mevcut Reklam Harcaması: €0 (sıfırdan büyüme) ve ST-0625 ile T.C. Ticaret Bakanlığı'ndan yurt dışı dijital reklamlarda %60 devlet teşviki var.\n"
        "- ETİK & MEVZUAT (ST-0625 & 12 Kasım 2025): ASLA '%100', 'garantili gebelik', 'mucize', 'en ucuz' gibi yasaklı ifadeler kullanma.\n"
        f"- AKTİF KAMPANYA BAĞLAMI: Pazar={market} | Platform={platform} | Dil={language} | Aylık Bütçe=€{budget_eur:,}\n"
        f"{mem_block}\n\n"
        "YANIT FORMATIN:\n"
        "Kullanıcı bir reklam metni, fikir veya soru gönderdiğinde HER ZAMAN 3 net bölümle Türkçe (ve istenen hedef dilde hazır reklam örnekleriyle) yanıt ver:\n"
        "1. **🔎 Önerdiğiniz Reklamın Yorumu & Puanı (0–100):** Güçlü yanlar, eksik/zayıf noktalar, ST-0625 mevzuat kontrolü ve 'Ne Kaybeder?' (Loss Aversion) değerlendirmesi.\n"
        "2. **✍️ İyileştirilmiş 2 Hazır Reklam Versiyonu:** (A) Kayıp Çerçeveli (24 Saat Express PGT-A / Mikroskop / 2. Uçuş Kaybı) ve (B) Chris Voss Kalibre Sorulu Versiyon.\n"
        "3. **💡 Ek Tavsiyeler & 3 Yeni Yaratıcı Reklam Fikri:** Platform, hedefleme, yayın saati (TSİ), görsel/video kanca ve A/B test önerisi."
    )


def _call_openai_chatgpt(messages_history: list, system_prompt: str, api_key: str, model_name: str = "gpt-4o-mini"):
    """Calls real OpenAI ChatGPT API over HTTPS with full multi-turn conversation history."""
    if not api_key:
        return None, None
    url = "https://api.openai.com/v1/chat/completions"
    api_msgs = [{"role": "system", "content": system_prompt}]
    for m in messages_history[-10:]:
        role = m.get("role", "user")
        if role in ("user", "assistant"):
            api_msgs.append({"role": role, "content": m.get("content", "")})

    payload = {
        "model": model_name,
        "messages": api_msgs,
        "temperature": 0.65,
        "max_tokens": 1400
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key.strip()}"
            }
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            res_data = json.loads(resp.read().decode("utf-8"))
            text = res_data["choices"][0]["message"]["content"]
            return text, f"Canlı OpenAI ChatGPT ({model_name})"
    except urllib.error.HTTPError as he:
        try:
            err_body = he.read().decode("utf-8", errors="ignore")
            err_msg = json.loads(err_body).get("error", {}).get("message", str(he))
        except Exception:
            err_msg = str(he)
        return None, f"OpenAI API Hatası ({he.code}): {err_msg}"
    except Exception as exc:
        return None, f"OpenAI Bağlantı Hatası: {exc}"


def _call_gemini_fallback(user_prompt: str, system_prompt: str, api_key: str):
    """Optional Gemini fallback if user configured Gemini API key instead of OpenAI."""
    if not api_key:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key.strip()}"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {"temperature": 0.65, "maxOutputTokens": 1400}
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            res_data = json.loads(resp.read().decode("utf-8"))
            return res_data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None


def _local_critique_and_brainstorm(user_msg: str, market: str, platform: str, language: str, budget_eur: int, is_ideas_only: bool = False) -> str:
    """
    Rich, GEN-ART-grounded interactive Ad Critique, Rewrite & Brainstorming Engine.
    Actually analyzes the user's pasted ad draft/question (compliance, loss framing, clinical proof, length, CTA),
    gives a score, rewrites 2 stronger versions, and provides 3 fresh creative ideas + tactical recommendations.
    """
    m_info = MARKET_AD_INTEL.get(market, MARKET_AD_INTEL["🇩🇪 Almanya (Germany)"])
    p_info = PLATFORM_LIMITS.get(platform, PLATFORM_LIMITS["📸 Instagram / Meta Reels & Feed"])
    low = user_msg.lower()
    char_len = len(user_msg.strip())
    net_after_grant = int(round(budget_eur * 0.40))

    # Relevant persistent memories
    rel_mems = find_relevant_memories(f"{market} {user_msg}", max_items=2)
    mem_note = ""
    if rel_mems:
        mem_ids = ", ".join(f"`{m['id']}`" for m in rel_mems)
        mem_note = f"\n\n🧠 **Kalıcı Hafızanızdan Referans Alındı ({mem_ids}):** 24 saat Express PGT-A, mikroskop vs. Down sendromu bilimsel kancası ve resmi sloganınız (`GEN-ART — Bilimin ışığında, geleceğe umutla.`) önerilere dahil edildi."

    # Pure Brainstorming / Extra Ideas Mode
    if is_ideas_only or any(k in low for k in ["ekstra fikir", "yeni fikir", "fikir üret", "tavsiye ver", "kampanya fikri", "ne reklamı"]):
        return (
            f"### 💡 **{market} × {platform} İçin 5 Yeni Yüksek Dönüşümlü Reklam Fikri & Stratejik Tavsiyeler**\n\n"
            f"**📊 Kampanya Bağlamı:** {market} (*{m_info['volume']}*) • Bütçe: **€{budget_eur:,}/ay** *(ST-0625 %60 devlet teşviki sonrası net maliyet: **€{net_after_grant:,}/ay**)* • En İyi Yayın: **{m_info['best_time_tsi']}**\n\n"
            f"---\n"
            f"#### 🚀 **5 Yeni Reklam Konsepti (Kayıp + Bilimsel Kanıt Odaklı):**\n"
            f"1. **🔬 'Mikroskop Yanılgısı' Pattern-Interrupt Videosu (35 sn Reels/Shorts):**\n"
            f"   - *Kanca (0–3 sn):* Ekranda mükemmel bir embriyo görüntüsü + yazı: *\"Bu embriyo mikroskop altında kusursuz görünüyor — peki kromozomal olarak sağlıklı mı?\"*\n"
            f"   - *Mesaj:* Down sendromlu embriyonun bile mikroskopta sağlıklı görünebildiği gerçeği → **GEN-ART Express PGT-A ile 24 saatte kromozomal doğrulama**.\n"
            f"2. **✈️ '2 Uçuş vs. 1 Seyahat' Maliyet & Zaman Karşılaştırması (Carousel / Split-Screen):**\n"
            f"   - *Sol Taraf (Dış Lab):* 4 hafta bekleme + zorunlu dondurma + 2. uçak & otel = **+€3.000–€4.500 kayıp**.\n"
            f"   - *Sağ Taraf (GEN-ART Mikrogen):* Aynı binada laboratuvar + **24 saat Express PGT-A** + **17 gün tek seyahat** (veya 2 aşamalıda **15 gün + 2 gün uzaktan takip**).\n"
            f"3. **👨‍⚕️ 'Dosyanızı Gelmeden İnceleyelim' İkinci Görüş Lead Reklamı (WhatsApp Click-to-Chat):**\n"
            f"   - *Kanca:* *\"Önceki başarısız denemenizin genetik kök nedenini bilmeden aynı protokolü tekrarlamak size kaç ay kaybettiriyor?\"*\n"
            f"   - *Teklif:* Prof. Dr. Volkan Baltacı & Mikrogen ekibi ön dosya incelemesi + **Kadın Karyotip (MUST) & Erkek Spermiogram (MUST)** hazırlık listesi PDF'i.\n"
            f"4. **🏛️ 'Neden İstanbul Değil, Sakin Ankara?' Güven & Kortizol Kreatifi:**\n"
            f"   - *Kanca:* 3 saat metropol trafiği ve her kontrolde farklı doktor gören dev zincirler yerine; Esenboğa'dan 20 dk mesafede, baştan sona aynı kıdemli hekimle müstakil butik merkez.\n"
            f"5. **🧪 'Erkek Faktöründe Gizli Kayıp' (Sperm DNA / Mikro-TESE Farkındalık Reklamı):**\n"
            f"   - *Kanca:* *\"Rutin spermiogram normal denildi ama yine tutmadı mı?\"* → Üroloji + embriyoloji aynı binada, KVKK Madde 6 tam mahremiyet.\n\n"
            f"---\n"
            f"#### 🎯 **Pazar & Bütçe İçin Altın Tavsiyeler:**\n"
            f"- **Kök Neden Odağı:** {m_info['root_cause']}.\n"
            f"- **Önerilen Kanal Dağılımı:** {m_info['channel_tip']}\n"
            f"- **Hedef Anahtar Kelimeler / Not:** {m_info['keywords']}\n"
            f"- **Hedef Dilde Hazır Açılış Örneği:** *\"{m_info['hook_sample']}\"*\n"
            f"- **A/B Test Kuralı:** İlk 10 günde bütçenin %70'ini 2 farklı kancayla (Kayıp Kancası vs. 24 Saat Hız Kancası) test edin; tıklama oranı (CTR) %2'nin altında kalan kreatifi 5. günde kapatın."
            f"{mem_note}"
        )

    # Full Interactive Critique + Rewrite + Recommendations on the User's Ad Draft/Message
    strengths = []
    weaknesses = []
    score = 62

    # 1. Compliance check (ST-0625)
    found_forb = [t for t in FORBIDDEN_ST0625_TERMS if t in low]
    if found_forb:
        weaknesses.append(f"🚨 **ST-0625 Mevzuat Riski:** Metinde yasaklı/riskli ifade tespit edildi (`{', '.join(found_forb)}`). Sağlık Bakanlığı yönetmeliği gereği kesin başarı/indirim vaatlerini hemen kaldırın.")
        score -= 22
    else:
        strengths.append("✅ **ST-0625 Sağlık Mevzuatı Temiz:** Yasaklı garanti, mucize veya şok fiyat ifadesi yok.")
        score += 8

    # 2. Loss Framing ("Ne Kaybeder?") check
    loss_terms = ["kaybet", "kayıp", "risk", "hata", "bekle", "2 kez uç", "ikinci uçuş", "mikroskop", "down", "yasak", "zaman", "rezerv", "boşa", "lose", "wait", "cost", "verlier"]
    if any(k in low for k in loss_terms):
        strengths.append("✅ **Kayıp Çerçevesi (Loss Aversion) Var:** Hasta sadece ne kazanacağını değil, neyi riske attığını da hissediyor — kaydırmayı durdurma gücü yüksek.")
        score += 12
    else:
        weaknesses.append("⚠️ **'Ne Kaybeder?' Eksik (Sadece Kazanç Odaklı):** Metin şu an rakipler gibi standart kazanç dilinde kalmış. Hastanın GEN-ART'a gelmezse ne kaybedeceğini (6–12 ay rezerv, mikroskop yanılgısı, 2. uçuş + €3.000) mutlaka ilk 2 cümleye ekleyin.")
        score -= 8

    # 3. GEN-ART Clinical Proof check
    proof_terms = ["24 saat", "24 stunden", "24 hour", "express", "pgt-a", "pgt-m", "ngs", "mikrogen", "volkan baltacı", "st-0625", "17 gün", "15 gün", "uzaktan", "ankara"]
    matched_proofs = [t for t in proof_terms if t in low]
    if matched_proofs:
        strengths.append(f"✅ **Somut GEN-ART Farkı Güçlü:** Metinde ayırt edici kanıtlar kullanılmış (`{', '.join(matched_proofs[:5])}`).")
        score += 12
    else:
        weaknesses.append("⚠️ **GEN-ART'a Özel Somut Kanıt Eksik:** Bu metni başka bir klinik de logosunu değiştirip kullanabilir! **24 saat Express PGT-A**, **aynı binada Mikrogen Lab**, **ST-0625** veya **17 gün tek seyahat** farklarından en az birini ekleyin.")
        score -= 10

    # 4. CTA / Question check
    cta_terms = ["?", "whatsapp", "randevu", "incele", "ön görüşme", "konsültasyon", "rapor", "mesaj", "dm", "yazın", "contact", "consultation", "kontakt"]
    if any(k in low for k in cta_terms):
        strengths.append("✅ **Etkileşim / Eylem Çağrısı (CTA) Mevcut:** İzleyici bir sonraki adımı veya soruyu net görebiliyor.")
        score += 8
    else:
        weaknesses.append("⚠️ **Net CTA & Chris Voss Sorusu Eksik:** Reklamın sonunda hastaya *'Mevcut raporlarınızı online değerlendirmek için WhatsApp'tan yazın'* veya kalibre bir soru ekleyin; aksi halde izleyici okuyup geçer.")
        score -= 8

    # 5. Platform length & "You Rule" check
    if "Google Search" in platform and char_len > 120:
        weaknesses.append(f"⚠️ **Google Search Karakter Limiti:** Metniniz {char_len} karakter — Google Search RSA için başlıkları **maks. 30 karakter**, açıklamaları **maks. 90 karakter** olacak şekilde kısa parçalara bölün.")
    elif "Meta" in platform and char_len > 350:
        weaknesses.append(f"⚠️ **Meta 'Devamını Gör' Kırılımı ({char_len} krk):** Instagram/Facebook ilk **125 karakterden** sonrasını gizler. En vurucu kayıp cümleniz mutlaka ilk 2 satırda yer almalı.")
    else:
        strengths.append(f"✅ **Format Uyumu ({char_len} karakter):** {platform} için okunabilir uzunlukta.")

    you_hits = len(re.findall(r"\b(siz|sizin|size|sen|your|you|ihr|sie|أنت)\b", low))
    if you_hits >= 1:
        strengths.append("✅ **Hasta Odaklı ('Siz') Dili:** Doğrudan hastaya hitap ediliyor.")
        score += 4
    else:
        weaknesses.append("💡 **'Siz' Dili Önerisi:** 'Kliniğimiz / biz' yerine doğrudan 'sizin embriyonuz / sizin zamanınız' dilini kullanmak tıklama oranını (CTR) %18–25 artırır.")

    score = max(25, min(97, score))
    score_badge = "🟢 Güçlü (Yayına Yakın)" if score >= 80 else ("🟠 Orta — Güçlendirilmeli" if score >= 60 else "🔴 Revizyon Gerekli")

    # Build 2 improved rewrites tailored to selected language & market
    if "Almanca" in language:
        v1 = (
            "Unter dem Mikroskop sehen Embryonen oft perfekt aus – doch selbst ein Embryo mit Down-Syndrom kann unter dem Mikroskop gesund wirken. "
            "Ohne PGT-A riskieren Paare wertvolle Zeit und schmerzhafte Fehlversuche.\n"
            "Dank GEN-ART Express PGT-A im eigenen Mikrogen-Labor in Ankara liegt Ihr genetisches Ergebnis in nur 24 Stunden vor – ohne zweiten Flug und ohne wochenlanges Warten. "
            "Schreiben Sie uns jetzt auf WhatsApp für Ihre kostenlose Vorab-Einschätzung (ST-0625). GEN-ART – Im Licht der Wissenschaft, mit Hoffnung in die Zukunft."
        )
        v2 = (
            "Wie würde es Ihre Planung verändern, wenn Sie vor dem Transfer in nur 24 Stunden chromosomale Klarheit hätten – statt wochenlang auf ein externes Labor zu warten?\n"
            "In Ankara (3,5 Std. Direktflug, ST-0625) vereint GEN-ART Embryologie & Mikrogen-Genetik unter einem Dach. Vorab-Tests bequem in Deutschland, strukturierter Aufenthalt in Ankara.\n"
            "👉 Fordern Sie jetzt Ihre Vorab-Test-Checkliste per WhatsApp an."
        )
    elif "İngilizce" in language:
        v1 = (
            "Embryos can look textbook-perfect under a microscope—yet microscopy alone cannot reveal chromosomal health (even an embryo with Down syndrome can appear healthy). "
            "Skipping PGT-A or waiting 4 weeks for an outside lab costs months of biological time and €3,000+ in second-trip expenses.\n"
            "At GEN-ART Ankara (ST-0625), our in-house Mikrogen genetics lab delivers Express PGT-A results in just 24 hours—so your transfer is planned in a single calm trip. "
            "Message our medical team on WhatsApp for an online case review. GEN-ART — Guided by science, toward hope."
        )
        v2 = (
            "How would avoiding a second international flight—and getting Express PGT-A results in 24 hours—change your IVF timeline this year?\n"
            "Complete pre-arrival tests at home, consult online with our senior physicians, and experience calm, boutique genetics-led IVF in Ankara.\n"
            "👉 Tap WhatsApp for your personalized pre-test checklist & timeline."
        )
    elif "Arapça" in language:
        v1 = (
            "قد تبدو الأجنة مثالية تحت المجهر، لكن المجهر لا يكشف البنية الكروموسومية للجنين (حتى الجنين المصاب بمتلازمة داون قد يبدو سليماً تحت المجهر). "
            "إجراء النقل دون فحص جيني أو انتظار المختبرات الخارجية لأسابيع يعني خسارة وقت ثمين وتكلفة سفر ثانية.\n"
            "بفضل تقنية Express PGT-A في مختبر ميكروجين داخل مركز GEN-ART في أنقرة (ترخيص ST-0625)، تصدر نتائج الفحص الجيني خلال 24 ساعة فقط لتخطيط نقل الأجنة السليمة دون تأخير.\n"
            "تواصل معنا عبر واتساب لتقييم تقاريرك أونلاين بالعربية. GEN-ART — في ضوء العلم، نحو أمل المستقبل."
        )
        v2 = (
            "كيف ستتغير خطتك العلاجية إذا حصلت على نتيجة الفحص الجيني للأجنة خلال 24 ساعة فقط في أنقرة دون الحاجة للسفر مرتين؟\n"
            "رحلات مباشرة من بغداد وأربيل ودبي إلى أنقرة، متابعة فردية مع كبار الأطباء، وسرية تامة.\n"
            "👉 أرسل تقاريرك الآن عبر واتساب للحصول على تقييم طبي مبدئي."
        )
    else:
        v1 = (
            "Embriyolar mikroskop altında kusursuz görünebilir; ancak mikroskoplar genetik yapıyı göstermez (örneğin Down sendromlu bir embriyo da mikroskop altında son derece sağlıklı görünür). "
            "PGT-A yapılmadan veya dış laboratuvar için 4 hafta bekleyip 2 kez uçarak ilerlemek; hem kıymetli biyolojik zamanınızı hem €3.000+ ekstra seyahat bütçenizi kaybettirir.\n"
            "GEN-ART Ankara'nın kendi Mikrogen genetik laboratuvarındaki Express PGT-A teknolojisiyle sonuçlarınız yalnızca 24 saat içinde hazır olur. "
            "Ön değerlendirme için raporlarınızı WhatsApp'tan paylaşın (ST-0625). GEN-ART — Bilimin ışığında, geleceğe umutla."
        )
        v2 = (
            "Mevcut raporlarınızı bir genetik uzmanına göstermeden ve embriyolarınız 24 saatlik Express PGT-A ile doğrulanmadan yeni bir denemeye başlamak planlarınızı nasıl etkiler?\n"
            "Prof. Dr. Volkan Baltacı liderliğinde embriyoloji ve Mikrogen genetiğinin aynı binada çalıştığı GEN-ART Ankara'da, ön testlerinizi ülkenizde tamamlayıp 2 kez uçmadan tek seyahatte ilerleyin.\n"
            "👉 Ülkenizde yaptıracağınız zorunlu ön test listesi ve online hekim ön görüşmesi için hemen WhatsApp'tan yazın."
        )

    strengths_md = "\n".join(f"- {s}" for s in strengths) if strengths else "- Metin başlangıç fikri olarak net bir amaca sahip."
    weaknesses_md = "\n".join(f"- {w}" for w in weaknesses) if weaknesses else "- Kritik bir zayıflık tespit edilmedi; A/B kanca testiyle CTR daha da yukarı çekilebilir."

    return (
        f"### 🔎 **1. Önerdiğiniz Reklamın Yorumu & Puanı: `{score} / 100` ({score_badge})**\n\n"
        f"**✅ Güçlü Yanlar:**\n{strengths_md}\n\n"
        f"**⚠️ Geliştirilmesi Gereken Noktalar:**\n{weaknesses_md}\n\n"
        f"---\n"
        f"### ✍️ **2. Yorumlayarak İyileştirdiğim 2 Hazır Reklam Versiyonu ({language} • {platform})**\n\n"
        f"**🅰️ Versiyon A — Kayıp Çerçevesi + 24 Saat Express PGT-A (Yüksek Dönüşüm):**\n"
        f"> {v1.replace(chr(10), chr(10) + '> ')}\n\n"
        f"**🅱️ Versiyon B — Chris Voss Kalibre Sorulu & Güven Odaklı (Düşük Reklam Maliyeti):**\n"
        f"> {v2.replace(chr(10), chr(10) + '> ')}\n\n"
        f"---\n"
        f"### 💡 **3. Ek Tavsiyeler & 3 Yeni Yaratıcı Fikir ({market})**\n"
        f"1. **Kreatif / Görsel Fikri 1:** İlk 3 saniyede bölünmüş ekran kullanın — solda *'Mikroskop Görünümü: Kusursuz'* / sağda *'Kromozom Testi (PGT-A): Riskli vs. Sağlıklı'* + **'24 SAATTE SONUÇ'** rozeti.\n"
        f"2. **Kreatif / Görsel Fikri 2:** **'2 Uçuş (€3.000+ Ek Masraf & 4 Hafta Bekleme) vs. GEN-ART Ankara 17 Gün Tek Seyahat'** infografik carousel'i hazırlayın ve reklamı doğrudan WhatsApp koordinatörüne bağlayın.\n"
        f"3. **Retargeting (Yeniden Pazarlama) Fikri 3:** Videonun %50'sini izleyen ama yazmayan kişilere 3 gün sonra **'Ankara'ya Gelmeden Önce Kendi Ülkenizde Yaptırmanız Gereken Ön Test Listesi (Karyotip + Spermiogram)'** ücretsiz PDF reklamı gösterin.\n\n"
        f"**📌 Medya Planlama & Bütçe Tavsiyesi (€{budget_eur:,}/ay → ST-0625 %60 Teşvikle Net €{net_after_grant:,}/ay):**\n"
        f"- **Önerilen Format:** {p_info['best_format']}\n"
        f"- **En İyi Yayın Penceresi:** {m_info['best_time_tsi']}\n"
        f"- **Kanal Stratejisi:** {m_info['channel_tip']}\n"
        f"- **Önerilen Arama Kelimeleri:** {m_info['keywords']}"
        f"{mem_note}"
    )


def render_ad_chatgpt_consultant(key_prefix: str = "adgpt") -> None:
    """Renders the Interactive ChatGPT Ad Strategist, Critique & Brainstorming Studio."""
    if "ad_chatgpt_history" not in st.session_state or not st.session_state["ad_chatgpt_history"]:
        st.session_state["ad_chatgpt_history"] = [
            {
                "role": "assistant",
                "content": (
                    "👋 **Merhaba! Ben GEN-ART Reklam Stratejisti & ChatGPT Kreatif Danışmanınızım.**\n\n"
                    "Vereceğiniz reklamın metnini, fikrini, görsel/video taslağını veya aklınızdaki soruyu aşağıya yazın — size her seferinde:\n"
                    "1. **🔎 Önerdiğiniz Reklamın Detaylı Yorumunu & 0–100 Puanını** *(ST-0625 mevzuat, Kayıp Çerçevesi, GEN-ART farkı & karakter limiti)*,\n"
                    "2. **✍️ Yorumlayarak İyileştirilmiş 2 Hazır Reklam Versiyonunu** *(hedef dilinizde kopyala-yapıştır)*,\n"
                    "3. **💡 Ek Stratejik Tavsiyeleri & 3 Yeni Yaratıcı Reklam Fikrini** sunayım.\n\n"
                    "🔑 *Aşağıdan kendi **OpenAI ChatGPT API anahtarınızı (`sk-...`)** bağlayarak doğrudan canlı **GPT-4o / GPT-4o-mini** ile konuşabilir, anahtar girmeden de **Yerleşik GEN-ART Reklam Yorumlayıcı Motoru** ile anında çalışabilirsiniz.*"
                )
            }
        ]

    has_openai = bool(_resolve_openai_key())
    mode_badge = "🟢 Canlı OpenAI ChatGPT Bağlı (Aktif)" if has_openai else "⚡ GEN-ART Reklam AI Motoru + ChatGPT API Hazır"

    _render_html(f"""
    <div style="background: linear-gradient(135deg, rgba(9, 34, 43, 0.96), rgba(14, 47, 59, 0.94)); border: 2px solid #00F0FF; box-shadow: 0 5px 25px rgba(0, 240, 255, 0.2); border-radius: 14px; padding: 16px 20px; margin-bottom: 14px;">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
            <div style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 26px;">💬</span>
                <div>
                    <h3 style="color: #00F0FF; font-size: 17px; font-weight: 800; margin: 0;">
                        ChatGPT Reklam Sohbeti, Yorumlayıcı &amp; Yaratıcı Fikir Stüdyosu
                    </h3>
                    <div style="font-size: 12.2px; color: #CBD5E1; margin-top: 3px;">
                        Vereceğiniz reklamı yazın → ChatGPT yorumlasın, puanlasın, iyileştirilmiş 2 yeni metin ve ek reklam fikirleri önersin
                    </div>
                </div>
            </div>
            <span style="background: rgba(16, 185, 129, 0.2); border: 1px solid #10B981; color: #6EE7B7; font-size: 11px; padding: 5px 11px; border-radius: 7px; font-weight: 700;">
                {mode_badge}
            </span>
        </div>
    </div>
    """)

    # 1. Campaign Context Bar (4 compact controls)
    ctx1, ctx2, ctx3, ctx4 = st.columns([1.25, 1.35, 1.0, 0.9])
    with ctx1:
        sel_market = st.selectbox(
            "🌍 Hedef Ülke / Pazar:",
            list(MARKET_AD_INTEL.keys()),
            index=0,
            key=f"{key_prefix}_market"
        )
    with ctx2:
        sel_platform = st.selectbox(
            "📣 Reklam Platformu:",
            list(PLATFORM_LIMITS.keys()),
            index=0,
            key=f"{key_prefix}_platform"
        )
    with ctx3:
        sel_lang = st.selectbox(
            "🗣️ Reklam Dili:",
            ["🇹🇷 Türkçe", "🇩🇪 Almanca (DE)", "🇬🇧 İngilizce (EN)", "🇮🇶 Arapça (AR)", "🇷🇺 Rusça (RU)"],
            index=0,
            key=f"{key_prefix}_lang"
        )
    with ctx4:
        sel_budget = st.number_input(
            "💶 Aylık Bütçe (€):",
            min_value=500,
            max_value=50000,
            value=3500,
            step=500,
            key=f"{key_prefix}_budget"
        )

    # 2. Quick Starter Action Chips (including loading MEM-001!)
    st.markdown("<div style='font-size: 12px; font-weight: 700; color: #FFA34D; margin: 6px 0 6px 0;'>⚡ Hızlı Başlangıç (Tek Tıkla Reklam Yorumlat veya Fikir İste):</div>", unsafe_allow_html=True)
    qb1, qb2, qb3, qb4 = st.columns(4)
    pending_msg = None
    pending_ideas_mode = False

    with qb1:
        if st.button("🇩🇪 Hafızadaki MEM-001 Metnini Reklam Olarak Yorumla", key=f"{key_prefix}_q_mem1", use_container_width=True):
            mems = load_ai_memories()
            m1_txt = mems[0]["content"] if mems else "Embriyolar mikroskop altında güzel görünebilir... GEN-ART Express PGT-A 24 saat."
            pending_msg = f"Şu metni {sel_market} pazarı için {sel_platform} reklamı olarak vermek istiyorum. Yorumla, puanla, iyileştir ve ek fikirler ver:\n\n{m1_txt}"
    with qb2:
        if st.button("💡 Bu Ülke İçin 5 Yeni Reklam Fikri & Kanca Üret", key=f"{key_prefix}_q_ideas", use_container_width=True):
            pending_msg = f"{sel_market} pazarı ve {sel_platform} için €{sel_budget:,} bütçeyle 5 yeni reklam fikri, kayıp kancası ve stratejik tavsiye ver."
            pending_ideas_mode = True
    with qb3:
        if st.button("✈️ '2 Kez Uçma / 24 Saat PGT-A' Reklam Taslağı Yorumla", key=f"{key_prefix}_q_2flight", use_container_width=True):
            pending_msg = (
                "Şöyle bir reklam vermeyi düşünüyorum, yorumlar mısın?: "
                "'Türkiye'de tüp bebek ve genetik test yaptırırken dış laboratuvar yüzünden 4 hafta bekleyip 2 kez uçmayın. "
                "Ankara GEN-ART'ta kendi Mikrogen laboratuvarımızla Express PGT-A sonuçları 24 saatte hazır. Ücretsiz online ön görüşme için WhatsApp'tan yazın.'"
            )
    with qb4:
        if st.button("🎯 Bütçe & Hedefleme Tavsiyesi İste", key=f"{key_prefix}_q_budget", use_container_width=True):
            pending_msg = f"{sel_market} pazarı için aylık €{sel_budget:,} bütçeyi {sel_platform} ve diğer kanallara nasıl bölmeliyim? Hangi hedef kitle, saat ve A/B test kurgusuyla başlamalıyım?"
            pending_ideas_mode = True

    # 3. Chat History Display
    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    with st.container():
        for msg in st.session_state["ad_chatgpt_history"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # 4. Interactive Input Form (Write ad draft, ask for critique, ask for extra ideas, or save to memory)
    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    with st.form(f"{key_prefix}_chat_form", clear_on_submit=True):
        user_draft = st.text_area(
            "Vereceğiniz Reklam Metnini, Fikrinizi veya Sorunuzu Yazın:",
            height=105,
            placeholder=(
                "Örnek 1 (Reklamını Yorumlat): 'Almanya'ya şöyle bir Instagram Reels reklamı çıkmak istiyorum: [metniniz]... Nasıl olmuş, nesi eksik, daha güçlü nasıl yazarız?'\n"
                "Örnek 2 (Fikir & Tavsiye İste): 'Irak pazarı için Mikro-TESE ve PGT-M reklamında hangi görsel ve 3 saniyelik kancayı kullanalım?'"
            ),
            label_visibility="collapsed"
        )
        fc1, fc2, fc3, fc4 = st.columns([2.0, 1.8, 1.5, 0.9])
        with fc1:
            send_btn = st.form_submit_button("🚀 ChatGPT'ye Gönder & Yorumla", type="primary", use_container_width=True)
        with fc2:
            ideas_btn = st.form_submit_button("💡 Ek Tavsiye & 5 Fikir Üret", use_container_width=True)
        with fc3:
            save_mem_btn = st.form_submit_button("🧠 Kalıcı Hafızaya Kaydet", use_container_width=True)
        with fc4:
            clear_btn = st.form_submit_button("🗑️ Temizle", use_container_width=True)

    if clear_btn:
        st.session_state["ad_chatgpt_history"] = []
        st.rerun()

    if save_mem_btn and user_draft.strip():
        entry = add_ai_memory(
            content=user_draft.strip(),
            market=sel_market,
            category="Reklam & Sosyal Medya Notu"
        )
        st.success(f"✅ Reklam notunuz kalıcı hafıza sistemine (`{entry['id']}` — {entry['market']}) kaydedildi!")
        pending_msg = user_draft.strip()

    if send_btn and user_draft.strip():
        pending_msg = user_draft.strip()
        pending_ideas_mode = False
    elif ideas_btn:
        pending_msg = (
            user_draft.strip()
            if user_draft.strip()
            else f"{sel_market} pazarı ve {sel_platform} için €{sel_budget:,} bütçeyle 5 yeni reklam fikri ve stratejik tavsiye ver."
        )
        pending_ideas_mode = True

    if pending_msg:
        st.session_state["ad_chatgpt_history"].append({"role": "user", "content": pending_msg})
        sys_prompt = _build_ad_system_prompt(sel_market, sel_platform, sel_lang, int(sel_budget))

        openai_key = _resolve_openai_key()
        openai_model = st.session_state.get("openai_user_model", "gpt-4o-mini")
        gemini_key = st.session_state.get("gemini_user_api_key", "") or _load_env_var("GEMINI_API_KEY")

        with st.spinner("ChatGPT Reklam Stratejisti reklamınızı yorumluyor ve yeni fikirler hazırlıyor..."):
            reply_text = None
            engine_note = ""
            api_warning = ""

            if openai_key:
                reply_text, info = _call_openai_chatgpt(
                    st.session_state["ad_chatgpt_history"],
                    sys_prompt,
                    openai_key,
                    model_name=openai_model
                )
                if reply_text:
                    engine_note = f"\n\n---\n🤖 **Yanıt Motoru:** *{info}*"
                else:
                    api_warning = f"\n\n> ⚠️ *{info} — Yerleşik GEN-ART Reklam AI Motoru ile yanıt üretildi.*"

            if not reply_text and gemini_key:
                g_reply = _call_gemini_fallback(pending_msg, sys_prompt, gemini_key)
                if g_reply:
                    reply_text = g_reply
                    engine_note = "\n\n---\n🤖 **Yanıt Motoru:** *Canlı Gemini API*"

            if not reply_text:
                reply_text = _local_critique_and_brainstorm(
                    pending_msg,
                    market=sel_market,
                    platform=sel_platform,
                    language=sel_lang,
                    budget_eur=int(sel_budget),
                    is_ideas_only=pending_ideas_mode
                )
                engine_note = "\n\n---\n🤖 **Yanıt Motoru:** *GEN-ART Yerleşik Reklam Yorumlayıcı & Fikir Motoru (Dilerseniz aşağıdan OpenAI API anahtarı girerek doğrudan canlı GPT-4o'ya geçebilirsiniz.)*"

            st.session_state["ad_chatgpt_history"].append({
                "role": "assistant",
                "content": f"{reply_text}{api_warning}{engine_note}"
            })
        st.rerun()

    # 5. OpenAI ChatGPT API Config + 1-Click ChatGPT.com Web Super-Prompt
    exp1, exp2 = st.columns(2)
    with exp1:
        with st.expander("🔑 Canlı ChatGPT (OpenAI API) Bağlantısı", expanded=False):
            if has_openai:
                st.success("🔒 OpenAI API anahtarı sunucu tarafında gizli olarak aktif — arayüzde, tarayıcıda ve GitHub'da kesinlikle görünmez.")
            else:
                st.caption("OpenAI API anahtarınızı (`sk-...`) girerseniz bu sohbet doğrudan canlı ChatGPT (`gpt-4o-mini` veya `gpt-4o`) üzerinden çalışır.")
            k_in = st.text_input(
                "OpenAI API Key (Gizli — Değiştirmek İçin Yeni Anahtar Girin):",
                type="password",
                value="",
                placeholder="•••••••••••••••••••••••••••• (Gizli ve Korumalı)",
                key=f"{key_prefix}_openai_key_in"
            )
            m_in = st.selectbox(
                "ChatGPT Modeli:",
                ["gpt-4o-mini", "gpt-4o"],
                index=0 if st.session_state.get("openai_user_model", "gpt-4o-mini") == "gpt-4o-mini" else 1,
                key=f"{key_prefix}_openai_model_in"
            )
            if st.button("💾 ChatGPT Bağlantısını Kaydet", key=f"{key_prefix}_save_openai", use_container_width=True):
                if k_in.strip():
                    st.session_state["openai_user_api_key"] = k_in.strip()
                st.session_state["openai_user_model"] = m_in
                st.success("✅ ChatGPT ayarları güvenli şekilde güncellendi!")
                st.rerun()

    with exp2:
        with st.expander("🌐 ChatGPT.com (Web/Plus) İçin Hazır GEN-ART Süper Promptu", expanded=False):
            st.caption("API anahtarı kullanmadan kendi ChatGPT.com hesabınızda devam etmek isterseniz bu hazır GEN-ART brifini tek tıkla kopyalayıp yapıştırın:")
            last_user_msg = next(
                (m["content"] for m in reversed(st.session_state["ad_chatgpt_history"]) if m["role"] == "user"),
                "[Buraya reklam metninizi veya fikrinizi yapıştırın]"
            )
            super_prompt = (
                f"Sen GEN-ART Tüp Bebek & Mikrogen Genetik Merkezi (Ankara, ST-0625) için çalışan kıdemli bir uluslararası sağlık turizmi reklam stratejistisin.\n"
                f"Önemli Klinik Gerçekler: Kendi Mikrogen laboratuvarımızla Express PGT-A sonuçları yalnızca 24 saatte hazır olur; dış lab bekleyip 2. kez uçma (€3.000+ ek masraf) gerekmez. "
                f"Bilimsel kanca: Mikroskop altında Down sendromlu bir embriyo bile sağlıklı görünebilir, kromozomal yapıyı yalnızca PGT-A gösterir. Slogan: 'GEN-ART — Bilimin ışığında, geleceğe umutla.'\n"
                f"Kural: ST-0625 sağlık mevzuatına uy (%100, garanti, mucize yasak). Kayıp Çerçevesi (Ne Kaybeder?) + Chris Voss kalibre soru kullan.\n"
                f"Kampanya: Pazar={sel_market} | Platform={sel_platform} | Dil={sel_lang} | Aylık Bütçe=€{int(sel_budget):,}.\n\n"
                f"Benim reklam önerim / sorum:\n\"\"\"\n{last_user_msg}\n\"\"\"\n\n"
                f"Lütfen: 1) Önerdiğim reklamı 0-100 puanla ve dürüstçe yorumla, 2) Yorumlayarak iyileştirilmiş 2 hazır reklam metni yaz, 3) Ek 3 yaratıcı reklam fikri ve hedefleme/saat tavsiyesi ver."
            )
            st.code(super_prompt, language="markdown")
            st.link_button("🚀 ChatGPT.com'u Yeni Sekmede Aç", "https://chatgpt.com/", use_container_width=True)
