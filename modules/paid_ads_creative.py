"""
Module 10: Paid Media Strategy & Ad Creative Center (Reklam & Kreatif Strateji Merkezi)
Powered by installed marketing skills:
- ads & reklam-yonetimi (campaign structure, budget splits, kill/hold/scale decision rules)
- ad-creative & reklam-kreatifi (platform specs, RSA limits, awareness hooks, creative fatigue)
- paid-media-strategy (5-part falsifiable hypotheses, channel selection, bid progression, exclusions)
Tailored for GEN-ART International Patient Acquisition (ST-0625 compliance guardrails).
"""

import re
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from utils.loss_voss_framework import render_loss_and_voss_section
from utils.b2b_copy_framework import render_b2b_copy_framework_studio
from utils.ad_chatgpt_consultant import render_ad_chatgpt_consultant

FORBIDDEN_MEDICAL_TERMS = [
    "%100",
    "100%",
    "kesin başarı",
    "garanti",
    "mucize",
    "en ucuz",
    "kampanya indirimi",
    "şok fiyat",
    "guaranteed",
    "100% success",
    "miracle",
    "cheapest",
]

PLATFORM_SPECS = {
    "Google Ads (Search RSA)": {
        "headline_limit": 30,
        "desc_limit": 90,
        "intent": "Yüksek Niyetli Talep Yakalama (Aktif Arama)",
        "best_for": "PGT-A, Mikro-TESE, Ankara IVF araması yapan hazır hastalar",
    },
    "Meta (Instagram & Facebook)": {
        "headline_limit": 40,
        "desc_limit": 125,
        "intent": "Talep Yaratma & Görsel/Video Farkındalık",
        "best_for": "Doktor bilgilendirme Reels'leri, hasta yolculuğu & retargeting",
    },
    "TikTok / YouTube Shorts": {
        "headline_limit": 60,
        "desc_limit": 150,
        "intent": "Keşif & Kısa Video Etkileşimi",
        "best_for": "Kısa medikal mit-kırma videoları (Spark Ads / organik destekli)",
    },
    "LinkedIn (B2B Hekim & Klinik)": {
        "headline_limit": 70,
        "desc_limit": 150,
        "intent": "B2B Karar Verici & Referans Ağı",
        "best_for": "Yurtdışı kadın doğum uzmanları, genetik laboratuvar ortaklıkları",
    },
}

CREATIVE_TEMPLATES = {
    "PGT-A / PGT-M Üreme Genetiği": {
        "Türkçe": {
            "headlines": [
                "Ankara'da İleri PGT-A & PGT-M",
                "Embriyo Genetik Tarama Merkezi",
                "GEN-ART Üreme Genetiği Uzmanı",
                "Tek Gen Hastalıklarında PGT-M",
                "Online Uzman Ön Değerlendirme",
            ],
            "descriptions": [
                "T.C. Sağlık Bakanlığı ST-0625 yetkili merkezde NGS tabanlı PGT-A ve PGT-M protokolleri.",
                "Ankara'ya gelmeden önce online hekim konsültasyonu ile kişiye özel genetik planlama.",
                "Uluslararası hasta koordinatörleri eşliğinde şeffaf süreç ve çok dilli destek.",
            ],
            "hooks": [
                "Tekrarlayan tüp bebek denemelerinde gözden kaçan genetik faktör nedir?",
                "PGT-A ve PGT-M arasındaki farkı 30 saniyede netleştirelim.",
                "Yurtdışından Ankara'ya gelmeden önce hangi genetik testleri yaptırmalısınız?",
            ],
            "cta": "Ücretsiz Ön Bilgi & Online Hekim Görüşmesi Planlayın",
        },
        "İngilizce": {
            "headlines": [
                "Advanced PGT-A & PGT-M Ankara",
                "GEN-ART Reproductive Genetics",
                "NGS Embryo Screening in Turkey",
                "Online IVF Doctor Consultation",
                "ST-0625 Licensed IVF Center",
            ],
            "descriptions": [
                "Licensed international fertility & genetics center in Ankara with NGS-based PGT protocols.",
                "Start with an online physician consultation before planning your travel to Ankara.",
                "Multilingual patient coordinators guiding every step of your treatment journey.",
            ],
            "hooks": [
                "Why embryo genetic screening (PGT-A) changes the conversation after failed IVF cycles.",
                "Planning IVF abroad? Here is how to prepare your tests before flying to Ankara.",
                "PGT-A vs PGT-M: Which genetic protocol fits your clinical history?",
            ],
            "cta": "Request an Online Clinical Review with Our Specialists",
        },
        "Arapça": {
            "headlines": [
                "الفحص الجيني للأجنة في أنقرة",
                "مركز GEN-ART لأطفال الأنابيب",
                "استشارة طبية أونلاين قبل السفر",
                "تقنية PGT-A و PGT-M المتقدمة",
                "رعاية مرخصة للمرضى الدوليين",
            ],
            "descriptions": [
                "مركز مرخص للسياحة العلاجية في أنقرة (ST-0625) متخصص في الوراثة الإنجابية وأطفال الأنابيب.",
                "ابدأ باستشارة طبيب أونلاين باللغة العربية لتقييم حالتك قبل السفر إلى تركيا.",
                "فريق تنسيق دولي يرافقك خطوة بخطوة مع خطة علاجية واضحة وشفافة.",
            ],
            "hooks": [
                "ما هو الفحص الجيني للأجنة PGT-A ومتى ينصح به الأطباء بعد تكرار فشل الحقن المجهري؟",
                "كيف تجهز فحوصاتك من بلدك قبل السفر إلى أنقرة لبدء العلاج؟",
                "الفرق بين PGT-A و PGT-M بشرح طبي مبسط في 30 ثانية.",
            ],
            "cta": "احجز استشارة أولية أونلاين مع فريقنا الطبي بالعربية",
        },
        "Rusça": {
            "headlines": [
                "ПГТ-А и ПГТ-М в Анкаре",
                "Центр репродуктивной генетики",
                "Онлайн-консультация врача ЭКО",
                "Лицензированный центр ST-0625",
                "ЭКО с генетикой в Турции",
            ],
            "descriptions": [
                "Лицензированный центр ЭКО и генетики в Анкаре: протоколы NGS PGT-A и PGT-M.",
                "Пройдите онлайн-оценку у врача до поездки в Турцию с поддержкой на русском языке.",
                "Прозрачный план лечения и сопровождение координатора на каждом этапе.",
            ],
            "hooks": [
                "Почему после неудачных попыток ЭКО врачи обращают внимание на ПГТ-А?",
                "Какие анализы можно сдать дома до прилета в Анкару?",
                "ПГТ-А и ПГТ-М: в чем разница и кому показано генетическое тестирование?",
            ],
            "cta": "Запишитесь на онлайн-консультацию с русскоязычным координатором",
        },
    },
    "Tekrarlayan IVF Başarısızlığı": {
        "Türkçe": {
            "headlines": [
                "Tekrarlayan IVF Başarısızlığı",
                "İkinci Görüş: GEN-ART Ankara",
                "Kişiye Özel IVF & Genetik Plan",
                "Online Uzman Dosya İncelemesi",
                "ST-0625 Yetkili Tüp Bebek",
            ],
            "descriptions": [
                "Önceki denemelerinizi detaylı inceleyerek embriyo, genetik ve rahim odaklı yeni planlama.",
                "Ankara'da akademik deneyim ve ileri embriyoloji laboratuvarı ile bilimsel yaklaşım.",
                "Yurtdışından mevcut raporlarınızı iletin, hekim ön değerlendirmesi alın.",
            ],
            "hooks": [
                "2 veya daha fazla başarısız IVF denemesinden sonra aynı protokolü tekrarlamak neden yetersiz kalabilir?",
                "Önceki tüp bebek raporlarınızda doktorların ilk baktığı 3 kritik veri.",
                "Başarısız denemeler sonrası ikinci görüş alırken sormanız gereken 4 soru.",
            ],
            "cta": "Raporlarınızı İletin, Uzman İkinci Görüşü Alın",
        },
        "İngilizce": {
            "headlines": [
                "Repeated IVF Failure Review",
                "Second Opinion: GEN-ART Ankara",
                "Personalized IVF & Genetics",
                "Online Medical File Assessment",
                "Advanced Embryology in Turkey",
            ],
            "descriptions": [
                "Comprehensive review of prior IVF cycles focusing on embryo genetics and clinical protocols.",
                "Share your previous reports online for a specialist evaluation before traveling.",
                "ST-0625 accredited center in Ankara with multilingual international patient care.",
            ],
            "hooks": [
                "Had 2+ unsuccessful IVF cycles? Why repeating the same protocol may not be the answer.",
                "3 clinical details fertility specialists check first in prior IVF lab reports.",
                "How a genetics-first second opinion reshapes your next treatment plan.",
            ],
            "cta": "Submit Your Medical History for an Online Second Opinion",
        },
    },
    "Şiddetli Erkek Kısırlığı (Mikro-TESE)": {
        "Türkçe": {
            "headlines": [
                "Mikro-TESE & Erkek Kısırlığı",
                "Azospermi için İleri Protokol",
                "GEN-ART Üroloji & Embriyoloji",
                "Ankara'da Mikroskopik TESE",
                "Gizlilik Odaklı Online Görüşme",
            ],
            "descriptions": [
                "Azospermi ve şiddetli erkek faktöründe mikroskopik TESE ve ileri embriyoloji eşgüdümü.",
                "Yurtdışından gelmeden önce hormon ve genetik testlerinizi online değerlendirelim.",
                "KVKK uyumlu, gizlilik odaklı uluslararası hasta koordinasyonu.",
            ],
            "hooks": [
                "Azospermi tanısı sonrası Mikro-TESE öncesinde mutlaka kontrol edilmesi gereken genetik testler.",
                "Mikro-TESE ile standart TESE arasındaki fark nedir?",
                "Erkek faktöründe laboratuvar deneyimi neden kritik rol oynar?",
            ],
            "cta": "Gizli Online Ön Değerlendirme Başlatın",
        },
        "İngilizce": {
            "headlines": [
                "Micro-TESE & Male Infertility",
                "Azoospermia Care in Ankara",
                "GEN-ART Urology & IVF Lab",
                "Online Male Fertility Review",
                "Confidential Specialist Care",
            ],
            "descriptions": [
                "Coordinated Micro-TESE and advanced embryology protocols for severe male factor cases.",
                "Send your hormone and genetic panels for an online pre-travel medical assessment.",
                "Confidential, multilingual patient coordination in Ankara (ST-0625 licensed).",
            ],
            "hooks": [
                "Diagnosed with azoospermia? Key genetic tests to check before Micro-TESE.",
                "Micro-TESE vs conventional TESE: what patients should know.",
                "Why synchronized urology and embryology lab timing matters.",
            ],
            "cta": "Book a Confidential Online Specialist Consultation",
        },
    },
    "Standart IVF & Ankara Avantajı": {
        "Türkçe": {
            "headlines": [
                "Ankara'da Uluslararası IVF",
                "GEN-ART Tüp Bebek Merkezi",
                "15-17 Günde Planlı Tedavi",
                "Online Hekim Ön Görüşmesi",
                "ST-0625 Yetkili Sağlık Merkezi",
            ],
            "descriptions": [
                "Esenboğa Havalimanı'na kolay ulaşım, sakin şehir ve akademik klinik kalite ile Ankara'da IVF.",
                "Tedavi öncesi testlerinizi ülkenizde tamamlayın, Ankara'da kalış sürenizi optimize edin.",
                "Çok dilli koordinatör desteğiyle şeffaf tedavi ve seyahat planlaması.",
            ],
            "hooks": [
                "Yurtdışından tüp bebek için neden kalabalık yerine Ankara'yı tercih eden çiftler artıyor?",
                "Ülkenizden çıkmadan ilk aşamayı tamamlayıp Ankara'da kaç gün kalmanız gerekir?",
                "Uluslararası hasta olarak klinik seçerken kontrol etmeniz gereken 3 resmi belge.",
            ],
            "cta": "Kişisel Tedavi & Seyahat Takviminizi Öğrenin",
        },
        "İngilizce": {
            "headlines": [
                "International IVF in Ankara",
                "GEN-ART Fertility & Genetics",
                "Structured 15-17 Day IVF Plan",
                "Pre-Travel Online Consultation",
                "ST-0625 Accredited Center",
            ],
            "descriptions": [
                "Calm clinical environment in Ankara with direct international care and transparent scheduling.",
                "Complete initial diagnostics at home to optimize your stay in Turkey.",
                "Dedicated multilingual coordinators from first inquiry to post-transfer follow-up.",
            ],
            "hooks": [
                "Why international patients are choosing Ankara for calm, academic-grade IVF care.",
                "How many days do you actually need to stay in Ankara for an IVF cycle?",
                "3 official credentials to verify before choosing a fertility clinic abroad.",
            ],
            "cta": "Get Your Personalized Pre-Travel IVF Timeline",
        },
    },
}


def _render_html(html_str: str) -> None:
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def _check_medical_compliance(text: str) -> list:
    lowered = text.lower()
    return [term for term in FORBIDDEN_MEDICAL_TERMS if term in lowered]


def render_paid_ads_creative(filtered_leads=None, filtered_spend=None):
    _render_html("""
    <div style="margin-bottom: 14px;">
        <h2 style="color: #FFFFFF; font-size: 20px; font-weight: 700; margin: 0;">
            📣 Reklam Stratejisi, Medya Planlama & Kreatif Stüdyosu
        </h2>
        <div style="font-size: 13px; color: #94A3B8; margin-top: 4px;">
            <b>ads</b>, <b>ad-creative</b>, <b>reklam-yonetimi</b>, <b>reklam-kreatifi</b> ve <b>paid-media-strategy</b> skilleriyle yapılandırılmış performans reklamı komuta merkezi (ST-0625 Mevzuat Uyumlu)
        </div>
    </div>
    """)

    sub_strat, sub_creative, sub_b2b_fw, sub_chatgpt, sub_audit, sub_skills = st.tabs([
        "🎯 Medya Stratejisi, Hipotez & Bütçe",
        "✍️ Reklam Kreatifi & Metin Stüdyosu",
        "🏆 AIDA+PAS+BAB+4Ps (B2B MedTech Studio)",
        "💬 ChatGPT Reklam Sohbeti & Yorumlayıcı",
        "🩺 Kampanya Karar Motoru (KILL / HOLD / SCALE)",
        "📚 Aktif Reklam Skilleri & Mevzuat",
    ])

    with sub_b2b_fw:
        render_b2b_copy_framework_studio()

    # ------------------------------------------------------------------
    # SUB-TAB 1: Paid Media Strategy, 5-Part Hypothesis & Budget Split
    # ------------------------------------------------------------------
    with sub_strat:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>🧪 5 Parçalı Yanlışlanabilir Reklam Hipotezi & Bütçe Dağılımı</span>
                <span class="tag">paid-media-strategy + ads</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Ücretli medyada bütçe israfını önlemek için her harcama kararı <b>5 zorunlu parçadan</b> oluşmalıdır:
                <b>Hedef Kitle</b>, <b>Teklif/Mesaj</b>, <b>Kanal</b>, <b>Ana Metrik & Büyüklük</b> ve <b>Önceden Belirlenmiş Durdurma/Ölçekleme Kuralı</b>.
            </div>
        </div>
        """)

        c1, c2 = st.columns([1.05, 1.15])
        with c1:
            st.markdown("#### 1. Kampanya & Bütçe Parametreleri")
            target_market = st.selectbox(
                "Hedef Ülke / Pazar",
                [
                    "Irak (Arapça / Kürtçe)",
                    "Azerbaycan (Türkçe / Rusça)",
                    "Almanya & Avrupa Diasporası (Türkçe / Almanca)",
                    "İngiltere & İrlanda (İngilizce)",
                    "Kazakistan & Özbekistan (Rusça)",
                    "Suudi Arabistan & Körfez (Arapça)",
                ],
                key="ads_target_market",
            )
            phase = st.radio(
                "Kampanya Fazı (Bütçe Bölünmesi)",
                [
                    "Test Fazı (70% Kanıtlanmış / 30% Yeni Test)",
                    "Ölçekleme Fazı (80% Kazananlar / 20% Kreatif Testi)",
                ],
                horizontal=False,
                key="ads_phase",
            )
            monthly_budget = st.slider(
                "Aylık Reklam Bütçesi (€)",
                min_value=1500,
                max_value=50000,
                value=10000,
                step=500,
                key="ads_monthly_budget",
            )
            primary_channel = st.selectbox(
                "Birincil Kanal (%60-65 ağırlık)",
                [
                    "Google Search Ads (Yüksek Niyet)",
                    "Meta Ads (Instagram & Facebook Reels/Lead)",
                    "YouTube / TikTok Video Keşif",
                    "LinkedIn (B2B Hekim & Klinik Ağı)",
                ],
                key="ads_primary_channel",
            )
            target_cac = st.number_input(
                "Hedef Hasta Başına Maliyet — Target CAC (€)",
                min_value=150,
                max_value=2500,
                value=650,
                step=50,
                key="ads_target_cac",
            )
            kill_cac = int(target_cac * 1.35)
            st.caption(
                f"📌 Otomatik Ön-Taahhüt (Pre-Commit) Kuralı: CAC **€{target_cac}** altındaysa ölçekle (maks +%20 / 3-5 gün); **€{kill_cac}** üzerine çıkarsa durdur/revize et."
            )

        with c2:
            st.markdown("#### 2. Önerilen Bütçe Dağılımı & Tahmini Huni Çıktısı")
            is_test = "Test Fazı" in phase
            proven_pct = 0.70 if is_test else 0.80
            test_pct = 1.0 - proven_pct

            primary_share = 0.62
            retargeting_share = 0.18
            secondary_share = 0.20

            alloc_df = pd.DataFrame(
                [
                    {
                        "Katman": f"Birincil Kanal ({primary_channel.split(' (')[0]})",
                        "Bütçe (€)": round(monthly_budget * primary_share),
                        "Pay (%)": int(primary_share * 100),
                        "Amaç": "Prospecting — Ana Talep Yakalama",
                    },
                    {
                        "Katman": "İkincil Kanal & Yeni Kreatif Testi",
                        "Bütçe (€)": round(monthly_budget * secondary_share),
                        "Pay (%)": int(secondary_share * 100),
                        "Amaç": "Yeni Açı / Format Testi (Lifetime Bütçe)",
                    },
                    {
                        "Katman": "Retargeting (Mevcut Hasta Hariç Tutmalı)",
                        "Bütçe (€)": round(monthly_budget * retargeting_share),
                        "Pay (%)": int(retargeting_share * 100),
                        "Amaç": "Formu Yarım Bırakan & Video İzleyenler",
                    },
                ]
            )

            fig_alloc = px.pie(
                alloc_df,
                names="Katman",
                values="Bütçe (€)",
                hole=0.52,
                color_discrete_sequence=["#00F0FF", "#F5821F", "#38BDF8"],
            )
            fig_alloc.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#F8FAFC"),
                margin=dict(t=10, b=10, l=10, r=10),
                height=240,
            )
            st.plotly_chart(fig_alloc, use_container_width=True)

            # Funnel projection
            avg_cpl = 18.0 if "Meta" in primary_channel else 26.0
            est_leads = int(monthly_budget / avg_cpl)
            est_consults = max(1, int(est_leads * 0.24))
            est_treatments = max(1, int(est_consults * 0.28))
            est_cac = round(monthly_budget / est_treatments)
            est_rev = est_treatments * 4200
            est_roas = round(est_rev / monthly_budget, 2)

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Tahmini Başvuru", f"{est_leads}")
            k2.metric("Online Konsültasyon", f"{est_consults}")
            k3.metric("Tedavi Başlangıcı", f"{est_treatments}")
            k4.metric("Tahmini CAC / ROAS", f"€{est_cac} • {est_roas}x")

            st.dataframe(alloc_df, use_container_width=True, hide_index=True)

        st.markdown("#### 3. Otomatik 5 Parçalı Harcama Hipotezi (Kopyalanabilir)")
        offer_text = "Ücretsiz Online Hekim Ön Değerlendirmesi & Kişiye Özel Genetik/IVF Planı"
        hypothesis_text = (
            f"[HİPOTEZ] {target_market} pazarındaki yüksek niyetli uluslararası çiftler, "
            f"'{primary_channel}' üzerinden sunulan '{offer_text}' teklifine yönlendirildiğinde "
            f"aylık €{monthly_budget:,} bütçe ({int(proven_pct*100)}% ana / {int(test_pct*100)}% test) ile "
            f"yaklaşık {est_leads} başvuru ve {est_treatments} tedavi başlangıcı (CAC ≤ €{target_cac}) üretir. "
            f"ÖN-TAAHHÜT: 30+ dönüşüm birikene kadar Maximize Conversions ile veri toplanır; "
            f"CAC ≤ €{target_cac} ise 3-5 günde bir en fazla +%20 ölçeklenir, CAC > €{kill_cac} olursa kampanya durdurulur."
        )
        st.code(hypothesis_text, language=None)

        st.markdown("#### 4. Kitle Mimarisi & Teklif Stratejisi Kuralları")
        arch_df = pd.DataFrame(
            [
                {
                    "Katman": "Prospecting (Yeni Talep)",
                    "Hedefleme": "Yüksek LTV hasta listelerinden Lookalike + Yüksek niyetli arama (PGT-A, Mikro-TESE, IVF Ankara)",
                    "Teklif Stratejisi": "0-30 dönüşüm: Maximize Conversions → 30+ dönüşüm: Target CPA (tCPA)",
                    "Kaçınılması Gereken": "Çok dar kitle seçimi (algoritmayı boğar), erken tCPA geçişi",
                },
                {
                    "Katman": "Retargeting (Geri Kazanım)",
                    "Hedefleme": "Son 30 gün web ziyaretçileri, video %50+ izleyenler, WhatsApp başlatıp randevu almayanlar",
                    "Teklif Stratejisi": "Frekans sınırı (haftalık ≤ 3) + Sosyal kanıt & doktor güven videoları",
                    "Kaçınılması Gereken": "Aşırı agresif teklifle organik dönecek hastayı pahalıya satın almak",
                },
                {
                    "Katman": "Exclusion (Hariç Tutma)",
                    "Hedefleme": "Tedavisi başlamış mevcut hastalar, son 90 günde randevu kesinleştirenler, iş/staj arayanlar",
                    "Teklif Stratejisi": "Tüm prospecting ve retargeting setlerinden zorunlu hariç tutma",
                    "Kaçınılması Gereken": "Mevcut hastaya reklam göstererek bütçe yakmak ve kreatif yorgunluğu üretmek",
                },
            ]
        )
        st.dataframe(arch_df, use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # SUB-TAB 2: Ad Creative & Copy Studio
    # ------------------------------------------------------------------
    with sub_creative:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>✍️ Çok Kanallı Reklam Kreatifi & Mevzuat Doğrulama Stüdyosu</span>
                <span class="tag">ad-creative + reklam-kreatifi</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Platform karakter limitlerini (Google RSA <b>30/90</b>, Meta <b>40/125</b>) ve T.C. Sağlık Bakanlığı <b>ST-0625</b> tanıtım kurallarını otomatik kontrol ederek yüksek dönüşümlü reklam setleri oluşturun.
            </div>
        </div>
        """)

        cr1, cr2, cr3 = st.columns(3)
        sel_platform = cr1.selectbox(
            "Reklam Platformu", list(PLATFORM_SPECS.keys()), key="cr_platform"
        )
        sel_segment = cr2.selectbox(
            "Medikal Segment", list(CREATIVE_TEMPLATES.keys()), key="cr_segment"
        )
        avail_langs = list(CREATIVE_TEMPLATES[sel_segment].keys())
        sel_lang = cr3.selectbox("Hedef Dil", avail_langs, key="cr_lang")

        spec = PLATFORM_SPECS[sel_platform]
        tpl = CREATIVE_TEMPLATES[sel_segment][sel_lang]

        st.info(
            f"**{sel_platform}** • Amaç: {spec['intent']} • En İyi Kullanım: {spec['best_for']} • Limitler: Başlık ≤ **{spec['headline_limit']}** krk | Açıklama ≤ **{spec['desc_limit']}** krk"
        )

        col_h, col_d = st.columns(2)
        with col_h:
            st.markdown("#### 📌 Başlık Varyasyonları (Karakter Limiti Kontrollü)")
            h_rows = []
            for h in tpl["headlines"]:
                length = len(h)
                ok = "✅ Uygun" if length <= spec["headline_limit"] else f"⚠️ +{length - spec['headline_limit']} krk"
                h_rows.append({"Başlık": h, "Karakter": f"{length}/{spec['headline_limit']}", "Durum": ok})
            st.dataframe(pd.DataFrame(h_rows), use_container_width=True, hide_index=True)

        with col_d:
            st.markdown("#### 📝 Açıklama / Ana Metin Varyasyonları")
            d_rows = []
            for d in tpl["descriptions"]:
                length = len(d)
                ok = "✅ Uygun" if length <= spec["desc_limit"] else f"⚠️ +{length - spec['desc_limit']} krk"
                d_rows.append({"Açıklama": d, "Karakter": f"{length}/{spec['desc_limit']}", "Durum": ok})
            st.dataframe(pd.DataFrame(d_rows), use_container_width=True, hide_index=True)

        st.markdown("#### 🎣 Video & Sosyal Medya Açılış Kancaları (İlk 3 Saniye Hooks)")
        for idx, hook in enumerate(tpl["hooks"], start=1):
            st.code(f"Hook {idx}: {hook}", language=None)
        st.markdown(f"**Önerilen CTA:** `{tpl['cta']}`")

        st.markdown("---")
        st.markdown("#### 🛡️ Kendi Reklam Metninizi Test Edin (Limit + Sağlık Mevzuatı Kontrolü)")
        custom_headline = st.text_input(
            "Test Başlığı",
            value=tpl["headlines"][0],
            key="custom_ad_headline",
        )
        custom_body = st.text_area(
            "Test Açıklama / Reklam Metni",
            value=tpl["descriptions"][0],
            height=90,
            key="custom_ad_body",
        )

        chk_c1, chk_c2, chk_c3 = st.columns(3)
        h_len = len(custom_headline)
        b_len = len(custom_body)
        violations = _check_medical_compliance(f"{custom_headline} {custom_body}")

        chk_c1.metric(
            "Başlık Limiti",
            f"{h_len} / {spec['headline_limit']}",
            delta="Uygun" if h_len <= spec["headline_limit"] else "Sınırı Aştı",
            delta_color="normal" if h_len <= spec["headline_limit"] else "inverse",
        )
        chk_c2.metric(
            "Açıklama Limiti",
            f"{b_len} / {spec['desc_limit']}",
            delta="Uygun" if b_len <= spec["desc_limit"] else "Sınırı Aştı",
            delta_color="normal" if b_len <= spec["desc_limit"] else "inverse",
        )
        chk_c3.metric(
            "ST-0625 Mevzuat",
            "Temiz ✅" if not violations else f"{len(violations)} Risk ⚠️",
            delta="Onaya Hazır" if not violations else ", ".join(violations),
            delta_color="normal" if not violations else "inverse",
        )
        if violations:
            st.error(
                f"Mevzuat Uyarısı (12 Kasım 2025 Tanıtım Yönetmeliği): Reklam metninde yasaklı/riskli ifade tespit edildi → **{', '.join(violations)}**. Başarı garantisi veya indirim vurgusu yerine bilgilendirici, bilimsel ve hekim onaylı ifadeler kullanın."
            )

        export_df = pd.DataFrame(
            {
                "Platform": [sel_platform] * len(tpl["headlines"]),
                "Segment": [sel_segment] * len(tpl["headlines"]),
                "Dil": [sel_lang] * len(tpl["headlines"]),
                "Baslik": tpl["headlines"],
                "CTA": [tpl["cta"]] * len(tpl["headlines"]),
            }
        )
        st.download_button(
            "📥 Reklam Setini CSV Olarak İndir",
            data=export_df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"genart_ad_creative_{sel_lang.lower()}.csv",
            mime="text/csv",
        )

        st.markdown("---")
        render_loss_and_voss_section(channel="ads", key_prefix="ads_lv")

    # ------------------------------------------------------------------
    # SUB-TAB 3: Interactive ChatGPT Ad Critique & Ideas Consultant
    # ------------------------------------------------------------------
    with sub_chatgpt:
        render_ad_chatgpt_consultant(key_prefix="m10_adgpt")

    # ------------------------------------------------------------------
    # SUB-TAB 4: Campaign Decision Engine (KILL / HOLD / SCALE)
    # ------------------------------------------------------------------
    with sub_audit:
        _render_html("""
        <div class="section-card">
            <div class="section-header">
                <span>🩺 Canlı Kampanya Karar & Sağlık Motoru (KILL / HOLD / SCALE)</span>
                <span class="tag">ads + reklam-yonetimi</span>
            </div>
            <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
                Aktif bir kampanyanın metriklerini girin; sistem <b>TCPL/CAC eşikleri</b>, <b>kreatif yorgunluğu (frekans & CTR)</b> ve <b>veri yeterliliği</b> kurallarına göre net karar (SCALE / HOLD / KILL) üretsin.
            </div>
        </div>
        """)

        a1, a2, a3 = st.columns(3)
        c_spend = a1.number_input("Toplam Harcama (€)", min_value=50.0, value=3200.0, step=100.0, key="aud_spend")
        c_leads = a2.number_input("Gelen Başvuru (Lead)", min_value=0, value=145, step=5, key="aud_leads")
        c_starts = a3.number_input("Tedavi Başlangıcı (Hasta)", min_value=0, value=6, step=1, key="aud_starts")

        b1, b2, b3 = st.columns(3)
        c_target_cac = b1.number_input("Hedef CAC (€)", min_value=100.0, value=650.0, step=50.0, key="aud_tcac")
        c_ctr = b2.number_input("Tıklama Oranı — CTR (%)", min_value=0.1, max_value=25.0, value=2.4, step=0.1, key="aud_ctr")
        c_freq = b3.number_input("Reklam Frekansı (Meta/Video)", min_value=1.0, max_value=15.0, value=2.6, step=0.2, key="aud_freq")

        actual_cpl = round(c_spend / c_leads, 1) if c_leads > 0 else 0.0
        actual_cac = round(c_spend / c_starts, 1) if c_starts > 0 else c_spend
        lead_to_start = round((c_starts / c_leads) * 100, 2) if c_leads > 0 else 0.0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Gerçekleşen CPL", f"€{actual_cpl}")
        m2.metric("Gerçekleşen CAC", f"€{actual_cac}" if c_starts > 0 else "0 Hasta")
        m3.metric("Lead → Tedavi Oranı", f"%{lead_to_start}")
        m4.metric("Frekans / CTR", f"{c_freq:.1f}x • %{c_ctr:.1f}")

        # Decision rules from ads & paid-media-strategy skills
        reasons = []
        if c_spend < c_target_cac * 1.5 and c_starts == 0:
            decision = "🟡 HOLD / VERİ TOPLA"
            st.warning(
                f"**Karar: {decision}** — Henüz istatistiksel karar için yeterli harcama (€{c_spend:.0f} < 1.5× Hedef CAC) birikmedi. Öğrenme fazını bozmadan takip edin."
            )
            reasons.append("En az 1.5x–2x hedef CAC harcanmadan kampanyayı erken kapatmayın.")
        elif c_starts > 0 and actual_cac <= c_target_cac and c_freq < 3.5 and c_ctr >= 1.5:
            decision = "🟢 SCALE (ÖLÇEKLE)"
            st.success(
                f"**Karar: {decision}** — Gerçekleşen CAC (€{actual_cac}) hedefin (€{c_target_cac:.0f}) altında ve kreatif yorgunluğu yok."
            )
            reasons.append("Bütçeyi tek seferde en fazla +%20 artırın (30%+ artış öğrenme fazını sıfırlar).")
            reasons.append("Bir sonraki artış için 3–5 gün algoritma stabilizasyonu bekleyin.")
            reasons.append("Kazanan kreatif açıdan 2–3 yeni varyasyon (farklı hook) üreterek yorgunluğu önceden engelleyin.")
        elif (c_starts == 0 and c_spend >= c_target_cac * 2) or (c_starts > 0 and actual_cac > c_target_cac * 1.35):
            decision = "🔴 KILL / DURDUR"
            st.error(
                f"**Karar: {decision}** — Harcama verimsiz (CAC €{actual_cac} > Durdurma Eşiği €{c_target_cac * 1.35:.0f}). Bütçeyi kazanan kampanyaya kaydırın."
            )
            reasons.append("Arama terimleri raporunu (Search Terms) inceleyip ilgisiz/ucuz aramaları negatif anahtar kelimeye ekleyin.")
            reasons.append("Açılış sayfası (Landing Page) + ilk 4 saat koordinatör yanıt süresini (SLA) kontrol edin.")
        else:
            decision = "🟡 HOLD / FIX (OPTİMİZE ET)"
            st.warning(
                f"**Karar: {decision}** — Kampanya sınırda çalışıyor; bütçe artırmadan önce kreatif ve hedefleme iyileştirmesi yapın."
            )
            if c_freq >= 3.5:
                reasons.append(f"Kreatif yorgunluğu tespit edildi (Frekans {c_freq:.1f}x ≥ 3.5x). Yeni hook ve görsel seti girin.")
            if c_ctr < 1.5:
                reasons.append(f"CTR düşük (%{c_ctr:.1f} < %1.5). İlk 3 saniye kancasını ve başlık teklifini yenileyin.")
            if lead_to_start < 4.0 and c_leads > 20:
                reasons.append("Başvuru kalitesi veya takip dönüşümü düşük: formda ön eleme sorusu (tedavi türü + seyahat zamanı) ekleyin.")

        st.markdown("#### 📋 Aksiyon & Denetim Kontrol Listesi")
        for r in reasons:
            st.markdown(f"- {r}")

        if filtered_spend is not None and not filtered_spend.empty:
            st.markdown("#### 📊 Mevcut GEN-ART Kanal Harcama Özeti (Aktif Filtre)")
            if "channel" in filtered_spend.columns and "spend_eur" in filtered_spend.columns:
                ch_sum = (
                    filtered_spend.groupby("channel", as_index=False)["spend_eur"]
                    .sum()
                    .sort_values("spend_eur", ascending=False)
                )
                fig_ch = px.bar(
                    ch_sum,
                    x="channel",
                    y="spend_eur",
                    text_auto=".0f",
                    color_discrete_sequence=["#00F0FF"],
                    labels={"channel": "Kanal", "spend_eur": "Harcama (€)"},
                )
                fig_ch.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#F8FAFC"),
                    height=260,
                    margin=dict(t=10, b=10, l=10, r=10),
                )
                st.plotly_chart(fig_ch, use_container_width=True)

    # ------------------------------------------------------------------
    # SUB-TAB 4: Installed Skills & Compliance Reference
    # ------------------------------------------------------------------
    with sub_skills:
        skills_df = pd.DataFrame(
            [
                {
                    "Skill": "ads",
                    "Kaynak": "coreyhaines31/marketingskills",
                    "Rolü": "Google, Meta & LinkedIn kampanya yapısı, bütçe dağılımı, TCPL/CAC karar kuralları",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "ad-creative",
                    "Kaynak": "coreyhaines31/marketingskills",
                    "Rolü": "Platform karakter limitleri (RSA 30/90), farkındalık odaklı hook ve kreatif iterasyon",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "reklam-yonetimi",
                    "Kaynak": "berkantshn/marketingskills-tr",
                    "Rolü": "Türkçe performans reklam yönetimi, kampanya denetimi ve optimizasyon çerçevesi",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "reklam-kreatifi",
                    "Kaynak": "berkantshn/marketingskills-tr",
                    "Rolü": "Türkçe reklam metni, başlık, açıklama ve kreatif test hipotezi üretimi",
                    "Durum": "✅ Kurulu",
                },
                {
                    "Skill": "paid-media-strategy",
                    "Kaynak": "rampstackco/claude-skills",
                    "Rolü": "5 parçalı yanlışlanabilir harcama hipotezi, kanal matrisi, teklif ve hariç tutma stratejisi",
                    "Durum": "✅ Kurulu",
                },
            ]
        )
        st.dataframe(skills_df, use_container_width=True, hide_index=True)

        st.markdown("""
        **🛡️ GEN-ART Sağlık Turizmi Reklam İlkeleri (ST-0625):**
        - Başarı garantisi, %100 sonuç, indirim/kampanya fiyatı veya mucize iddiası içeren reklam metinleri otomatik olarak engellenir.
        - Tüm reklam metinleri yalnızca **yurtdışı hedef pazarlara** yönelik bilgilendirici içerik ve **hekim onaylı (Human-in-the-Loop)** süreçle yayına alınır.
        - KVKK Madde 6 gereği klinik hasta kayıtları ile reklam piksel/dönüşüm verileri izole edilir.
        """)
