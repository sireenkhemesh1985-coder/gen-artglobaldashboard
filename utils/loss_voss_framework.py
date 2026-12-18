"""
Shared Cross-Channel Behavioral Framework for GEN-ART:
1. Loss Framing ("GEN-ART'ta Tedavi Olmazsa Ne Kaybeder?" / Cost of Inaction)
2. Chris Voss Calibrated Questions ("Nasıl / Ne" tactical empathy questions)
Used across Customer Behavior, Paid Ads, Blog SEO, and Video modules.
"""

import pandas as pd
import streamlit as st

LOSS_MATRIX = [
    {
        "Kayıp Boyutu": "🔬 Mikroskop Yanılgısı & Kromozomal Kayıp (PGT-A)",
        "Herkesin Yazdığı (Kazanç Odaklı — Sıradan)": "Sağlıklı embriyolarınızı seçip transfer ediyoruz.",
        "GEN-ART Kayıp Çerçevesi (Ne Kaybeder?)": "Embriyolar mikroskop altında kusursuz görünebilir — örneğin Down sendromlu bir embriyo da mikroskop altında son derece sağlıklı görünür. PGT-A olmadan transfer etmek; kromozomal sorunu görememek, düşük/başarısız deneme yaşamak ve aylar kaybetmek demektir.",
        "GEN-ART Çözümü": "GEN-ART Express PGT-A ile Yalnızca 24 Saatte Kromozomal Doğrulama — 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
    },
    {
        "Kayıp Boyutu": "⏳ Biyolojik Zaman & Yumurta Rezervi",
        "Herkesin Yazdığı (Kazanç Odaklı — Sıradan)": "Modern tüp bebek yöntemleriyle hayalinize ulaşın.",
        "GEN-ART Kayıp Çerçevesi (Ne Kaybeder?)": "Altta yatan genetik neden araştırılmadan yapılan her başarısız deneme sadece 1 ay değil; 6–12 aylık geri dönülmez biyolojik zaman ve rezerv kaybı demektir.",
        "GEN-ART Çözümü": "Mikrogen In-House Genetik Lab + İlk Adımda Kişiye Özel Dosya İncelemesi",
    },
    {
        "Kayıp Boyutu": "✈️ Çift Seyahat, İş İzni & €3.000+ Ek Maliyet",
        "Herkesin Yazdığı (Kazanç Odaklı — Sıradan)": "Türkiye'de konforlu sağlık turizmi deneyimi sunuyoruz.",
        "GEN-ART Kayıp Çerçevesi (Ne Kaybeder?)": "Dış laboratuvara bağımlı kliniklerde PGT-A sonucu 3–4 hafta sürer; embriyo dondurma + 2. uçuş zorunluluğu size ekstra €3.000+ masraf, çift iş izni ve aylar süren belirsizlik kaybettirir.",
        "GEN-ART Çözümü": "24 Saatte Express PGT-A Sonucu & 17 Günde Tek Seyahatte Transfer (Aynı Binada Mikrogen Lab)",
    },
    {
        "Kayıp Boyutu": "🧬 Aynı Protokolü Tekrarlama Riski",
        "Herkesin Yazdığı (Kazanç Odaklı — Sıradan)": "Kişiye özel tedavi planı hazırlıyoruz.",
        "GEN-ART Kayıp Çerçevesi (Ne Kaybeder?)": "Önceki başarısız denemelerin embriyolojik ve genetik raporu analiz edilmeden yeni döngüye girmek, aynı sonucu alma riskini ve duygusal yıpranmayı büyütür.",
        "GEN-ART Çözümü": "Prof. Dr. Volkan Baltacı & Genetik Ekibi Çift İmzalı İkinci Görüş",
    },
    {
        "Kayıp Boyutu": "🔒 Mahremiyet & Koordinasyon Kopukluğu",
        "Herkesin Yazdığı (Kazanç Odaklı — Sıradan)": "7/24 hasta desteği sağlıyoruz.",
        "GEN-ART Kayıp Çerçevesi (Ne Kaybeder?)": "Üroloji ve embriyoloji ekibi aynı merkezde koordine olmayan veya yanıtı günler süren süreçlerde hem sperm/embriyo zamanlaması hem mahremiyet riske girer.",
        "GEN-ART Çözümü": "ST-0625 Yetkili Merkez • KVKK Madde 6 • Çok Dilli İlk 4 Saat SLA",
    },
    {
        "Kayıp Boyutu": "🏙️ Plansız Şehir & Lojistik Yorgunluğu",
        "Herkesin Yazdığı (Kazanç Odaklı — Sıradan)": "VIP transfer ve otel desteği veriyoruz.",
        "GEN-ART Kayıp Çerçevesi (Ne Kaybeder?)": "Ön testleri ülkenizde tamamlamadan kalabalık metropol trafiğinde plansız günler geçirmek, tedavi stresini artırır ve izin günlerinizi tüketir.",
        "GEN-ART Çözümü": "Ülke İçi Ön Test + Sakin Ankara & Esenboğa Planlı Takvimi",
    },
]

VOSS_QUESTIONS_BY_CHANNEL = {
    "customer_behavior": [
        {
            "Soru (Chris Voss Calibrated Question)": "Önümüzdeki 6 ay içinde aynı belirsizlikle beklemeye devam ederseniz bu durum biyolojik zamanınızı ve planlarınızı nasıl etkiler?",
            "Psikolojik Etki": "Hareketsizliğin (ertelemenin) gerçek maliyetini hastanın kendi zihninde netleştirir.",
            "Kullanım Yeri": "WhatsApp / Online Konsültasyon / Hasta Araştırma Görüşmesi",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Önceki denemelerinizde sizi en çok yoran ve 'bir daha yaşamak istemiyorum' dediğiniz belirsizlik neydi?",
            "Psikolojik Etki": "Taktik empati kurar; hastanın gerçek kayıp korkusunu kendi kelimeleriyle ortaya çıkarır.",
            "Kullanım Yeri": "İlk Ön Eleme Formu & Koordinatör Görüşmesi",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Ankara'ya uçağa binmeden önce hangi tıbbi ve mali detayı netleştirirsek kendinizi tamamen güvende hissedersiniz?",
            "Psikolojik Etki": "Kontrol hissini hastaya verir; sürtünme ve itirazı doğrudan çözüm listesine dönüştürür.",
            "Kullanım Yeri": "Online Hekim Değerlendirmesi Öncesi",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Sadece 15–17 günlük iş izninizi kaybetmeden, 2 kez uçmak zorunda kalmadan bu süreci nasıl planlamayı tercih edersiniz?",
            "Psikolojik Etki": "GEN-ART'ın 17 Gün Express NGS farkını satış baskısı kurmadan hastaya onaylatır.",
            "Kullanım Yeri": "Avrupa & İngiltere Diaspora Segmenti",
        },
    ],
    "ads": [
        {
            "Soru (Chris Voss Calibrated Question)": "Aynı IVF protokolünü bir kez daha denemek size sadece bütçe değil, kaç aylık biyolojik zaman kaybettirir?",
            "Psikolojik Etki": "Kaydırmayı durduran (scroll-stopper) kayıp çerçeveli reklam kancası.",
            "Kullanım Yeri": "Meta / Instagram Reels Reklam İlk Cümlesi & Google Başlık",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "PGT-A için Türkiye'ye 2 kez uçmak zorunda kalmadan 17 günde süreci nasıl tamamlarsınız?",
            "Psikolojik Etki": "€3.000+ ek seyahat kaybını görünür kılar ve Express NGS merakını tetikler.",
            "Kullanım Yeri": "Almanya / İngiltere / Irak Google Search & Meta Lead Reklamı",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Mevcut raporlarınızda gözden kaçan tek bir genetik detay, yeni bir başarısız denemeye nasıl yol açabilir?",
            "Psikolojik Etki": "Tekrarlayan IVF segmentinde dosya incelemesi (ikinci görüş) talebi yaratır.",
            "Kullanım Yeri": "Retargeting Reklam Metni & WhatsApp Click-to-Chat",
        },
    ],
    "blog": [
        {
            "Soru (Chris Voss Calibrated Question)": "Genetik tarama (PGT-A) yapılmadan yapılan bir transferin size mal olabileceği en büyük gizli kayıp nedir?",
            "Psikolojik Etki": "Blog başlığında (H1) ve giriş paragrafında yüksek okunma süresi (dwell time) sağlar.",
            "Kullanım Yeri": "PGT-A / Tekrarlayan IVF Pillar Blog Başlığı & Giriş",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Yurtdışında klinik seçerken dış laboratuvara gönderilen biyopsiler zamanınızı ve bütçenizi nasıl etkiler?",
            "Psikolojik Etki": "Mikrogen In-House Laboratuvar farkını rakip karşılaştırması yapmadan kanıtlar.",
            "Kullanım Yeri": "Blog Ara Başlığı (H2) & Karşılaştırma Tablosu",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Ankara'ya gelmeden önce hangi ön testleri ülkenizde tamamlarsanız sürpriz kalış günü kaybını sıfırlarsınız?",
            "Psikolojik Etki": "Okuyucuyu doğrudan 'Ön Test PDF İndir / WhatsApp Ön Değerlendirme' CTA'sına taşır.",
            "Kullanım Yeri": "Makale İçi & Sonuç Dönüşüm Kutusu (CTA)",
        },
    ],
    "video": [
        {
            "Soru (Chris Voss Calibrated Question)": "Bir başarısız tüp bebek denemesi size sadece para değil, gerçekte kaç aylık biyolojik zaman kaybettiriyor?",
            "Psikolojik Etki": "İlk 3 saniyede (Hook) izleyiciyi durdurur; klasik 'Merhaba bugün...' girişini kırar.",
            "Kullanım Yeri": "Instagram Reels / TikTok / YouTube Shorts — 00:00–00:03 Hook",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Almanya'da PGT-A yasağı yüzünden beklerken her geçen ay neyi riske atıyorsunuz — ve 2 kez uçmadan 17 günde nasıl ilerleyebilirsiniz?",
            "Psikolojik Etki": "Hem kayıp çerçevesini hem Chris Voss 'Nasıl' sorusunu tek cümlede birleştirir.",
            "Kullanım Yeri": "Almanca / İngilizce Global Reels & YouTube Açılış",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Video bitmeden kendinize şu soruyu sorun: Mevcut raporlarınızı bir genetik uzmanına göstermeden yeni bir denemeye başlamak sizin için ne kadar mantıklı?",
            "Psikolojik Etki": "Yumuşak ama güçlü bitiş CTA'sı; kaydetme, yorum ve DM dönüşümünü artırır.",
            "Kullanım Yeri": "Video Son 5 Saniye Kapanış & Sabitlenmiş Yorum",
        },
    ],
}

GENERATOR_PRESETS = {
    "24 Saat Express PGT-A & Mikroskop Yanılgısı (Almanya/Avrupa)": {
        "loss": "Embriyolar mikroskop altında son derece güzel görünebilir; ancak mikroskoplar genetik yapıyı göstermez (örneğin Down sendromlu bir embriyo da mikroskop altında kusursuz görünür). PGT-A olmadan ilerlemek kromozomal risk, düşük ve geri dönülmez zaman kaybı demektir.",
        "voss": "Mikroskop altında sağlıklı görünen ama kromozomal olarak taranmamış bir embriyoyu transfer etmek size ne kadar zaman ve umut kaybettirebilir — ve 24 saatte Express PGT-A sonucuyla nasıl emin olabilirsiniz?",
        "cta": "GEN-ART Express PGT-A (24 saat sonuç) ile Ankara'da kişiye özel bilimsel yaklaşım için WhatsApp'tan ön değerlendirme alın. 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
    },
    "Tekrarlayan IVF Başarısızlığı": {
        "loss": "Önceki denemelerin genetik ve embriyolojik kök nedeni analiz edilmeden aynı protokolü tekrarlamak; size sadece bütçe değil, geri döndürülemeyen 6–12 aylık biyolojik zaman ve duygusal güç kaybettirir.",
        "voss": "Mevcut raporlarınızda gözden kaçan tek bir genetik detayı görmeden yeni bir denemeye başlamak planlarınızı nasıl etkiler?",
        "cta": "Raporlarınızı WhatsApp üzerinden iletin; Prof. Dr. Volkan Baltacı ve Mikrogen genetik ekibi dosya ön değerlendirmenizi yapsın (ST-0625).",
    },
    "PGT-A / PGT-M & Express NGS (17 Gün)": {
        "loss": "Dış genetik laboratuvarına bağımlı merkezlerde dondurma ve 2. uçuş zorunluluğu; ekstra €3.000+ seyahat maliyeti, iki ayrı iş izni ve aylarca bekleme kaybına yol açar.",
        "voss": "İki kez uçmak ve ekstra izin yakmak zorunda kalmadan, aynı binadaki Mikrogen genetik laboratuvarıyla 17 günde tek seyahatte nasıl ilerleyebilirsiniz?",
        "cta": "17 Günlük Express NGS & Ülke İçi Ön Test takviminizi öğrenmek için online ön görüşme planlayın.",
    },
    "Şiddetli Erkek Faktörü (Mikro-TESE)": {
        "loss": "Üroloji ve ileri embriyoloji laboratuvarının eşzamanlı çalışmadığı süreçlerde kritik sperm/doku zamanlaması ve mahremiyet beklentisi riske girebilir.",
        "voss": "Bu hassas süreçte mahremiyetinizi ve tıbbi zamanlamayı tek bir yetkili merkezde nasıl güvence altına almak istersiniz?",
        "cta": "KVKK uyumlu gizli online ön değerlendirme hattımızdan (ilk 4 saat SLA) uzman koordinatörümüzle görüşün.",
    },
    "Avrupa Diasporası (Almanya / İngiltere)": {
        "loss": "Avrupa'daki uzun bekleme listeleri ve PGT-A yasal kısıtlamaları nedeniyle ertelenen her dönem, yumurta rezervi ve zaman penceresi açısından sessiz bir kayıp üretir.",
        "voss": "İş izninizi aşmadan ve resmi akreditasyondan (ST-0625) ödün vermeden Ankara'da 15–17 günlük planı nasıl oluşturabilirsiniz?",
        "cta": "Kendi dilinizde (TR / DE / EN) ücretsiz ön test listesi ve online hekim görüşmesi talep edin.",
    },
}


def _render_html(html_str: str) -> None:
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def render_loss_and_voss_section(channel: str = "customer_behavior", key_prefix: str = "lv") -> None:
    """Renders the Loss Framing ('Ne Kaybeder?') + Chris Voss Calibrated Questions block."""
    channel_titles = {
        "customer_behavior": "Müşteri Davranışı & Konsültasyon",
        "ads": "Reklam Metni & Kreatif (Google / Meta / WhatsApp)",
        "blog": "Blog & SEO İçerikleri (H1 / H2 / CTA)",
        "video": "Video Hook, Senaryo & Kapanış (Reels / YouTube / TikTok)",
    }
    ch_label = channel_titles.get(channel, "Çok Kanallı İletişim")

    _render_html(f"""
    <div class="section-card" style="margin-top: 14px; border: 1px solid rgba(245, 130, 31, 0.45);">
        <div class="section-header">
            <span>📉 Kayıp Çerçevelemesi ("GEN-ART'ta Olmazsa Ne Kaybeder?") &amp; 🎙️ Chris Voss Calibrated Questions</span>
            <span class="tag">{ch_label}</span>
        </div>
        <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
            Rakiplerin tamamı <i>"Bizimle ne kazanırsınız?"</i> dilini kullanır. <b>Loss Aversion (Kayıp Kaçınması)</b> gereği hastalar kazançtan çok <b>zaman, rezerv, çift uçuş maliyeti ve belirsizlik kaybından</b> kaçınır.
            Bunu <b>Chris Voss'un "Nasıl / Ne" odaklı Calibrated Questions</b> tekniğiyle birleştirdiğimizde satış baskısı olmadan yüksek güven ve dönüşüm üretilir (ST-0625 etik sınırları içinde).
        </div>
    </div>
    """)

    with st.expander("📉 'Ne Kazanır?' Yerine 'GEN-ART'ta Tedavi Olmazsa Ne Kaybeder?' Matrisi", expanded=(channel == "customer_behavior")):
        st.dataframe(pd.DataFrame(LOSS_MATRIX), use_container_width=True, hide_index=True)

    st.markdown(f"#### 🎙️ {ch_label} İçin Chris Voss Calibrated Questions (Kalibre Sorular)")
    st.caption("Kural: Suçlayıcı 'Neden?' sorusu yerine kontrol hissini hastaya veren 'Nasıl...?' ve 'Ne...?' soruları kullanılır.")
    voss_rows = VOSS_QUESTIONS_BY_CHANNEL.get(channel, VOSS_QUESTIONS_BY_CHANNEL["customer_behavior"])
    st.dataframe(pd.DataFrame(voss_rows), use_container_width=True, hide_index=True)

    st.markdown("#### ⚡ Hazır Kayıp Çerçevesi + Calibrated Question Mesaj Oluşturucu")
    g1, g2 = st.columns([1.0, 1.5])
    with g1:
        sel_seg = st.selectbox(
            "Hasta / İçerik Segmenti",
            list(GENERATOR_PRESETS.keys()),
            key=f"{key_prefix}_seg",
        )
        tone = st.radio(
            "Kullanım Formatı",
            ["Kısa (Reklam / Video Hook)", "Orta (Blog Giriş / WhatsApp)"],
            horizontal=False,
            key=f"{key_prefix}_tone",
        )
    with g2:
        preset = GENERATOR_PRESETS[sel_seg]
        if "Kısa" in tone:
            composed = (
                f"[KAYIP KANCASI]\n{preset['loss']}\n\n"
                f"[CHRIS VOSS CALIBRATED QUESTION]\n{preset['voss']}\n\n"
                f"[ETİK CTA]\n{preset['cta']}"
            )
        else:
            composed = (
                f"Herkes size ne kazanacağınızı anlatır; peki doğru genetik değerlendirme yapılmadan ilerlediğinizde ne kaybedersiniz?\n\n"
                f"• Gerçek Maliyet: {preset['loss']}\n"
                f"• Kendinize Sorun (Calibrated Question): {preset['voss']}\n\n"
                f"👉 Sonraki Adım: {preset['cta']}"
            )
        st.code(composed, language=None)
