"""
Shared Cross-Channel Behavioral Framework for GEN-ART Ankara & Mikrogen Genetics Center:
1. High-Impact Loss Framing ("GEN-ART'ta Tedavi Olmazsa Hasta Gerçekte Ne Kaybeder?" / Cost of Inaction)
   Grounded in GEN-ART's real clinical, genetic, financial, logistical, and ethical differentiators.
2. Chris Voss Calibrated Questions ("Nasıl / Ne" tactical empathy questions)
Used across Customer Behavior (M11), Paid Ads (M10), Blog SEO (M4), Video Strategy (M4), and Dopamine Video (M12).
"""

import html
import pandas as pd
import streamlit as st


GENART_LOSS_PILLARS = [
    {
        "id": "L1",
        "severity": "🔴 KRİTİK GENETİK KAYIP",
        "severity_color": "#EF4444",
        "title": "1. Mikroskop Yanılgısı & Kromozomal Kayıp (Sağlıklı Görünen Ama Hatalı Embriyo)",
        "generic_gain": "Sağlıklı embriyolarınızı seçip transfer ediyoruz.",
        "what_patient_loses": (
            "Embriyolar mikroskop altında kusursuz görünebilir — örneğin <b>Down sendromlu bir embriyo da mikroskop altında son derece sağlıklı görünür</b>. "
            "PGT-A genetik taraması yapılmadan yalnızca morfolojiye göre transfer etmek; <b>tutunmama, kimyasal gebelik, düşük/kürtaj travması, boşa harcanan hormon ilaçları ve geri döndürülemeyen 6–12 ay yumurta rezervi kaybı</b> demektir."
        ),
        "genart_proof": (
            "<b>GEN-ART & Mikrogen Express PGT-A:</b> Kendi bünyemizdeki akredite genetik laboratuvarımızda tüm kromozomlar taranır ve genetik analiz sonuçlarınız <b>yalnızca 24 saat içinde</b> hazır olur. Zaman kaybetmeden yalnızca kromozomal olarak sağlıklı embriyo transfer edilir."
        ),
        "punchline": "Mikroskop embriyonun dışını gösterir, genetiğini değil — 24 saatte Express PGT-A olmadan her transfer körlemesine bir zaman riskidir.",
        "metric_badge": "24 Saat Sonuç vs. Kör Transfer"
    },
    {
        "id": "L2",
        "severity": "🟠 MALİ & SEYAHAT KAYBI",
        "severity_color": "#F5821F",
        "title": "2. Gereksiz Dondurma, 2. Uçuş & €3.000–€4.500+ Ek Maliyet Kaybı",
        "generic_gain": "Türkiye'de konforlu sağlık turizmi sunuyoruz.",
        "what_patient_loses": (
            "Biyopsi numunesini dış genetik laboratuvara kargolayan kliniklerde sonuç <b>3–4 hafta</b> sürer. "
            "Embriyolar zorunlu olarak dondurulur, hasta ülkesine eli boş döner ve aylar sonra 2. kez uçak bileti, otel ve çift iş izni yakar: "
            "<b>ekstra €3.000–€4.500 masraf, 2 ay belirsizlik ve dondurma-çözdürme stresi</b> kaybedilir."
        ),
        "genart_proof": (
            "<b>Aynı Binada Mikrogen Lab + 17 Gün Tek Seyahat:</b> 24 saatte Express PGT-A sayesinde tek seyahatte taze transfer (17 gün) veya 2 aşamalı protokolde <b>15 gün + 2 gün uzaktan takip</b> ile ikinci uçuş ve izin yükü ortadan kalkar."
        ),
        "punchline": "Dış laboratuvar beklerken 2 kez uçmak ve €3.000+ fazla ödemek zorunda değilsiniz — Mikrogen laboratuvarı kliniğimizin içinde.",
        "metric_badge": "€3.000–€4.500+ & 2 Ay Tasarruf"
    },
    {
        "id": "L3",
        "severity": "🔴 BİLİMSEL OTORİTE KAYBI",
        "severity_color": "#EF4444",
        "title": "3. 'Dışarıdan Test Satın Alan' Klinik vs. 30+ Yıllık Üreme Genetiği Otoritesi",
        "generic_gain": "Genetik test hizmeti de veriyoruz.",
        "what_patient_loses": (
            "Sıradan tüp bebek merkezlerinde genetik yalnızca dışarıdan alınan bir PDF rapordur; embriyolog ile tıbbi genetik uzmanı aynı masada oturmaz. "
            "<b>Mozaik embriyolar, translokasyonlar (PGT-SR), SMA/Talasemi (PGT-M) veya doku uyumlu kardeş (PGT-HLA)</b> vakalarında yanlış yorum yüzünden <b>sağlam olabilecek son embriyolar boşa elenebilir veya yanlış protokol tekrarlanır</b>."
        ),
        "genart_proof": (
            "<b>Prof. Dr. Volkan Baltacı & Mikrogen Genetik Ekibi:</b> Türkiye'de üreme genetiğinin öncü akademik liderliğiyle embriyoloji ve moleküler genetik aynı binada, asansör mesafesinde vaka konseyi olarak çalışır."
        ),
        "punchline": "Genetiği dışarıdan satın alan bir merkezde değil, genetiği bizzat kuran ve yöneten bir akademik merkezde embriyonuz güvende olur.",
        "metric_badge": "Embriyoloji + Mikrogen Aynı Çatıda"
    },
    {
        "id": "L4",
        "severity": "🔴 ZAMAN & REZERV KAYBI",
        "severity_color": "#EF4444",
        "title": "4. Aynı Başarısız Protokolü Tekrarlama & Yumurta Rezervi Tükenişi",
        "generic_gain": "Kişiye özel tedavi planı hazırlıyoruz.",
        "what_patient_loses": (
            "Özellikle 35+ yaş ve tekrarlayan IVF başarısızlığı olan hastalarda önceki denemelerin embriyolojik/genetik kök nedeni araştırılmadan yeni döngüye girmek; "
            "sadece para değil, <b>geri alınamayacak AMH/yumurta rezervi, yıpranan psikoloji ve çiftin ebeveynlik umudunun tükenmesi</b> demektir."
        ),
        "genart_proof": (
            "<b>Gelmeden Önce Zorunlu Ön Analiz (Karyotip MUST + Spermiogram MUST):</b> Dosyalarınız Ankara'ya uçmadan önce kıdemli hekim ve genetik ekibince incelenir; tıbbi uygunsuzluk iptalleri <b>%85 oranında</b> önlenir."
        ),
        "punchline": "Aynı protokolle 1 başarısız deneme daha yapmak 1 ay değil, yumurta rezervinizden 6–12 ay götürür.",
        "metric_badge": "6–12 Ay Biyolojik Zaman Koruması"
    },
    {
        "id": "L5",
        "severity": "🟠 HEKİM & MAHREMİYET KAYBI",
        "severity_color": "#F5821F",
        "title": "5. Fabrikasyon 'Her Kontrolde Farklı Doktor' Kaybı vs. Birebir Hekim Sürekliliği",
        "generic_gain": "Büyük ve modern bir hastane zinciriyiz.",
        "what_patient_loses": (
            "Günde yüzlerce hasta sirkülasyonu olan devasa zincirlerde (İstanbul dev hastaneleri) hasta bir dosya numarasına dönüşür: "
            "ilk görüşmede başka doktor, ultrasonda asistan, yumurta toplamada nöbetçi hekim... <b>Klinik hafıza kopar, hasta kendini sahipsiz hisseder ve mahremiyet kaybolur.</b>"
        ),
        "genart_proof": (
            "<b>Müstakil Butik GEN-ART Ankara Modeli:</b> İlk online video konsültasyondan yumurta toplama (OPU) ve embriyo transferine kadar <b>aynı kıdemli uzman hekim</b> (Dr. Ayla ve akademik ekip) sürecinizi birebir yönetir."
        ),
        "punchline": "Fabrikasyon koridorlarda her gün başka bir asistana hikayenizi baştan anlatmak yerine, tek kıdemli hekimle yürüyün.",
        "metric_badge": "%100 Birebir Kıdemli Hekim Takibi"
    },
    {
        "id": "L6",
        "severity": "🔴 ERKEK FAKTÖRÜ & BOŞA İLAÇ KAYBI",
        "severity_color": "#EF4444",
        "title": "6. Gözden Kaçan Erkek Faktörü (Sperm DNA / Azospermi) Yüzünden Boşa Harcanan Döngü",
        "generic_gain": "Erkek infertilitesinde destek veriyoruz.",
        "what_patient_loses": (
            "Birçok merkezde erkek eş yalnızca yüzeysel spermiogramla geçiştirilir; <b>Sperm DNA Hasarı (ROS), genetik faktörler veya eşzamanlı Mikro-TESE zamanlaması</b> atlandığında "
            "<b>kadın eş aylarca boşuna yüksek doz hormon iğnesi kullanır</b>, döllenme başarısız olur ve mahremiyet riske girer."
        ),
        "genart_proof": (
            "<b>Erkek Eş Spermiogram (MUST) + Eşzamanlı Mikro-TESE & İleri Androloji:</b> Üroloji, androloji ve embriyoloji aynı binada tam mahremiyetle (KVKK Madde 6) eşzamanlı çalışır."
        ),
        "punchline": "Erkek faktöründeki tek bir detayı atlamak, kadın eşin tüm hormon sürecini ve embriyolarını riske atar.",
        "metric_badge": "Eşzamanlı Mikro-TESE + Androloji"
    },
    {
        "id": "L7",
        "severity": "🟠 BÜTÇE & METROPOL STRESİ KAYBI",
        "severity_color": "#F5821F",
        "title": "7. %35–%80 Fazla Ödeme + İstanbul Trafiği & Kortizol Yorgunluğu Kaybı",
        "generic_gain": "Uygun fiyatlı ve konforlu tedavi sunuyoruz.",
        "what_patient_loses": (
            "ABD'de <b>$18.000–$28.000</b>, Avrupa/İngiltere'de <b>€9.000–€14.000</b> veya İstanbul'daki pahalı zincirlerde <b>€5.500–€7.500+</b> ödeyip "
            "günde 3 saat metropol trafiğinde ve genel hastane karmaşasında yıpranmak; hem <b>bütçenizi tüketir</b> hem de hassas transfer döneminde <b>stres hormonunu (kortizol)</b> yükseltir."
        ),
        "genart_proof": (
            "<b>Sakin Başkent Ankara + Şeffaf Bütçe:</b> Esenboğa'dan (ESB) 20 dk, %40 daha ekonomik otel, İstanbul zincirlerine göre <b>%35</b>, ABD/Avrupa'ya göre <b>%70–80 daha erişilebilir</b> akademik genetik tedavi."
        ),
        "punchline": "İstanbul trafiğinde ve genel hastane kalabalığında yıpranıp %35–80 fazla ödemek yerine, sakin Ankara'da akademik genetik kalitesine ulaşın.",
        "metric_badge": "%35–%80 Maliyet Avantajı + Sakin Ankara"
    },
    {
        "id": "L8",
        "severity": "🔴 ETİK, HUKUKİ & GÜVEN KAYBI",
        "severity_color": "#EF4444",
        "title": "8. Yetkisiz Aracı / Denetimsiz Yurtdışı Merkez Riski vs. Resmi ST-0625 Güvencesi",
        "generic_gain": "Güvenilir sağlık hizmeti sunuyoruz.",
        "what_patient_loses": (
            "Yetki belgesiz aracı acenteler veya sıkı denetlenmeyen yurtdışı (örn. regülasyonu zayıf donasyon odaklı) merkezlere başvuran çiftler; "
            "<b>embriyo kimlik güvenliği, biyolojik ebeveynlik hukuku, tıbbi veri gizliliği (KVKK)</b> ve tedavi sonrası resmi muhatap bulamama riskiyle karşı karşıya kalır."
        ),
        "genart_proof": (
            "<b>T.C. Sağlık Bakanlığı Yetkili Sağlık Turizmi Merkezi (ST-0625):</b> <b>1.382+ uluslararası klinik vaka</b> (54+ ülke), uluslararası akredite Mikrogen laboratuvarı, KVKK Madde 6 tam gizlilik ve çok dilli ilk 4 saat SLA."
        ),
        "punchline": "Hayatınızın en hassas kararını aracı komisyonculara değil, T.C. Sağlık Bakanlığı ST-0625 yetkili ve 1.382+ uluslararası vakalı akademik merkeze emanet edin.",
        "metric_badge": "ST-0625 Resmi Yetki • 54+ Ülke"
    }
]

# Backward-compatible flat DataFrame matrix built directly from the 8 flagship GEN-ART pillars
LOSS_MATRIX = [
    {
        "Kayıp Boyutu": p["title"],
        "Şiddet": p["severity"],
        "Herkesin Yazdığı (Sıradan Kazanç)": p["generic_gain"],
        "GEN-ART'ta Olmazsa Hasta Ne Kaybeder?": p["what_patient_loses"].replace("<b>", "").replace("</b>", ""),
        "GEN-ART Ankara & Mikrogen Çözümü": p["genart_proof"].replace("<b>", "").replace("</b>", ""),
        "1 Cümlelik Kanca (Hook)": p["punchline"],
    }
    for p in GENART_LOSS_PILLARS
]

VOSS_QUESTIONS_BY_CHANNEL = {
    "customer_behavior": [
        {
            "Soru (Chris Voss Calibrated Question)": "Mikroskop altında sağlıklı görünen ama kromozomal olarak taranmamış bir embriyoyu transfer etmek, önümüzdeki 1 yılınızı ve umudunuzu nasıl etkiler?",
            "Psikolojik Etki": "Mikroskop yanılgısı + 24 saat Express PGT-A ihtiyacını hastanın kendi zihninde netleştirir.",
            "Kullanım Yeri": "Online Konsültasyon / WhatsApp Ön Görüşme (Almanya & Avrupa)",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Önümüzdeki 6 ay içinde aynı belirsizlikle beklemeye devam ederseniz bu durum biyolojik zamanınızı ve yumurta rezervinizi nasıl etkiler?",
            "Psikolojik Etki": "Ertelemenin (hareketsizliğin) gerçek biyolojik maliyetini ortaya çıkarır.",
            "Kullanım Yeri": "WhatsApp / Hasta Araştırma Görüşmesi",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Önceki denemelerinizde sizi en çok yıpratan ve 'bir daha asla yaşamak istemiyorum' dediğiniz eksiklik neydi?",
            "Psikolojik Etki": "Taktik empati kurar; fabrikasyon ilgi eksikliği veya genetik belirsizlik travmasını görünür kılar.",
            "Kullanım Yeri": "İlk Ön Eleme Formu & Koordinatör Görüşmesi",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Sadece 15–17 günlük iş izninizi aşmadan, dış lab bekleyip 2 kez uçmak zorunda kalmadan bu süreci nasıl planlamak istersiniz?",
            "Psikolojik Etki": "24 saat Express PGT-A ve tek seyahat farkını baskı kurmadan onaylatır.",
            "Kullanım Yeri": "Almanya, İngiltere, ABD & Avustralya Segmenti",
        },
    ],
    "ads": [
        {
            "Soru (Chris Voss Calibrated Question)": "Down sendromlu bir embriyonun bile mikroskop altında kusursuz görünebildiğini bilerek, PGT-A olmadan yeni bir transfer yapmak planlarınızı nasıl etkiler?",
            "Psikolojik Etki": "Scroll-stopper bilimsel kayıp kancası; anında 24 saat Express PGT-A merakı üretir.",
            "Kullanım Yeri": "Meta / Instagram Reels Reklam İlk Cümlesi & Almanya Google Ads",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Dış genetik laboratuvar bekleyip Türkiye'ye 2 kez uçmak ve ekstra €3.000+ ödemek yerine, 24 saatte Express PGT-A ile tek seyahatte nasıl ilerlersiniz?",
            "Psikolojik Etki": "€3.000+ ek seyahat kaybını ve 24 saatlik hız avantajını tek cümlede kıyaslar.",
            "Kullanım Yeri": "Almanya / İngiltere / Azerbaycan / ABD Reklam Metni",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Mevcut raporlarınızda gözden kaçan tek bir genetik veya erkek faktörü detayı, yeni bir başarısız denemeye nasıl yol açabilir?",
            "Psikolojik Etki": "Tekrarlayan IVF ve Mikro-TESE segmentinde ücretsiz/online dosya ön değerlendirmesi tetikler.",
            "Kullanım Yeri": "Retargeting Reklam Metni & WhatsApp Click-to-Chat",
        },
    ],
    "blog": [
        {
            "Soru (Chris Voss Calibrated Question)": "Mikroskop altında 'A kalite' görünen bir embriyo neden kromozomal olarak sağlıklı olmayabilir — ve PGT-A yapılmadığında ne kaybedersiniz?",
            "Psikolojik Etki": "H1 başlık ve ilk paragrafta yüksek okunma süresi (dwell time) ve organik otorite sağlar.",
            "Kullanım Yeri": "PGT-A / Almanya / Tekrarlayan IVF Pillar Blog Başlığı",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Yurtdışında klinik seçerken embriyo biyopsisini dış laboratuvara kargolayan bir merkez size kaç hafta ve kaç bin Euro kaybettirir?",
            "Psikolojik Etki": "Mikrogen In-House 24 saat Express PGT-A farkını rakip ismi vermeden kanıtlar.",
            "Kullanım Yeri": "Blog Ara Başlığı (H2) & Karşılaştırma Tablosu",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Ankara'ya gelmeden önce hangi zorunlu ön testleri (Karyotip, Spermiogram) ülkenizde tamamlarsanız sürpriz iptal ve gün kaybını sıfırlarsınız?",
            "Psikolojik Etki": "Okuyucuyu doğrudan 'Ön Test Listesi / WhatsApp Dosya İnceleme' CTA'sına taşır.",
            "Kullanım Yeri": "Makale İçi & Sonuç Dönüşüm Kutusu (CTA)",
        },
    ],
    "video": [
        {
            "Soru (Chris Voss Calibrated Question)": "Embriyolar mikroskop altında kusursuz görünebilir — peki Down sendromlu bir embriyonun da mikroskopta sağlıklı göründüğünü bilerek PGT-A'sız ilerlemek size ne kaybettirir?",
            "Psikolojik Etki": "İlk 3 saniyede (Hook) izleyiciyi mıhlar; klasik 'Merhaba bugün...' girişini tamamen kırar.",
            "Kullanım Yeri": "Instagram Reels / TikTok / YouTube Shorts — 00:00–00:03 Hook",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Dış laboratuvar yüzünden 4 hafta bekleyip 2 kez uçmak ve €3.000+ fazla ödemek yerine, 24 saatte Express PGT-A ile tek seyahatte nasıl ilerleyebilirsiniz?",
            "Psikolojik Etki": "Hem mali/zaman kaybını hem Chris Voss 'Nasıl' sorusunu tek cümlede birleştirir.",
            "Kullanım Yeri": "Almanya / Avrupa / Azerbaycan / ABD Global Reels Açılışı",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Her kontrolde farklı bir doktora hikayenizi baştan anlatmak yerine, aynı kıdemli hekim ve kendi genetik laboratuvarıyla ilerlemek size nasıl bir güven verir?",
            "Psikolojik Etki": "İstanbul fabrikasyon zincirlerinden yorulan hastaların duygusal acısına dokunur.",
            "Kullanım Yeri": "Butik Ankara & Hekim Tanıtım Videosu (Orta / Kapanış)",
        },
        {
            "Soru (Chris Voss Calibrated Question)": "Mevcut raporlarınızı Prof. Dr. Volkan Baltacı ve genetik ekibine göstermeden yeni bir denemeye başlamak sizin için ne kadar mantıklı?",
            "Psikolojik Etki": "Yumuşak ama son derece güçlü bitiş CTA'sı; kaydetme, yorum ve WhatsApp DM dönüşümünü katlar.",
            "Kullanım Yeri": "Video Son 5 Saniye Kapanış & Sabitlenmiş Yorum",
        },
    ],
}

GENERATOR_PRESETS = {
    "🔬 24 Saat Express PGT-A & Mikroskop Yanılgısı (Almanya / Avrupa)": {
        "loss": "Embriyolar mikroskop altında son derece güzel görünebilir; ancak mikroskoplar genetik yapıyı göstermez (örneğin Down sendromlu bir embriyo da mikroskop altında kusursuz görünür). PGT-A olmadan ilerlemek kromozomal risk, düşük ve geri dönülmez 6–12 aylık zaman kaybı demektir.",
        "voss": "Mikroskop altında sağlıklı görünen ama kromozomal olarak taranmamış bir embriyoyu transfer etmek size ne kadar zaman ve umut kaybettirebilir — ve 24 saatte Express PGT-A sonucuyla nasıl emin olabilirsiniz?",
        "cta": "GEN-ART Express PGT-A (yalnızca 24 saatte sonuç) ile Ankara'da kişiye özel bilimsel yaklaşım için WhatsApp'tan ön değerlendirme alın. 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
    },
    "✈️ Dış Lab Beklemesi, 2. Uçuş & €3.000+ Kayıp (17 Gün Tek Seyahat)": {
        "loss": "Biyopsiyi dış genetik laboratuvara gönderen merkezlerde sonuç 3–4 hafta sürer; zorunlu dondurma ve 2. uçuş size ekstra €3.000–€4.500 seyahat maliyeti, çift iş izni ve aylarca belirsizlik kaybettirir.",
        "voss": "İki kez uçmak ve ekstra izin yakmak zorunda kalmadan, aynı binadaki Mikrogen genetik laboratuvarıyla 24 saatte sonuç alıp tek seyahatte nasıl ilerleyebilirsiniz?",
        "cta": "17 Günlük Express PGT-A (veya 2 aşamalı 15 gün + 2 gün uzaktan takip) takviminizi öğrenmek için online ön görüşme planlayın. 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
    },
    "🧬 Genetik Otorite & Tekrarlayan IVF Başarısızlığı (Prof. Dr. Volkan Baltacı / Mikrogen)": {
        "loss": "Genetiği sadece dışarıdan PDF raporu olarak alan merkezlerde önceki başarısızlıkların kök nedeni (mozaizm, translokasyon, tek gen) atlanır; aynı protokolü tekrarlamak size geri dönülmez yumurta rezervi ve umut kaybettirir.",
        "voss": "Mevcut raporlarınızı embriyoloji ve moleküler genetiğin aynı çatıda çalıştığı bir akademik ekibe göstermeden yeni bir denemeye başlamak planlarınızı nasıl etkiler?",
        "cta": "Raporlarınızı WhatsApp üzerinden iletin; Prof. Dr. Volkan Baltacı ve Mikrogen genetik ekibi dosya ön değerlendirmenizi yapsın (ST-0625). 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
    },
    "👩‍⚕️ Fabrikasyon Dev Zincirler vs. Butik Hekim Sürekliliği (Ankara)": {
        "loss": "Günde yüzlerce hasta gören kalabalık zincirlerde her kontrolde farklı bir asistanla karşılaşmak, 3 saat metropol trafiğinde yıpranmak ve %35–80 fazla ödemek hem psikolojinizi hem mahremiyetinizi tüketir.",
        "voss": "Her kontrolde farklı bir doktora hikayenizi baştan anlatmak yerine, ilk görüşmeden transfere kadar aynı kıdemli hekimle sakin Ankara'da ilerlemek sürecinizi nasıl değiştirir?",
        "cta": "Sadece üreme sağlığı ve genetiğe odaklanan butik merkezimizden 24 saat içinde online hekim görüşmesi alın. 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
    },
    "🧪 Şiddetli Erkek Faktörü & Boşa Harcanan Hormon Döngüsü (Mikro-TESE)": {
        "loss": "Sperm DNA hasarı (ROS) veya eşzamanlı Mikro-TESE zamanlaması atlandığında kadın eş aylarca boşuna yüksek doz hormon ilacı kullanır, döllenme başarısız olur ve mahremiyet kaygısı büyür.",
        "voss": "Üroloji ve embriyoloji ekibinin aynı çatı altında eşzamanlı çalıştığı bir merkezde hem mahremiyetinizi hem zamanınızı nasıl güvence altına almak istersiniz?",
        "cta": "KVKK Madde 6 tam gizlilik güvencesiyle (ilk 4 saat SLA) Spermiogram ve Mikro-TESE ön değerlendirmesi için bize yazın. 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
    },
    "🛡️ Yetkisiz Aracı / Denetimsiz Klinik Riski vs. Resmi ST-0625 Güvencesi": {
        "loss": "Resmi sağlık turizmi yetkisi olmayan aracılar veya denetimsiz yurtdışı kliniklerde embriyo kimlik güvenliği, biyolojik ebeveynlik hukuku ve tıbbi veri mahremiyeti ciddi risk altına girer.",
        "voss": "Hayatınızın en kritik sağlık kararında T.C. Sağlık Bakanlığı ST-0625 yetkisi ve 54+ ülkeden 1.382+ vaka güvencesi olmadan ilerlemek size ne kadar güvenli hissettirir?",
        "cta": "ST-0625 yetkili GEN-ART Ankara & Mikrogen Genetik Merkezi ile şeffaf, resmi ve bilimsel sürecinizi başlatın. 'GEN-ART — Bilimin ışığında, geleceğe umutla.'",
    },
}


def _render_html(html_str: str) -> None:
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def render_loss_and_voss_section(channel: str = "customer_behavior", key_prefix: str = "lv") -> None:
    """
    Renders the high-impact GEN-ART Loss Framing ('GEN-ART'ta Tedavi Olmazsa Hasta Gerçekte Ne Kaybeder?')
    as 8 always-visible visual contrast cards + KPI cost-of-inaction strip + Chris Voss Calibrated Questions
    + Copy-Ready Message Composer.
    """
    channel_titles = {
        "customer_behavior": "Müşteri Davranışı & Konsültasyon",
        "ads": "Reklam Metni & Kreatif (Google / Meta / WhatsApp)",
        "blog": "Blog & SEO İçerikleri (H1 / H2 / CTA)",
        "video": "Video Hook, Senaryo & Kapanış (Reels / YouTube / TikTok)",
    }
    ch_label = channel_titles.get(channel, "Çok Kanallı İletişim")

    # 1. Strong Executive Hero Banner + 4 Hard-Hitting Cost-of-Inaction Counters
    _render_html(f"""
    <div style="background: linear-gradient(135deg, rgba(69, 10, 10, 0.52), rgba(14, 47, 59, 0.94)); border: 2px solid #F5821F; box-shadow: 0 6px 26px rgba(245, 130, 31, 0.22); border-radius: 14px; padding: 18px 20px; margin-top: 14px; margin-bottom: 14px;">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px;">
            <div>
                <div style="font-size: 17px; font-weight: 800; color: #FFFFFF;">
                    🚨 GEN-ART Ankara'da Tedavi Olmazsa Hasta Gerçekte NE KAYBEDER? (8 Güçlü Kayıp Noktası)
                </div>
                <div style="font-size: 12.5px; color: #E2E8F0; margin-top: 4px; line-height: 1.55;">
                    Rakiplerin tamamı aynı sıradan kazanç cümlelerini (<i>"yüksek başarı, konforlu tedavi"</i>) tekrarlar. Davranışsal iktisat (<b>Loss Aversion</b>) gereği hastalar kazançtan <b>2 kat daha güçlü</b> şekilde <b>kayıptan kaçınır</b>. Aşağıdaki 8 madde, doğrudan <b>GEN-ART &amp; Mikrogen'in rakiplerde olmayan gerçek klinik üstünlüklerinin</b> kayıp diliyle karşılığıdır.
                </div>
            </div>
            <span style="background: rgba(245, 130, 31, 0.25); border: 1px solid #F5821F; color: #FFA34D; font-size: 11px; padding: 5px 11px; border-radius: 7px; font-weight: 800;">
                {html.escape(ch_label)} • ST-0625 Uyumlu
            </span>
        </div>

        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 10px;">
            <div style="background: rgba(127, 29, 29, 0.38); border: 1px solid rgba(248, 113, 113, 0.5); border-radius: 9px; padding: 10px 12px;">
                <div style="font-size: 10.5px; color: #FCA5A5; font-weight: 800; text-transform: uppercase;">🔬 Mikroskop Yanılgısı</div>
                <div style="font-size: 17px; font-weight: 900; color: #FFFFFF; margin-top: 2px;">24 Saat vs. 4 Hafta</div>
                <div style="font-size: 11px; color: #FEE2E2;">PGT-A'sız kromozomal risk &amp; dış lab beklemesi</div>
            </div>
            <div style="background: rgba(127, 29, 29, 0.38); border: 1px solid rgba(248, 113, 113, 0.5); border-radius: 9px; padding: 10px 12px;">
                <div style="font-size: 10.5px; color: #FCA5A5; font-weight: 800; text-transform: uppercase;">⏳ Biyolojik Zaman Kaybı</div>
                <div style="font-size: 17px; font-weight: 900; color: #FFFFFF; margin-top: 2px;">6 – 12 Ay Rezerv</div>
                <div style="font-size: 11px; color: #FEE2E2;">Genetik kök neden bakılmadan her başarısız deneme</div>
            </div>
            <div style="background: rgba(154, 52, 18, 0.38); border: 1px solid rgba(251, 146, 60, 0.5); border-radius: 9px; padding: 10px 12px;">
                <div style="font-size: 10.5px; color: #FDBA74; font-weight: 800; text-transform: uppercase;">✈️ Çift Seyahat Kaybı</div>
                <div style="font-size: 17px; font-weight: 900; color: #FFFFFF; margin-top: 2px;">€3.000 – €4.500+</div>
                <div style="font-size: 11px; color: #FFEDD5;">Zorunlu dondurma, 2. uçuş, otel &amp; çift iş izni</div>
            </div>
            <div style="background: rgba(154, 52, 18, 0.38); border: 1px solid rgba(251, 146, 60, 0.5); border-radius: 9px; padding: 10px 12px;">
                <div style="font-size: 10.5px; color: #FDBA74; font-weight: 800; text-transform: uppercase;">💸 Fiyat &amp; Zincir Kaybı</div>
                <div style="font-size: 17px; font-weight: 900; color: #FFFFFF; margin-top: 2px;">%35 – %80 Fazla</div>
                <div style="font-size: 11px; color: #FFEDD5;">İstanbul zincirleri &amp; ABD/AB maliyeti + asistan takibi</div>
            </div>
        </div>
    </div>
    """)

    # 2. Always-Visible 8 High-Impact Loss vs. GEN-ART Proof Cards (2x4 Grid)
    for row_start in range(0, len(GENART_LOSS_PILLARS), 2):
        c_left, c_right = st.columns(2)
        pair = GENART_LOSS_PILLARS[row_start:row_start + 2]
        for col, pillar in zip([c_left, c_right], pair):
            with col:
                _render_html(f"""
                <div style="background: rgba(9, 34, 43, 0.92); border: 1px solid rgba(248, 113, 113, 0.38); border-top: 3px solid {pillar['severity_color']}; border-radius: 11px; padding: 14px 15px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; gap: 6px; flex-wrap: wrap; margin-bottom: 6px;">
                        <span style="font-size: 10.5px; font-weight: 800; color: {pillar['severity_color']}; letter-spacing: 0.3px;">{pillar['severity']}</span>
                        <span style="background: rgba(0, 240, 255, 0.14); border: 1px solid rgba(0, 240, 255, 0.4); color: #00F0FF; font-size: 10.5px; padding: 2px 8px; border-radius: 5px; font-weight: 700;">{pillar['metric_badge']}</span>
                    </div>
                    <div style="font-size: 14px; font-weight: 800; color: #FFFFFF; margin-bottom: 9px; line-height: 1.35;">{pillar['title']}</div>
                    <div style="background: rgba(127, 29, 29, 0.28); border-left: 3px solid #EF4444; border-radius: 6px; padding: 9px 11px; margin-bottom: 8px; font-size: 12px; color: #FEE2E2; line-height: 1.5;">
                        <b style="color: #FCA5A5;">❌ GEN-ART'ta Olmazsa Ne Kaybeder?</b><br/>{pillar['what_patient_loses']}
                    </div>
                    <div style="background: rgba(6, 78, 59, 0.28); border-left: 3px solid #10B981; border-radius: 6px; padding: 9px 11px; margin-bottom: 8px; font-size: 12px; color: #ECFDF5; line-height: 1.5;">
                        <b style="color: #6EE7B7;">👑 GEN-ART Ankara &amp; Mikrogen Farkı:</b><br/>{pillar['genart_proof']}
                    </div>
                    <div style="background: rgba(0, 240, 255, 0.08); border: 1px dashed rgba(0, 240, 255, 0.35); border-radius: 6px; padding: 7px 10px; font-size: 11.5px; color: #E2E8F0; line-height: 1.45;">
                        <b style="color: #00F0FF;">🎯 Reklam / Video Kancası:</b> <i>"{pillar['punchline']}"</i>
                    </div>
                </div>
                """)

    # 3. Exportable Full Table (Secondary Reference)
    with st.expander("📊 8 Maddelik 'Ne Kazanır? vs. Ne Kaybeder?' Özet Tablosu & CSV İndir", expanded=False):
        df_loss = pd.DataFrame(LOSS_MATRIX)
        st.dataframe(df_loss, use_container_width=True, hide_index=True)
        st.download_button(
            "📥 GEN-ART 8 Güçlü Kayıp Çerçevesini İndir (.CSV)",
            data=df_loss.to_csv(index=False).encode("utf-8-sig"),
            file_name="GEN_ART_Hasta_Ne_Kaybeder_Matrisi.csv",
            mime="text/csv",
            key=f"{key_prefix}_dl_loss_csv"
        )

    # 4. Chris Voss Calibrated Questions
    st.markdown(f"#### 🎙️ {ch_label} İçin Chris Voss Calibrated Questions (Kalibre Sorular)")
    st.caption("Kural: Suçlayıcı 'Neden?' sorusu yerine kontrol hissini hastaya veren ve kaybı kendi kendine fark ettiren 'Nasıl...?' / 'Ne...?' soruları kullanılır.")
    voss_rows = VOSS_QUESTIONS_BY_CHANNEL.get(channel, VOSS_QUESTIONS_BY_CHANNEL["customer_behavior"])
    st.dataframe(pd.DataFrame(voss_rows), use_container_width=True, hide_index=True)

    # 5. Copy-Ready Loss + Voss Message Composer
    st.markdown("#### ⚡ Hazır 'Ne Kaybeder?' + Chris Voss Mesaj & Video Kancası Oluşturucu")
    g1, g2 = st.columns([1.05, 1.5])
    with g1:
        sel_seg = st.selectbox(
            "GEN-ART Kayıp Senaryosu / Segmenti:",
            list(GENERATOR_PRESETS.keys()),
            key=f"{key_prefix}_seg",
        )
        tone = st.radio(
            "Kullanım Formatı:",
            ["🎬 Kısa (Reels / TikTok / Google Ads Hook)", "📩 Orta (WhatsApp / Blog Giriş / LinkedIn)"],
            horizontal=False,
            key=f"{key_prefix}_tone",
        )
    with g2:
        preset = GENERATOR_PRESETS[sel_seg]
        if "Kısa" in tone:
            composed = (
                f"[❌ NE KAYBEDER? — KAYIP KANCASI]\n{preset['loss']}\n\n"
                f"[🎙️ CHRIS VOSS CALIBRATED QUESTION]\n{preset['voss']}\n\n"
                f"[👑 GEN-ART ETİK CTA & SLOGAN]\n{preset['cta']}"
            )
        else:
            composed = (
                f"Herkes size ne kazanacağınızı anlatır; peki GEN-ART & Mikrogen güvencesi olmadan ilerlediğinizde gerçekte ne kaybedersiniz?\n\n"
                f"• Gerçek Maliyet & Kayıp: {preset['loss']}\n"
                f"• Kendinize Sorun (Calibrated Question): {preset['voss']}\n\n"
                f"👉 Sonraki Adım: {preset['cta']}"
            )
        st.code(composed, language=None)
