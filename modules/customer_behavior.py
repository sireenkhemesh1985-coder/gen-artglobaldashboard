"""
Module 11: Customer Behavior & Market Research Center (Müşteri Davranışı & Pazar Araştırması)
Powered by installed skills:
- synthetic-market-research (SSR Likert 1-5 synthetic personas, purchase intent & pricing test)
- customer-research (Voice of Customer / review mining, pains, triggers, objections, JTBD)
- marketing-psychology (behavioral biases & ethical mental models for medical decision-making)
- market-segments (3-5 distinct segments with demographics, JTBD, product fit & competitive landscape)
- market-research-analyst & market-researcher (structured market & behavioral synthesis)
"""

import re
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from utils.loss_voss_framework import render_loss_and_voss_section

COUNTRY_PROFILES = {
    "Irak": {
        "price_sensitivity": 0.65,
        "trust_weight": 0.85,
        "travel_ease": 0.82,
        "base_intent": 4.1,
        "personas": [
            ("Bağdat • 32 yaş • Orta-Üst Gelir", "2 başarısız yerel deneme sonrası Arapça destekli ve şeffaf genetik tanı arıyor."),
            ("Erbil • 37 yaş • Yüksek Gelir", "Kısa uçuş mesafesi ve Ankara'daki akademik uzmanlık nedeniyle hızlı karar verebiliyor."),
            ("Basra • 29 yaş • Orta Gelir", "Toplam tedavi + konaklama maliyetini baştan net görmek istiyor; aile onayı önemli."),
            ("Süleymaniye • 35 yaş • Orta-Üst Gelir", "Erkek faktörü (Mikro-TESE) için gizlilik ve yüksek laboratuvar standardı öncelikli."),
            ("Bağdat • 41 yaş • Yüksek Gelir", "Yaş faktörü nedeniyle PGT-A taramasını zorunlu görüyor, bekleme süresine duyarlı."),
        ],
    },
    "Azerbaycan": {
        "price_sensitivity": 0.60,
        "trust_weight": 0.88,
        "travel_ease": 0.94,
        "base_intent": 4.3,
        "personas": [
            ("Bakü • 31 yaş • Orta-Üst Gelir", "Dil bariyeri yok, vizesiz seyahat ve doğrudan Ankara uçuşu kararını hızlandırıyor."),
            ("Bakü • 38 yaş • Yüksek Gelir", "Tekrarlayan IVF başarısızlığı sonrası genetik ikinci görüş için Ankara'yı tercih ediyor."),
            ("Gence • 34 yaş • Orta Gelir", "Ön testleri Bakü'de yaptırıp Ankara'da kalış süresini 12-15 güne indirmek istiyor."),
            ("Sumqayıt • 28 yaş • Orta Gelir", "Sosyal medyada doktor videoları ve hasta deneyimleri üzerinden güven inşa ediyor."),
            ("Bakü • 40 yaş • Yüksek Gelir", "PGT-M tek gen taraması için akademik genetik laboratuvar arıyor."),
        ],
    },
    "Almanya & Avrupa Diasporası": {
        "price_sensitivity": 0.40,
        "trust_weight": 0.92,
        "travel_ease": 0.88,
        "base_intent": 3.9,
        "personas": [
            ("Berlin • 36 yaş • Orta-Üst Gelir", "Almanya'daki yasal PGT kısıtlamaları ve uzun bekleme listeleri nedeniyle Türkiye'yi araştırıyor."),
            ("Köln • 33 yaş • Orta Gelir", "Türkçe/Almanca iletişim kurabileceği ve şeffaf raporlama sunan yetkili klinik arıyor."),
            ("Münih • 39 yaş • Yüksek Gelir", "Avrupa standartlarında akreditasyon (ST-0625) ve bilimsel veri olmadan karar vermiyor."),
            ("Frankfurt • 31 yaş • Orta-Üst Gelir", "İş izni kısıtlı olduğu için 15 günlük net seyahat ve tedavi takvimi talep ediyor."),
            ("Stuttgart • 42 yaş • Yüksek Gelir", "Önceki Avrupa kliniği deneyimi sonrası kişiye özel protokol ve ikinci görüş istiyor."),
        ],
    },
    "İngiltere": {
        "price_sensitivity": 0.45,
        "trust_weight": 0.90,
        "travel_ease": 0.80,
        "base_intent": 3.7,
        "personas": [
            ("Londra • 37 yaş • Yüksek Gelir", "NHS bekleme süresi ve özel klinik yüksek fiyatları nedeniyle yurtdışı seçeneklerini kıyaslıyor."),
            ("Manchester • 34 yaş • Orta-Üst Gelir", "İngilizce tıbbi raporlama, Google yorumları ve şeffaf paket fiyatlandırmasına odaklanıyor."),
            ("Birmingham • 32 yaş • Orta Gelir", "Online doktor konsültasyonunda net yanıt hızı (ilk 4 saat) güven kararını belirliyor."),
            ("Leeds • 40 yaş • Yüksek Gelir", "PGT-A NGS teknolojisi ve embriyoloji laboratuvar başarı standartlarını sorguluyor."),
            ("Londra • 35 yaş • Orta-Üst Gelir", "İstanbul kalabalığı yerine sakin, klinik odaklı Ankara deneyimine pozitif bakıyor."),
        ],
    },
    "Kazakistan & Özbekistan": {
        "price_sensitivity": 0.58,
        "trust_weight": 0.84,
        "travel_ease": 0.78,
        "base_intent": 4.0,
        "personas": [
            ("Almatı • 35 yaş • Yüksek Gelir", "Rusça konuşan koordinatör ve genetik tarama uzmanlığı arıyor."),
            ("Astana • 33 yaş • Orta-Üst Gelir", "Tedavi öncesi testleri ülkesinde yapıp tek seferde Ankara'ya gelmeyi tercih ediyor."),
            ("Taşkent • 30 yaş • Orta Gelir", "Aile tavsiyesi ve WhatsApp üzerinden hızlı, sıcak iletişim kararında belirleyici."),
            ("Almatı • 39 yaş • Yüksek Gelir", "Tekrarlayan düşükler sonrası PGT-SR / PGT-A odaklı akademik merkez arıyor."),
            ("Taşkent • 36 yaş • Orta-Üst Gelir", "Şeffaf fiyat + konaklama + transfer koordinasyonunu tek elden almak istiyor."),
        ],
    },
}

JTBD_SEGMENTS = [
    {
        "Segment": "1. Tekrarlayan IVF & Genetik Arayıcılar",
        "Pazar Payı (%)": 32,
        "Büyüme (1-10)": 9.2,
        "Ürün Uyumu (0-100)": 96,
        "Fiyat Duyarlılığı (1-10)": 4.0,
        "Rekabet (1-10)": 5.5,
        "Demografi": "34–42 yaş, Orta-Üst/Yüksek gelir, Irak, Azerbaycan, Almanya, İngiltere, Kazakistan",
        "Fonksiyonel JTBD": "Önceki başarısız denemelerin nedenini bilimsel olarak tespit edip PGT-A/M ile doğru embriyoya ulaşmak.",
        "Duygusal JTBD": "Tekrar hayal kırıklığı yaşamama güveni ve 'bu kez gerçekten dosyama özel bakıldı' hissi.",
        "Sosyal JTBD": "Aile ve yakın çevre baskısını bilimsel, saygın bir akademik merkez seçimiyle yönetmek.",
        "Temel Engeller": "Önceki kliniklerden kalan güven kaybı, karmaşık tıbbi terimler, belirsiz toplam maliyet.",
        "GEN-ART Farkı": "Üreme genetiği odaklı konumlanma, NGS tabanlı PGT-A/M/SR, hekim ön dosya incelemesi.",
    },
    {
        "Segment": "2. Şiddetli Erkek Faktörü (Mikro-TESE)",
        "Pazar Payı (%)": 18,
        "Büyüme (1-10)": 8.4,
        "Ürün Uyumu (0-100)": 92,
        "Fiyat Duyarlılığı (1-10)": 4.5,
        "Rekabet (1-10)": 4.8,
        "Demografi": "30–44 yaş çiftler, Orta-Üst gelir, Irak, Körfez, Azerbaycan, Balkanlar",
        "Fonksiyonel JTBD": "Azospermi / şiddetli sperm sorununda üroloji ve embriyoloji eşgüdümüyle en yüksek sperm bulma şansına erişmek.",
        "Duygusal JTBD": "Yüksek mahremiyet, yargılanmadan anlaşılma ve umutlu ama gerçekçi tıbbi yönlendirme.",
        "Sosyal JTBD": "Konuyu dışarıya duyurmadan, gizlilik içinde saygın bir merkezde çözüme ulaşmak.",
        "Temel Engeller": "Mahremiyet kaygısı, eşzamanlı ameliyat/laboratuvar koordinasyonu eksikliği.",
        "GEN-ART Farkı": "KVKK uyumlu gizli süreç, deneyimli Mikro-TESE + ileri embriyoloji laboratuvar eşgüdümü.",
    },
    {
        "Segment": "3. Avrupa Diasporası (Yasal Kısıt & Bekleme Kaçışı)",
        "Pazar Payı (%)": 22,
        "Büyüme (1-10)": 8.8,
        "Ürün Uyumu (0-100)": 89,
        "Fiyat Duyarlılığı (1-10)": 3.8,
        "Rekabet (1-10)": 7.2,
        "Demografi": "32–41 yaş, Almanya, Hollanda, Fransa, İngiltere; yüksek dijital araştırma alışkanlığı",
        "Fonksiyonel JTBD": "Avrupa'daki uzun bekleme listeleri ve PGT kısıtlamalarını aşarak kısa izin döneminde planlı tedavi görmek.",
        "Duygusal JTBD": "Kendi dilinde (TR/EN/DE) anlaşılma, bürokratik stres olmadan net bir takvimle ilerleme.",
        "Sosyal JTBD": "Hem tıbbi kaliteyi koruyup hem de makul bütçeyle akılcı bir karar verdiğini hissetmek.",
        "Temel Engeller": "İş izni süresi (14–17 gün kısıtı), Türkiye'deki kliniklerin resmi yetkisini doğrulama ihtiyacı.",
        "GEN-ART Farkı": "ST-0625 Sağlık Bakanlığı akreditasyonu, ülke içi ön testlerle Ankara'da optimize kalış süresi.",
    },
    {
        "Segment": "4. Yakın Coğrafya İlk IVF Çiftleri",
        "Pazar Payı (%)": 20,
        "Büyüme (1-10)": 7.6,
        "Ürün Uyumu (0-100)": 84,
        "Fiyat Duyarlılığı (1-10)": 7.0,
        "Rekabet (1-10)": 8.1,
        "Demografi": "26–35 yaş, Orta gelir, Irak, Azerbaycan, Gürcistan, Özbekistan",
        "Fonksiyonel JTBD": "İlk tüp bebek sürecini sürpriz maliyet ve seyahat karmaşası olmadan güvenli şekilde tamamlamak.",
        "Duygusal JTBD": "Yabancı bir ülkede yalnız kalmama, 7/24 ulaşılabilir koordinatör desteği.",
        "Sosyal JTBD": "Yakın çevrenin önerdiği, bilindik ve güvenilir bir merkezde tedavi olmak.",
        "Temel Engeller": "Fiyat belirsizliği, vize/uçuş/konaklama organizasyonu, yavaş WhatsApp yanıtları.",
        "GEN-ART Farkı": "İlk 4 saat SLA, çok dilli koordinatör, Ankara'da sakin ve erişilebilir sağlık turizmi deneyimi.",
    },
    {
        "Segment": "5. B2B Yurtdışı Hekim & Klinik Referans Ağı",
        "Pazar Payı (%)": 8,
        "Büyüme (1-10)": 8.9,
        "Ürün Uyumu (0-100)": 91,
        "Fiyat Duyarlılığı (1-10)": 3.2,
        "Rekabet (1-10)": 4.2,
        "Demografi": "Yurtdışı Kadın Doğum & Üroloji uzmanları, genetik merkezleri (Irak, Azerbaycan, Orta Asya)",
        "Fonksiyonel JTBD": "Kendi ülkesinde çözülemeyen zorlu genetik/IVF vakalarını itibarını koruyarak güvenilir merkeze sevk etmek.",
        "Duygusal JTBD": "Hastasının iyi bakılacağına ve tedavi sonrası kendi takibine şeffaf raporla döneceğine emin olmak.",
        "Sosyal JTBD": "Uluslararası akademik iş birliğiyle kendi klinik prestijini artırmak.",
        "Temel Engeller": "Hasta geri bildirim eksikliği, etik ve şeffaf ortaklık protokolü olmaması.",
        "GEN-ART Farkı": "Akademik hekim-hekim konsültasyon hattı ve vaka sonrası detaylı klinik epikriz paylaşımı.",
    },
]

SAMPLE_VOC_TEXT = """1) "Daha önce kendi ülkemde 2 kez tüp bebek denedim ama başarısız oldu. Ankara'ya gelmeden önce mevcut raporlarımı doktorun incelemesi ve PGT-A gerekip gerekmediğini net söylemesi bana çok güven verdi."
2) "Toplam maliyetin içinde ilaçlar ve genetik test dahil mi baştan net görmek istiyoruz, sürpriz masraf çıkmasından çekiniyoruz."
3) "WhatsApp'tan yazdığımda 2 gün sonra dönüş yapan kliniklerden hemen vazgeçtim. Hızlı ve kendi dilimizde yanıt almak en önemli kriterimiz."
4) "İş yerinden en fazla 15 gün izin alabiliyorum. Testleri Almanya'da yaptırıp Ankara'da kaç gün kalmam gerektiğini netleştirebilir miyiz?"
5) "İstanbul çok kalabalık ve yorucu geldi; Ankara'nın daha sakin olması ve Sağlık Bakanlığı yetki belgesinin (ST-0625) açıkça paylaşılması kararımızda etkili oldu."
6) "Azospermi tanısı aldık, gizlilik bizim için çok önemli. Mikro-TESE ve laboratuvar sürecini aynı merkezde yürütebiliyor musunuz?"
"""

PSYCHOLOGY_MODELS = [
    {
        "Model": "Loss Aversion (Kayıp Kaçınması)",
        "Psikoloji": "İnsanlar eşdeğer bir kazançtan çok, zaman/para/umut kaybından kaçınmaya 2 kat daha fazla tepki verir.",
        "GEN-ART Uygulaması": "Tekrarlayan IVF başarısızlığı segmentinde 'yeni bir deneme' yerine 'aynı protokolle zaman ve umut kaybetmeden genetik nedenleri netleştirme' çerçevesi kullanın.",
        "Etik Sınır (ST-0625)": "Korku pazarlaması veya kesin başarı vaadi yapmadan, tamamen bilimsel tanı ve ikinci görüş odağında kalın.",
    },
    {
        "Model": "Uncertainty Reduction (Belirsizlik Azaltma)",
        "Psikoloji": "Sağlık turizminde dönüşümü öldüren en büyük bariyer fiyat değil, 'yabancı ülkede beni ne bekliyor?' belirsizliğidir.",
        "GEN-ART Uygulaması": "Adet gününe göre gün-gün Ankara seyahat takvimi, şeffaf ön test listesi ve ilk 4 saatte online hekim ön değerlendirmesi sunun.",
        "Etik Sınır (ST-0625)": "Tedavi süresinin hastanın klinik yanıtına göre değişebileceğini şeffafça belirtin.",
    },
    {
        "Model": "Authority & Credibility (Otorite & Kanıt)",
        "Psikoloji": "Yüksek riskli sağlık kararlarında hastalar reklam sloganlarına değil; resmi lisanslara, hekim uzmanlığına ve bilimsel derinliğe güvenir.",
        "GEN-ART Uygulaması": "ST-0625 yetki belgesi, embriyoloji/genetik laboratuvar standartları ve hekimlerin kısa bilgilendirici videolarını ilk temas noktasına koyun.",
        "Etik Sınır (ST-0625)": "Hasta gizliliğini (KVKK Madde 6) koruyun; onaylı ve bilgilendirici içerikler dışında hasta görüntüsü kullanmayın.",
    },
    {
        "Model": "Jobs-to-be-Done (JTBD) Çerçevelemesi",
        "Psikoloji": "Hastalar 'NGS cihazı' veya 'PGT-A' satın almaz; 'sağlıklı bir gebelik yolculuğu için en doğru klinik kararı verme huzurunu' satın alır.",
        "GEN-ART Uygulaması": "Reklam ve açılış sayfalarında teknik jargon yerine hastanın yaşadığı duruma (tekrarlayan başarısızlık, sınırlı izin süresi, gizlilik) doğrudan hitap edin.",
        "Etik Sınır (ST-0625)": "Tıbbi endikasyonun yalnızca hekim muayenesiyle kesinleşeceğini vurgulayın.",
    },
    {
        "Model": "Theory of Constraints (Darboğaz Teorisi)",
        "Psikoloji": "Hunide tek bir darboğaz tüm büyümeyi kilitler; diğer adımları iyileştirmek darboğaz çözülmeden sonuç vermez.",
        "GEN-ART Uygulaması": "100 başvurudan yalnızca 6'sı tedaviye başlıyorsa yeni reklam açmadan önce ilk 4 saat yanıt SLA'sı ve online konsültasyon geçişini çözün.",
        "Etik Sınır (ST-0625)": "Ölçülebilir operasyonel KPI'larla (SLA, konsültasyon oranı) haftalık takip yapın.",
    },
]


def _render_html(html_str: str) -> None:
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def _simulate_ssr_likert(
    country: str,
    concept_name: str,
    price_eur: int,
    scale_type: str,
    include_online_consult: bool,
    include_transparent_pricing: bool,
    include_multilingual_sla: bool,
) -> tuple:
    """Produces a deterministic, methodology-aligned SSR Likert 1-5 PMF and persona reactions."""
    profile = COUNTRY_PROFILES[country]
    base = profile["base_intent"]

    # Adjust based on price relative to expected clinic anchor (€4,200)
    price_delta = (4200 - price_eur) / 2500.0
    score_mean = base + (price_delta * profile["price_sensitivity"] * 0.9)

    if include_online_consult:
        score_mean += 0.25
    if include_transparent_pricing:
        score_mean += 0.22
    if include_multilingual_sla:
        score_mean += 0.18
    if "Fiyat" in scale_type:
        score_mean -= 0.25 if price_eur > 4500 else -0.10

    score_mean = float(np.clip(score_mean, 1.6, 4.8))

    # Build smooth Likert 1-5 PMF centered on score_mean
    points = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    sigma = 0.95
    raw_probs = np.exp(-0.5 * ((points - score_mean) / sigma) ** 2)
    probs = raw_probs / raw_probs.sum()
    pmf = {f"{int(p)} / 5": round(float(pr) * 100, 1) for p, pr in zip(points, probs)}
    top2 = round(float(probs[3] + probs[4]) * 100, 1)

    persona_rows = []
    for idx, (demo, trait) in enumerate(profile["personas"]):
        p_offset = ((idx % 3) - 1) * 0.28
        p_score = round(float(np.clip(score_mean + p_offset, 1.5, 5.0)), 1)
        if p_score >= 4.2:
            stance = "Yüksek Niyet (4–5)"
            reaction = f"'{concept_name}' teklifi ihtiyacımla örtüşüyor; özellikle ön görüşme ve net takvim güven veriyor."
        elif p_score >= 3.4:
            stance = "Kararsız / Bilgi Arayan (3–4)"
            reaction = f"Konsept mantıklı ama €{price_eur:,} paketine nelerin dahil olduğunu ve Ankara kalış gün sayısını netleştirmem gerekir."
        else:
            stance = "Düşük Niyet / Bariyerli (1–3)"
            reaction = f"€{price_eur:,} bütçemi zorluyor; seyahat ve vize sürecini netleştirmeden adım atmam zor."
        persona_rows.append(
            {
                "Persona (Demografi)": demo,
                "Davranış Profili": trait,
                "SSR Beklenen Skor": f"{p_score} / 5",
                "Eğilim": stance,
                "Sentetik Tepki Özeti": reaction,
            }
        )

    return round(score_mean, 2), top2, pmf, pd.DataFrame(persona_rows)


def _analyze_voc_text(text: str) -> dict:
    lines = [ln.strip() for ln in text.strip().split("\n") if ln.strip()]
    themes = {
        "Güven, Yetki & Uzmanlık": ["güven", "yetki", "st-0625", "doktor", "uzman", "başarı", "pgt", "genetik", "rapor", "trust", "doctor"],
        "Maliyet & Fiyat Şeffaflığı": ["maliyet", "fiyat", "masraf", "dahil", "ücret", "bütçe", "euro", "price", "cost", "transparent"],
        "Yanıt Hızı & İletişim (SLA)": ["whatsapp", "dönüş", "hızlı", "dil", "iletişim", "yanıt", "koordinatör", "response", "language"],
        "Seyahat, İzin & Lojistik": ["ankara", "istanbul", "izin", "gün", "uçuş", "vize", "seyahat", "kalış", "travel", "visa", "days"],
        "Mahremiyet & Duygusal Güven": ["gizlilik", "mahremiyet", "azospermi", "mikro-tese", "başarısız", "stres", "privacy", "confidential"],
    }
    counts = {}
    lowered_all = text.lower()
    for theme, kws in themes.items():
        counts[theme] = sum(len(re.findall(re.escape(kw), lowered_all)) for kw in kws)

    objection_signals = []
    if any(w in lowered_all for w in ["masraf", "fiyat", "maliyet", "dahil", "cost", "price"]):
        objection_signals.append("Toplam paket kapsamı ve sürpriz maliyet endişesi (Şeffaf kalem listesi gerekli).")
    if any(w in lowered_all for w in ["2 gün", "geç", "dönüş", "yanıt", "slow"]):
        objection_signals.append("Yavaş ilk yanıt süresi nedeniyle aday kaybı (İlk 4 saat SLA kritik).")
    if any(w in lowered_all for w in ["izin", "kaç gün", "vize", "seyahat", "visa"]):
        objection_signals.append("İş izni ve Ankara'da kalış süresi belirsizliği (Ön test + gün-gün takvim gerekli).")
    if any(w in lowered_all for w in ["gizlilik", "mahremiyet", "privacy"]):
        objection_signals.append("Yüksek mahremiyet beklentisi (KVKK & gizli iletişim güvencesi öne çıkarılmalı).")

    triggers = []
    if any(w in lowered_all for w in ["başarısız", "2 kez", "denedim", "failed"]):
        triggers.append("Önceki başarısız IVF denemeleri sonrası ikinci görüş arayışı.")
    if any(w in lowered_all for w in ["azospermi", "mikro-tese", "pgt"]):
        triggers.append("İleri genetik tanı (PGT-A/M) veya erkek faktörü (Mikro-TESE) teşhisi.")
    if any(w in lowered_all for w in ["kalabalık", "sakin", "ankara"]):
        triggers.append("Büyük metropol stresi yerine sakin ve düzenli klinik ortamı tercihi.")

    return {
        "line_count": len(lines),
        "theme_counts": counts,
        "objections": objection_signals or ["Belirgin itiraz sinyali yakalanmadı; daha fazla ham yorum/transkript ekleyin."],
        "triggers": triggers or ["Net tetikleyici olay (trigger event) için hasta görüşme notları ekleyin."],
    }


def render_customer_behavior(filtered_leads=None):
    _render_html("""
    <div style="margin-bottom: 14px;">
        <h2 style="color: #FFFFFF; font-size: 20px; font-weight: 700; margin: 0;">
            🧠 Customer Behavior & Uluslararası Hasta Davranış Zekası
        </h2>
        <div style="font-size: 13px; color: #94A3B8; margin-top: 4px;">
            <b>synthetic-market-research (SSR)</b>, <b>customer-research</b>, <b>marketing-psychology</b>, <b>market-segments (JTBD)</b>, <b>market-research-analyst</b> ve <b>market-researcher</b> skilleriyle güçlendirilmiş davranışsal araştırma merkezi
        </div>
    </div>
    """)

    tab_loss_voss, tab_ssr, tab_jtbd, tab_voc, tab_psych = st.tabs([
        "📉 Ne Kaybeder? & Chris Voss Soruları",
        "🧪 Sentetik Anket & Satın Alma Niyeti (SSR)",
        "🎯 Pazar Segmentleri & JTBD Uyumu",
        "💬 Müşteri Sesi (VoC) & Yorum Analizi",
        "🧠 Davranışsal Psikoloji & Kurulu Skiller",
    ])

    with tab_loss_voss:
        render_loss_and_voss_section(channel="customer_behavior", key_prefix="cb_lv")

    # ------------------------------------------------------------------
    # TAB 1: Synthetic Market Research (SSR Likert 1-5)
    # ------------------------------------------------------------------
    with tab_ssr:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>🧪 Ülke & Demografi Bazlı Sentetik Anket (Semantic Similarity Rating — SSR)</span>
                <span class="tag">synthetic-market-research</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Yeni bir tedavi paketini, fiyatlandırmayı veya teklifi yayına almadan önce hedef ülkelerdeki demografik personalar üzerinde <b>Likert 1–5 olasılık dağılımı (PMF)</b> ve <b>Top-2-Box</b> skoruyla hızlıca test edin.
            </div>
        </div>
        """)

        s1, s2 = st.columns([1.0, 1.25])
        with s1:
            st.markdown("#### 1. Araştırma & Konsept Kurulumu")
            sel_country = st.selectbox(
                "Hedef Ülke / Demografi", list(COUNTRY_PROFILES.keys()), key="cb_ssr_country"
            )
            concept_name = st.selectbox(
                "Test Edilecek Ürün / Tedavi Konsepti",
                [
                    "PGT-A / PGT-M Genetik Odaklı IVF Paketi",
                    "Tekrarlayan IVF Başarısızlığı İkinci Görüş Programı",
                    "Mikro-TESE & İleri Erkek Faktörü Paketi",
                    "Ankara 15-Gün Planlı Uluslararası IVF Paketi",
                ],
                key="cb_ssr_concept",
            )
            scale_type = st.selectbox(
                "Likert 1–5 Ölçeği",
                [
                    "Satın Alma / Tedavi Niyeti (1=Kesinlikle Hayır → 5=Kesinlikle Evet)",
                    "Fiyat Kabul Edilebilirliği (1=Çok Pahalı → 5=Çok Makul)",
                    "Konsept Çekiciliği (1=Hiç Çekici Değil → 5=Çok Çekici)",
                ],
                key="cb_ssr_scale",
            )
            price_eur = st.slider(
                "Test Edilen Paket Fiyatı (€)",
                min_value=2500,
                max_value=8500,
                value=4200,
                step=250,
                key="cb_ssr_price",
            )
            st.markdown("**Teklif Güçlendiriciler (Bariyer Azaltıcılar):**")
            opt_consult = st.checkbox("Ülke içi ön test + Online Hekim Dosya İncelemesi", value=True, key="cb_opt_consult")
            opt_price = st.checkbox("Şeffaf Kalem Listesi (İlaç + Genetik + Transfer dahil/hariç net)", value=True, key="cb_opt_price")
            opt_sla = st.checkbox("Kendi Dilinde İlk 4 Saat Yanıt Garantisi (SLA)", value=True, key="cb_opt_sla")

        with s2:
            mean_score, top2_pct, pmf, persona_df = _simulate_ssr_likert(
                country=sel_country,
                concept_name=concept_name,
                price_eur=price_eur,
                scale_type=scale_type,
                include_online_consult=opt_consult,
                include_transparent_pricing=opt_price,
                include_multilingual_sla=opt_sla,
            )

            st.markdown(f"#### 2. SSR Anket Sonuçları — {sel_country}")
            m1, m2, m3 = st.columns(3)
            m1.metric("Ortalama SSR Skoru", f"{mean_score} / 5.0")
            m2.metric("Top-2-Box (4+5 Puan)", f"%{top2_pct}")
            verdict = "🟢 Güçlü Pazar Uyumu" if top2_pct >= 65 else ("🟡 Optimize Edilmeli" if top2_pct >= 45 else "🔴 Yüksek Bariyer")
            m3.metric("Konsept Kararı", verdict)

            pmf_df = pd.DataFrame({"Likert Puanı": list(pmf.keys()), "Olasılık (%)": list(pmf.values())})
            fig_pmf = px.bar(
                pmf_df,
                x="Likert Puanı",
                y="Olasılık (%)",
                text_auto=".1f",
                color="Olasılık (%)",
                color_continuous_scale=["#1E3A5F", "#00F0FF"],
            )
            fig_pmf.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#F8FAFC"),
                coloraxis_showscale=False,
                height=250,
                margin=dict(t=10, b=10, l=10, r=10),
            )
            st.plotly_chart(fig_pmf, use_container_width=True)

        st.markdown("#### 3. Sentetik Demografik Persona Tepkileri (n = 5 Persona)")
        st.dataframe(persona_df, use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # TAB 2: Market Segments & JTBD Fit
    # ------------------------------------------------------------------
    with tab_jtbd:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>🎯 Pazar Segmentasyonu & Jobs-to-be-Done (JTBD) Ürün Uyumu</span>
                <span class="tag">market-segments + market-research-analyst</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                GEN-ART uluslararası hasta evrenini <b>5 ayrışık segmente</b> bölerek her segmentin fonksiyonel, duygusal ve sosyal işlerini (JTBD), engellerini ve ürün uyumunu karşılaştırın.
            </div>
        </div>
        """)

        seg_df = pd.DataFrame(JTBD_SEGMENTS)

        ch1, ch2 = st.columns([1.2, 1.0])
        with ch1:
            fig_seg = px.scatter(
                seg_df,
                x="Fiyat Duyarlılığı (1-10)",
                y="Ürün Uyumu (0-100)",
                size="Pazar Payı (%)",
                color="Segment",
                hover_data=["Büyüme (1-10)", "Rekabet (1-10)"],
                title="Segment Fırsat Haritası (Ürün Uyumu vs Fiyat Duyarlılığı)",
                color_discrete_sequence=["#00F0FF", "#F5821F", "#38BDF8", "#A78BFA", "#34D399"],
            )
            fig_seg.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#F8FAFC"),
                height=340,
                margin=dict(t=40, b=10, l=10, r=10),
                legend=dict(orientation="h", yanchor="top", y=-0.22),
            )
            st.plotly_chart(fig_seg, use_container_width=True)

        with ch2:
            st.markdown("#### 📊 Segment Özet Metrikleri")
            st.dataframe(
                seg_df[["Segment", "Pazar Payı (%)", "Büyüme (1-10)", "Ürün Uyumu (0-100)", "Rekabet (1-10)"]],
                use_container_width=True,
                hide_index=True,
            )

        selected_seg_name = st.selectbox(
            "Derin JTBD Profili İncelenecek Segment",
            seg_df["Segment"].tolist(),
            key="cb_jtbd_select",
        )
        seg_row = seg_df[seg_df["Segment"] == selected_seg_name].iloc[0]

        j1, j2 = st.columns(2)
        with j1:
            st.markdown(f"**Demografi:** {seg_row['Demografi']}")
            st.markdown(f"**🔧 Fonksiyonel JTBD:** {seg_row['Fonksiyonel JTBD']}")
            st.markdown(f"**❤️ Duygusal JTBD:** {seg_row['Duygusal JTBD']}")
            st.markdown(f"**👥 Sosyal JTBD:** {seg_row['Sosyal JTBD']}")
        with j2:
            st.markdown(f"**🚧 Temel Engeller & İtirazlar:** {seg_row['Temel Engeller']}")
            st.markdown(f"**🧬 GEN-ART Değer Önerisi & Farkı:** {seg_row['GEN-ART Farkı']}")
            st.metric("Segment Ürün Uyumu Skoru", f"{seg_row['Ürün Uyumu (0-100)']} / 100")

    # ------------------------------------------------------------------
    # TAB 3: Customer Research / Voice of Customer (VoC) Analyzer
    # ------------------------------------------------------------------
    with tab_voc:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>💬 Müşteri Sesi (VoC), Yorum & Görüşme Transkript Analizörü</span>
                <span class="tag">customer-research</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Hasta yorumlarını, WhatsApp konuşma özetlerini veya anket yanıtlarını yapıştırın; sistem <b>tekrarlayan temaları</b>, <b>satın alma tetikleyicilerini (Trigger Events)</b> ve <b>itirazları</b> otomatik ayrıştırsın.
            </div>
        </div>
        """)

        voc_input = st.text_area(
            "Hasta Yorumları / WhatsApp Notları / Anket Metinleri (KVKK gereği kişisel isim/telefon içermemelidir)",
            value=SAMPLE_VOC_TEXT,
            height=190,
            key="cb_voc_input",
        )
        voc_result = _analyze_voc_text(voc_input)

        vc1, vc2 = st.columns([1.15, 1.0])
        with vc1:
            theme_df = pd.DataFrame(
                {
                    "Tema": list(voc_result["theme_counts"].keys()),
                    "Sinyal Frekansı": list(voc_result["theme_counts"].values()),
                }
            ).sort_values("Sinyal Frekansı", ascending=True)
            fig_voc = px.bar(
                theme_df,
                x="Sinyal Frekansı",
                y="Tema",
                orientation="h",
                text_auto=True,
                color_discrete_sequence=["#00F0FF"],
                title=f"Yorumlarda Öne Çıkan Davranış Temaları ({voc_result['line_count']} kayıt)",
            )
            fig_voc.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#F8FAFC"),
                height=300,
                margin=dict(t=40, b=10, l=10, r=10),
            )
            st.plotly_chart(fig_voc, use_container_width=True)

        with vc2:
            st.markdown("#### ⚡ Tespit Edilen Tetikleyici Olaylar (Trigger Events)")
            for t in voc_result["triggers"]:
                st.markdown(f"- {t}")

            st.markdown("#### 🚧 Tespit Edilen İtirazlar & Dönüşüm Bariyerleri")
            for ob in voc_result["objections"]:
                st.markdown(f"- {ob}")

        if filtered_leads is not None and not filtered_leads.empty and "drop_off_reason" in filtered_leads.columns:
            st.markdown("#### 📉 HBYS / CRM Gerçek Kayıp Nedenleri (Aktif Filtre)")
            drop_df = (
                filtered_leads["drop_off_reason"]
                .dropna()
                .value_counts()
                .reset_index()
            )
            drop_df.columns = ["Kayıp Nedeni", "Hasta Sayısı"]
            drop_df = drop_df[drop_df["Kayıp Nedeni"].astype(str).str.strip() != ""]
            if not drop_df.empty:
                st.dataframe(drop_df.head(8), use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # TAB 4: Marketing Psychology & Installed Skills Reference
    # ------------------------------------------------------------------
    with tab_psych:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>🧠 Davranışsal Psikoloji & Etik Zihinsel Modeller</span>
                <span class="tag">marketing-psychology + market-researcher</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Uluslararası hastaların klinik seçimi sırasında etkili olan bilişsel önyargıları ve karar modellerini <b>etik ve ST-0625 mevzuatına tam uyumlu</b> biçimde uygulayın.
            </div>
        </div>
        """)

        st.dataframe(pd.DataFrame(PSYCHOLOGY_MODELS), use_container_width=True, hide_index=True)

        st.markdown("#### 📚 Kurulu Customer Behavior & Pazar Araştırması Skilleri")
        cb_skills = pd.DataFrame(
            [
                {
                    "Skill": "synthetic-market-research",
                    "Kaynak": "BayramAnnakov/synthetic-market-research",
                    "Uzmanlık": "SSR (Semantic Similarity Rating) ile ülke/demografi bazlı sentetik anket ve satın alma niyeti testi",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "customer-research",
                    "Kaynak": "coreyhaines31/marketingskills",
                    "Uzmanlık": "Müşteri yorumu (VoC), görüşme transkripti, itiraz, tetikleyici olay ve JTBD çıkarımı",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "marketing-psychology",
                    "Kaynak": "coreyhaines31/marketingskills",
                    "Uzmanlık": "70+ davranışsal psikoloji ve zihinsel model (Loss Aversion, Anchoring, JTBD, Inversion)",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "market-segments",
                    "Kaynak": "phuryn/pm-skills",
                    "Uzmanlık": "3–5 ayrışık segment tanımlama, demografi, JTBD, ürün uyumu ve rekabet analizi",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "market-research-analyst",
                    "Kaynak": "jmsktm/claude-settings",
                    "Uzmanlık": "Yapılandırılmış pazar araştırması, talep ve rakip konumlandırma analizi",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "market-researcher",
                    "Kaynak": "VoltAgent/awesome-claude-code-subagents",
                    "Uzmanlık": "Derin pazar ve tüketici davranışı araştırma ajanı çerçevesi",
                    "Durum": "✅ Kurulu",
                },
            ]
        )
        st.dataframe(cb_skills, use_container_width=True, hide_index=True)
