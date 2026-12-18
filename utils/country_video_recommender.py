"""
GEN-ART Global Patient Intelligence — Country Capacity & Root-Cause Video Recommender
Maps each priority country's real Excel case count, market patient capacity,
root causes for choosing GEN-ART Ankara, Loss Framing ("Ne Kaybeder?"), Gain Framing ("Ne Kazanır?"),
and ready-to-shoot 45-second multilingual video scripts (with TSİ posting windows).
"""

import html
import pandas as pd
import plotly.express as px
import streamlit as st
from utils.components import render_kpi_card


COUNTRY_VIDEO_PLAYBOOK = [
    {
        "country": "🇩🇪 Almanya (Germany)",
        "excel_cases": 243,
        "capacity_score": 98,
        "capacity_label": "Çok Yüksek (1. Pazar • 3M+ Diaspora + Alman Çiftler)",
        "root_cause_cluster": "Yasal PGT-A Yasağı & Mikroskop Sınırı",
        "root_causes": [
            "Embriyo Koruma Kanunu (Embryonenschutzgesetz) nedeniyle rutin PGT-A genetik taramasının yasak/çok kısıtlı olması",
            "Almanya'da embriyoların yalnızca mikroskop görünümüne göre seçilmesi (Down sendromlu embriyolar bile mikroskop altında sağlıklı görünür)",
            "Frankfurt, Berlin, Münih, Düsseldorf, Köln'den Ankara Esenboğa'ya (ESB) 3.5 saat direkt uçuş ve 15–17 gün iş iznine uyan tek seyahat"
        ],
        "what_they_lose": (
            "Almanya'da PGT-A yaptırmadan sadece mikroskop görünümüne güvenmek; kromozomal anomalili embriyo transferi, "
            "tekrarlayan düşük, 6–12 ay geri dönülmez yumurta rezervi kaybı ve dış laboratuvara giden kliniklerde €3.000+ ikinci uçuş maliyeti demektir."
        ),
        "what_they_gain": (
            "GEN-ART'ın kendi Mikrogen laboratuvarında Express PGT-A sonuçları yalnızca 24 saat içinde hazır olur; "
            "zaman kaybetmeden sağlıklı embriyo seçilir ve tek seyahatte (15–17 gün) transfer planlanır."
        ),
        "video_title": "Mikroskop Altında Kusursuz Görünen Embriyo Neden Sağlıklı Olmayabilir? (24 Saat Express PGT-A)",
        "language": "🇩🇪 Almanca + Türkçe Altyazı (2 Versiyon)",
        "platform": "📸 Instagram Reels (@genart.global) + ▶️ YouTube Shorts",
        "best_time_tsi": "Salı & Perşembe 20:00 – 22:00 TSİ (Almanya 18:00 – 20:00 CET)",
        "hook_3s": "Embriyolar mikroskop altında kusursuz görünebilir — peki Down sendromlu bir embriyonun da mikroskopta tamamen sağlıklı göründüğünü biliyor muydunuz?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI]: Embriyolar mikroskop altında çok güzel görünebilir; ancak mikroskoplar genetik yapıyı göstermez. Örneğin Down sendromlu bir embriyo da mikroskop altında son derece sağlıklı görünür.\n"
            "3-12 sn [NE KAYBEDER?]: Almanya'da yasal kısıtlamalar nedeniyle rutin PGT-A yapılmadan yalnızca görünüme göre transfer yapıldığında; çiftler hem kromozomal riskle hem de tekrarlayan başarısızlıkla aylar kaybedebiliyor.\n"
            "12-26 sn [GEN-ART 24 SAAT FARKI]: GEN-ART'ın Express PGT-A teknolojisi sayesinde embriyonun kromozomal sağlığı taranır ve genetik analiz sonuçlarınız yalnızca 24 saat içinde hazır olur. İkinci bir uçuşa ve haftalarca beklemeye gerek kalmadan transferiniz planlanır.\n"
            "26-37 sn [GÜVEN & KİŞİSEL YAKLAŞIM]: Ebeveynliğe giden her yolculuk, kişiye özel bilimsel bir yaklaşımı hak eder. Ön testlerinizi Almanya'da tamamlayıp direkt uçuşla Ankara'ya gelebilirsiniz.\n"
            "37-45 sn [CHRIS VOSS SORUSU + SLOGAN]: Mevcut raporlarınızı bir genetik uzmanına göstermeden yeni bir denemeye başlamak planlarınızı nasıl etkiler? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: Embriyo mikroskop görüntüsü + kırmızı uyarı etiketi ('Mikroskop ≠ Genetik') | 12-26 sn: Mikrogen Lab + '24 SAAT' sayaç animasyonu | 37-45 sn: Hekim yüz yüze kapanış + ST-0625 rozeti.",
        "voss_cta": "Almanya'dan iş izninizi yakmadan ve 2 kez uçmadan, 24 saatlik Express PGT-A takviminizi nasıl planlamak istersiniz?"
    },
    {
        "country": "🇮🇶 Irak (Iraq)",
        "excel_cases": 117,
        "capacity_score": 95,
        "capacity_label": "Çok Yüksek (2. Pazar • Yüksek Genetik & Erkek Faktörü Hacmi)",
        "root_cause_cluster": "İleri Genetik (PGT-M / SMA / Talasemi) & Mikro-TESE Açığı",
        "root_causes": [
            "Akraba evliliği oranının yüksekliği (%30+) nedeniyle Talasemi, SMA ve Orak Hücreli Anemi için tek gen taraması (PGT-M) ihtiyacı",
            "Bağdat ve Erbil'de kapsamlı NGS/PGT-M genetik laboratuvarı yetersizliği ve sonuçların haftalarca gecikmesi",
            "Şiddetli erkek faktörü (Azospermi) için eşzamanlı Mikro-TESE + ileri embriyoloji ihtiyacı; 15 yaş altı & 50+ vizesiz giriş + 1 saat 45 dk direkt ESB uçuşu"
        ],
        "what_they_lose": (
            "Yerel kliniklerde tek gen (PGT-M) veya kromozom (PGT-A) taraması olmadan tekrarlanan denemeler; "
            "kalıtsal hastalık riski, başarısız Mikro-TESE ameliyatları, mahremiyet kaybı ve binlerce dolarlık boşa giden döngü demektir."
        ),
        "what_they_gain": (
            "Aynı binada Mikrogen Genetik Lab (24 saat Express PGT-A + PGT-M tek gen taraması), eşzamanlı Mikro-TESE ve Arapça koordinatörle "
            "Bağdat/Erbil'den 1 saat 45 dk uçuşla güvenli Ankara tedavisi."
        ),
        "video_title": "Akraba Evliliği & Tekrarlayan Başarısızlıkta PGT-M / 24 Saat Express PGT-A — Bağdat & Erbil'den 1.5 Saatte Ankara",
        "language": "🇮🇶 Irak Lehçesine Uygun Arapça (+ Türkçe/İngilizce Altyazı)",
        "platform": "🎵 TikTok (@genart_global) + 📸 Instagram Reels + 👍 Facebook (/genartglobal)",
        "best_time_tsi": "Perşembe & Cuma 20:30 – 23:00 TSİ (Hafta Sonu Akşam Zirvesi)",
        "hook_3s": "Irak'ta 2 kez başarısız IVF veya genetik hastalık korkusu yaşadıysanız: Genetik tarama olmadan yeni bir deneme size ne kaybettirir?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI — ARAPÇA]: Aynı IVF protokolünü genetik tarama olmadan tekrarlamak size sadece bütçe değil, umut ve kıymetli yıllar kaybettirir.\n"
            "3-13 sn [KÖK NEDEN]: Akraba evliliklerinde Talasemi veya SMA gibi tek gen hastalıkları ya da şiddetli erkek faktörü (Mikro-TESE) standart laboratuvarlarda çözülemez.\n"
            "13-28 sn [GEN-ART ÇÖZÜMÜ]: Ankara'daki GEN-ART ve Mikrogen Genetik Laboratuvarı aynı binadadır. Express PGT-A sonuçları yalnızca 24 saatte hazırlanır; PGT-M ve Mikro-TESE aynı çatı altında tam mahremiyetle yürütülür.\n"
            "28-37 sn [LOJİSTİK KOLAYLIK]: Bağdat ve Erbil'den Ankara'ya her gün direkt uçuş (1 saat 45 dk) ve ST-0625 medikal vize desteği ile Arapça koordinatörünüz ilk dakikadan yanınızda.\n"
            "37-45 sn [VOSS CTA + SLOGAN]: Raporlarınızı Arapça koordinatörümüze göndermeden yeni bir denemeye başlamak sizin için ne kadar güvenli? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: Arapça büyük sarı altyazı + hekim/koordinatör direkt bakış | 13-28 sn: Mikrogen NGS + Mikro-TESE laboratuvar B-roll | 28-37 sn: Bağdat/Erbil → ESB 1h45m harita animasyonu.",
        "voss_cta": "Mevcut raporlarınızı Ankara'ya gelmeden önce Arapça koordinatörümüz ve hekimlerimize nasıl inceletmek istersiniz?"
    },
    {
        "country": "🇦🇿 Azerbaycan (Azerbaijan)",
        "excel_cases": 98,
        "capacity_score": 90,
        "capacity_label": "Yüksek (3. Pazar • Sıfır Vize & Dil Bariyeri)",
        "root_cause_cluster": "Vizesiz Hızlı Erişim & İstanbul Fiyat/Trafik Kaçışı",
        "root_causes": [
            "Yeni kimlik kartıyla vizesiz giriş, sıfır dil bariyeri ve Bakü–Ankara her gün 2 saat direkt uçuş (AZAL / Pegasus)",
            "Bakü irtibat ofisli İstanbul zincirlerinin aşırı şişirilmiş paket fiyatları (€5.500–€7.500) ve dış genetik lab nedeniyle 2. seyahat zorunluluğu",
            "Tekrarlayan başarısızlıklarda doğrudan kıdemli hekim + yerinde genetik ikinci görüş talebi"
        ],
        "what_they_lose": (
            "İstanbul'daki büyük zincirlerde her kontrolde farklı asistan görmek, 2 saat trafikte yıpranmak ve dış genetik lab yüzünden "
            "2. kez uçmak Azerbaycanlı çiftlere hem €3.000+ ekstra bütçe hem de yüksek stres kaybettirir."
        ),
        "what_they_gain": (
            "Bakü'den kimlikle 2 saatte Ankara'ya gelip, baştan sona aynı kıdemli hekimle takip edilmek, "
            "24 saatte Express PGT-A sonucu almak ve İstanbul'a göre %35 daha erişilebilir sakin bir süreç yaşamak."
        ),
        "video_title": "Bakü'den 2 Saatte Kimlikle Ankara'ya: Neden 2 Kez Uçup İstanbul Fiyatı Ödeyesiniz?",
        "language": "🇦🇿 Azerbaycan Türkçesi / Türkçe",
        "platform": "📸 Instagram Reels (@genart.global) + ▶️ YouTube Shorts",
        "best_time_tsi": "Salı, Çarşamba, Pazar 18:30 – 20:30 TSİ (Bakü 19:30 – 21:30 AZT)",
        "hook_3s": "Bakü'den tüp bebek için İstanbul'a gidip embriyo dondurma yüzünden 2 kez uçmak size gerçekte ne kadara mal oluyor?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI]: Bakü'den tüp bebek için yurt dışına çıkıp dış genetik laboratuvar yüzünden 2 kez uçmak, size hem ekstra €3.000 hem de 2 ay kaybettiriyor.\n"
            "3-14 sn [KÖK NEDEN]: Büyük zincir kliniklerde kalabalık koridorlar, farklı hekimler ve haftalarca süren genetik bekleme çiftleri yoruyor.\n"
            "14-29 sn [GEN-ART FARKI]: GEN-ART Ankara'da kendi Mikrogen genetik laboratuvarımızla Express PGT-A sonuçları yalnızca 24 saatte hazır. Ön testlerinizi Bakü'de tamamlayıp kimlikle vizesiz, 2 saatlik direkt uçuşla gelebilirsiniz.\n"
            "29-38 sn [HEKİM SÜREKLİLİĞİ]: İlk online görüşmeden transfer gününe kadar tek bir kıdemli hekim ekibi ve sakin Ankara konforu.\n"
            "38-45 sn [VOSS CTA + SLOGAN]: İki kez uçmadan, kimliğinizle 15–17 günde bu süreci nasıl planlamak istersiniz? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: '2 Uçuş vs 1 Uçuş' karşılaştırma grafiği | 14-29 sn: Bakü → ESB 2 saat + 24 saat Express PGT-A kartı | 29-38 sn: Dr. Ayla / klinik butik karşılama.",
        "voss_cta": "Bakü'deki mevcut tahlillerinizi online inceletip Ankara'da kaç gün kalacağınızı baştan netleştirmek ister misiniz?"
    },
    {
        "country": "🇺🇸 ABD (United States)",
        "excel_cases": 77,
        "capacity_score": 92,
        "capacity_label": "Çok Yüksek Gelir (4. Pazar • %75–80 Maliyet Avantajı)",
        "root_cause_cluster": "Maliyet & Sigorta Kapsam Dışılığı ($20K+ vs €4K)",
        "root_causes": [
            "ABD'de tek bir IVF + PGT-A döngüsünün $18.000 – $28.000 tutması ve çoğunlukla sigorta dışı kalması",
            "İki kez kıtalararası uçmanın neredeyse imkansız olması → 24 saat Express PGT-A & tek seyahat (17 gün) veya uzaktan takip (2 gün) ihtiyacının kritik olması",
            "ABD'deki Türk diasporası + yüksek eğitimli Amerikalı çiftlerin akredite, İngilizce raporlu, bilimsel merkez araması"
        ],
        "what_they_lose": (
            "ABD'de tek bir başarısız deneme bir ailenin $25.000 tasarrufunu silebilir; öte yandan dış lab kullanan bir yurtdışı klinik seçmek "
            "iki kez transatlantik uçuş ve 4 hafta iş izni kaybına yol açar."
        ),
        "what_they_gain": (
            "Akredite Mikrogen laboratuvarıyla ABD'deki maliyetin 5'te 1'ine 24 saat Express PGT-A, "
            "İngilizce klinik koordinasyon ve tek bir 17 günlük Ankara seyahati (veya 2 aşamalıda 15 gün + 2 gün uzaktan takip)."
        ),
        "video_title": "Why Pay $25,000 in the US or Fly Twice Abroad? 24-Hour Express PGT-A in Ankara",
        "language": "🇺🇸 İngilizce (Global)",
        "platform": "▶️ YouTube (@genart.global) + 📸 Instagram Reels",
        "best_time_tsi": "Salı – Cuma 20:30 – 23:00 TSİ (US East 12:30 – 15:00 EST Öğle Molası)",
        "hook_3s": "Spending $25,000 for one IVF + PGT-A cycle in the US—or flying overseas twice because of slow genetics labs—what is that really costing you?",
        "script_45s": (
            "0-3 sn [LOSS HOOK]: One IVF + PGT-A cycle in the US easily crosses $22,000—and most overseas clinics still force you to fly twice while waiting 4 weeks for external genetics results.\n"
            "3-14 sn [MICROSCOPY TRUTH]: Even under a high-powered microscope, an embryo with chromosomal issues like Down syndrome can look completely healthy. Skipping PGT-A risks months of heartbreak.\n"
            "14-29 sn [GEN-ART 24H EXPRESS PGT-A]: At GEN-ART in Ankara, our accredited Mikrogen genetics lab is in-house. Express PGT-A results are ready in just 24 hours—allowing planned transfer in one calm trip.\n"
            "29-38 sn [TRANSPARENT VALUE]: Complete pre-arrival tests at home in the US, review your protocol online with our senior physicians, and stay in calm, Ministry-licensed (ST-0625) Ankara.\n"
            "38-45 sn [VOSS CTA + SLOGAN]: How would completing IVF with 24-hour PGT-A in a single trip change your timeline this year? 'GEN-ART — Guided by science, toward hope.'"
        ),
        "visual_broll": "0-3 sn: Split screen '$25,000 US vs Single-Trip Ankara' | 14-29 sn: '24-HOUR EXPRESS PGT-A' in-house lab clip | 38-45 sn: English WhatsApp/Online Consult QR.",
        "voss_cta": "What clinical or travel detail would you need confirmed online before booking your flight from the US?"
    },
    {
        "country": "🇫🇷 Fransa (France)",
        "excel_cases": 50,
        "capacity_score": 84,
        "capacity_label": "Yüksek (5. Pazar • Yasal DPI-A Yasağı + 18 Ay Bekleme)",
        "root_cause_cluster": "Yasal PGT-A Yasağı & Uzun Kamu Bekleme Süresi",
        "root_causes": [
            "Fransa biyoetik yasası gereği rutin PGT-A (DPI-A) taramasının tamamen yasak olması",
            "Kamu IVF merkezlerinde 12–18 aya varan bekleme listeleri ve 43 yaş sınırı",
            "Paris ve Lyon'dan Ankara'ya kolay erişim + Fransa Türk diasporasının güvenilir merkez arayışı"
        ],
        "what_they_lose": (
            "Fransa'da 12–18 ay bekleme listesinde beklemek ve PGT-A olmadan deneme yapmak; "
            "özellikle 35+ yaş kadınlarda geri döndürülemez yumurta rezervi kaybı ve tekrarlayan düşük riski doğurur."
        ),
        "what_they_gain": (
            "Bekleme listesi olmadan 24 saat içinde online hekim görüşmesi, 24 saatte Express PGT-A kromozomal tarama ve 17 günde tek seyahat."
        ),
        "video_title": "Fransa'da PGT-A Yasağı & 18 Ay Bekleme Listesi: Beklerken Neyi Kaybediyorsunuz?",
        "language": "🇫🇷 Fransızca Altyazılı Türkçe / Fransızca",
        "platform": "📸 Instagram Reels (@genart.global) + 🎵 TikTok",
        "best_time_tsi": "Salı – Perşembe 20:00 – 22:00 TSİ (Paris 18:00 – 20:00 CET)",
        "hook_3s": "Fransa'da tüp bebek sırası beklerken geçen her 6 ay, yumurta rezervinizden ne kadarını sessizce götürüyor?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI]: Fransa'da 12–18 ay IVF sırası beklemek ve PGT-A olmadan transfer olmak sadece takvim değil, biyolojik zaman kaybıdır.\n"
            "3-14 sn [BİLİMSEL GERÇEK]: Embriyolar mikroskop altında kusursuz görünse de kromozomal yapıyı yalnızca PGT-A gösterir.\n"
            "14-29 sn [GEN-ART ÇÖZÜMÜ]: Ankara'da bekleme listesi yok. Kendi Mikrogen laboratuvarımızla Express PGT-A sonuçlarınız sadece 24 saatte hazır olur; tek seyahatte sağlıklı embriyo transferiniz planlanır.\n"
            "29-38 sn [ÖN TEST & UZAKTAN TAKİP]: Zorunlu ön testlerinizi Fransa'da tamamlayın, protokolünüz Ankara'ya inmeden hazır olsun.\n"
            "38-45 sn [VOSS CTA]: 1 yıl daha beklemeden, 24 saat Express PGT-A ile sürecinizi nasıl öne çekebilirsiniz? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: Takvim yapraklarının hızla akması + '18 Ay Bekleme?' | 14-29 sn: '0 Bekleme • 24 Saat Express PGT-A' | 38-45 sn: ST-0625 + WhatsApp.",
        "voss_cta": "Fransa'daki bekleme listesinde 1 yıl daha kaybetmek yerine ön testlerinizi şimdiden değerlendirmek nasıl olur?"
    },
    {
        "country": "🇳🇱 Hollanda (Netherlands)",
        "excel_cases": 45,
        "capacity_score": 82,
        "capacity_label": "Yüksek (6. Pazar • 3 Hak Kısıtı & PGT-A Yasağı)",
        "root_cause_cluster": "Yasal PGT-A Yasağı & Sigorta Deneme Sınırı",
        "root_causes": [
            "Hollanda'da rutin PGT-A taramasının yapılmaması ve protokollerin standart/esneksiz olması",
            "Sigortanın karşıladığı 3 standart IVF denemesinden sonra çiftlerin genetik kök neden aramaya başlaması",
            "Amsterdam/Rotterdam'dan Ankara'ya kolay uçuş ve yoğun Türk diasporası"
        ],
        "what_they_lose": (
            "3 standart deneme boyunca genetik tarama yapılmadan aynı protokolü tekrarlamak; "
            "sigorta haklarının tükenmesine, duygusal çöküşe ve 1–2 yıllık rezerv kaybına yol açar."
        ),
        "what_they_gain": (
            "Tekrarlayan başarısızlığın embriyolojik & genetik kök neden analizi, 24 saat Express PGT-A ve kişiye özel protokol."
        ),
        "video_title": "Hollanda'da 3 Deneme Bitti Ama Neden Olmadı? Mikroskopun Görmediği Genetik Gerçek",
        "language": "🇳🇱 Türkçe / İngilizce (Hollandaca Altyazı Opsiyonlu)",
        "platform": "📸 Instagram Reels + 👍 Facebook (/genartglobal)",
        "best_time_tsi": "Salı, Çarşamba, Perşembe 20:00 – 22:00 TSİ (Amsterdam 18:00 – 20:00 CET)",
        "hook_3s": "Hollanda'da 3 tüp bebek hakkınız bitti ve size hâlâ 'embriyolar iyi görünüyordu' mu dendi?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI]: Embriyolar mikroskop altında çok güzel görünebilir; ama mikroskop kromozomal sağlığı göstermez. 3 standart denemeyi genetik analizsiz harcamak en büyük gizli kayıptır.\n"
            "3-15 sn [KÖK NEDEN]: Standart protokolü değiştirmeden 4. kez denemek aynı sonucu risk etmek demektir.\n"
            "15-30 sn [GEN-ART FARKI]: Ankara'daki GEN-ART'ta önceki dosyalarınız genetik ve embriyoloji ekibince incelenir; Express PGT-A sonuçları sadece 24 saatte hazırlanarak sağlıklı embriyo seçilir.\n"
            "30-38 sn [SEYEHAT PLANI]: Ön testler Hollanda'da, Ankara'da 15–17 gün planlı tek seyahat.\n"
            "38-45 sn [VOSS CTA]: Mevcut dosyalarınızdaki eksik genetik halkayı görmeden yeni bir denemeye başlamak sizi nasıl hissettirir? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: '3 Başarısız Deneme → Neden?' grafik kartı | 15-30 sn: Dosya inceleme + 24 saat Express PGT-A | 38-45 sn: Online ikinci görüş CTA.",
        "voss_cta": "Hollanda'daki eski IVF raporlarınızı bir genetik uzmanına inceletmek sıradaki kararınızı nasıl değiştirir?"
    },
    {
        "country": "🇦🇹 Avusturya (Austria)",
        "excel_cases": 25,
        "capacity_score": 76,
        "capacity_label": "Orta-Yüksek (7. Pazar • FMedG Yasal Kısıt & Direkt Uçuş)",
        "root_cause_cluster": "Yasal PGT-A Yasağı & İş İzni Kısıtı",
        "root_causes": [
            "Avusturya FMedG yasasında PGT-A için çok dar endikasyon şartı (3+ başarısız IVF veya 3+ düşük şartı!)",
            "Çiftlerin 3 kayıp yaşamayı beklemek istememesi — ilk adımda bilimsel doğrulama talebi",
            "Viyana–Ankara direkt uçuşları (2.5 saat) ve 15 gün izinle uyumlu 2 aşamalı/uzaktan takip protokolü"
        ],
        "what_they_lose": (
            "Avusturya'da PGT-A hakkı kazanmak için 3 başarısız deneme veya 3 düşük yaşamayı beklemek; "
            "hem ağır psikolojik travma hem de yıllar süren yumurta rezervi kaybı demektir."
        ),
        "what_they_gain": (
            "3 kayıp yaşamayı beklemeden, Viyana'dan 2.5 saat uçuşla GEN-ART'ta 24 saat Express PGT-A ile bilimsel embriyo seçimi."
        ),
        "video_title": "PGT-A İçin 3 Kez Kayıp Yaşamayı mı Beklemelisiniz? Viyana'dan 2.5 Saatte Ankara",
        "language": "🇦🇹 Almanca / Türkçe",
        "platform": "📸 Instagram Reels + ▶️ YouTube Shorts",
        "best_time_tsi": "Salı & Perşembe 20:00 – 21:30 TSİ (Viyana 18:00 – 19:30 CET)",
        "hook_3s": "Genetik embriyo taraması (PGT-A) yaptırmak için önce 3 kez düşük veya başarısızlık yaşamak zorunda mısınız?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI]: Birçok Avrupa ülkesinde PGT-A için 3 başarısız deneme şartı aranıyor — peki o 3 denemede kaybettiğiniz biyolojik zamanı kim geri verecek?\n"
            "3-15 sn [MİKROSKOP GERÇEĞİ]: Mikroskop embriyonun dışını gösterir, kromozomal yapısını değil.\n"
            "15-30 sn [GEN-ART ÇÖZÜMÜ]: Viyana'dan 2.5 saatte Ankara GEN-ART'a ulaşıp 24 saatte sonuç veren Express PGT-A ile sağlıklı embriyo seçiminizi beklemeden planlayabilirsiniz.\n"
            "30-38 sn [İŞ İZNİ UYUMU]: Uzaktan takip ve ön testlerle iş izninizi aşmadan planlı süreç.\n"
            "38-45 sn [VOSS CTA]: 3 başarısızlığı beklemeden bilimsel netliğe ulaşmak planınızı nasıl değiştirir? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: '3 Kayıp Şartı?' kırmızı başlık | 15-30 sn: Viyana → Ankara 2.5 saat + 24 saat PGT-A | 38-45 sn: ST-0625 rozeti.",
        "voss_cta": "Viyana'dan iş izninizi aşmadan 24 saat Express PGT-A planınızı nasıl oluşturmak istersiniz?"
    },
    {
        "country": "🇸🇪🇳🇴 İsveç & Norveç (İskandinavya)",
        "excel_cases": 35,
        "capacity_score": 78,
        "capacity_label": "Orta-Yüksek (35 Vaka • PGT-A Yasağı + 40+ Yaş Sınırı)",
        "root_cause_cluster": "Yasal PGT-A Yasağı & Kamu Yaş/Süre Sınırı",
        "root_causes": [
            "İsveç ve Norveç'te rutin PGT-A'nın yasak olması ve ileri anne yaşında (38–42+) kamu desteğinin kesilmesi",
            "İleri anne yaşında anöploidi (kromozom hatası) oranının %60–75'e çıkması nedeniyle PGT-A'nın kritik hale gelmesi",
            "Stockholm/Oslo'dan Ankara'ya kolay ulaşım + yüksek güven/akreditasyon beklentisi"
        ],
        "what_they_lose": (
            "38 yaş sonrasında PGT-A olmadan yapılan her transferde kromozom hatası nedeniyle düşük ve 6–12 ay geri dönülmez rezerv kaybı riski çok yüksektir."
        ),
        "what_they_gain": (
            "İleri anne yaşında bilimsel 24 saat Express PGT-A ile sağlıklı embriyonun doğrulanması, bekleme olmadan ST-0625 akredite klinik."
        ),
        "video_title": "38+ Yaşında PGT-A Olmadan Transfer: İskandinavya'dan Ankara'ya Bilimsel Seçim",
        "language": "🇬🇧 İngilizce + Türkçe (Diaspora)",
        "platform": "▶️ YouTube (@genart.global) + 📸 Instagram Reels",
        "best_time_tsi": "Salı & Perşembe 20:00 – 22:00 TSİ (Stockholm/Oslo 18:00 – 20:00 CET)",
        "hook_3s": "38 yaşından sonra mikroskop altında mükemmel görünen embriyoların yarısından fazlası kromozomal olarak sağlıklı değilse ne kaybedersiniz?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI]: 38 yaşından sonra embriyolar mikroskopta harika görünse bile kromozomal hata riski hızla artar; PGT-A olmadan her deneme kritik bir zaman kaybıdır.\n"
            "3-16 sn [KÖK NEDEN]: İsveç ve Norveç'te rutin PGT-A kısıtları ve yaş sınırları çiftleri çaresiz bırakabiliyor.\n"
            "16-32 sn [GEN-ART FARKI]: GEN-ART Ankara'da Express PGT-A ile embriyoların kromozomal sağlığı 24 saat içinde raporlanır; tek seyahatte zaman kaybetmeden sağlıklı transfer planlanır.\n"
            "32-45 sn [VOSS CTA]: İleri yaş penceresinde 1 yıl daha kaybetmeden raporlarınızı nasıl değerlendirmek istersiniz? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: Yaş-kromozom farkındalık grafiği | 16-32 sn: Mikrogen Express PGT-A 24 saat | 32-45 sn: Online hekim görüşmesi.",
        "voss_cta": "Mevcut AMH ve embriyoloji raporlarınızı bu hafta online olarak değerlendirmek size nasıl bir netlik kazandırır?"
    },
    {
        "country": "🇦🇺 Avustralya (Australia)",
        "excel_cases": 19,
        "capacity_score": 74,
        "capacity_label": "Yüksek Gelir / Uzun Mesafe (19 Vaka • Tek Seyahat Zorunluluğu)",
        "root_cause_cluster": "Uzun Mesafe Tek Seyahat & Yüksek Yerel Maliyet",
        "root_causes": [
            "Avustralya'dan Türkiye'ye 20+ saatlik uçuş nedeniyle hastaların kesinlikle 2. kez uçamaması",
            "Avustralya'da özel IVF + PGT-A maliyetlerinin AUD $15.000+ seviyesinde olması",
            "Ön testlerin Avustralya'da yapılıp Ankara'da 24 saat Express PGT-A ile tek ziyarette (17 gün) veya uzaktan takiple tamamlanması"
        ],
        "what_they_lose": (
            "Dış laboratuvarlı bir klinik seçmek, Avustralya'dan 2. kez 20 saatlik uçuş ve AUD $6.000+ ek bilet/otel kaybı demektir."
        ),
        "what_they_gain": (
            "Avustralya'da ön test + uzaktan hazırlık, Ankara'da 24 saat Express PGT-A sayesinde 2. uçuşa gerek kalmadan tek seyahatte tamamlanan süreç."
        ),
        "video_title": "Flying From Australia for IVF? Why 24-Hour In-House Express PGT-A Prevents a Second 20-Hour Flight",
        "language": "🇬🇧 İngilizce / Türkçe",
        "platform": "▶️ YouTube (@genart.global) + 📸 Instagram Reels",
        "best_time_tsi": "Salı & Perşembe 11:30 – 13:30 TSİ (Sidney/Melbourne 19:30 – 21:30 AEST)",
        "hook_3s": "Would you fly 20 hours from Australia twice just because a clinic sends embryo biopsies to an outside lab?",
        "script_45s": (
            "0-3 sn [LOSS HOOK]: Flying 20 hours from Australia once is a commitment—flying twice because of a 4-week external PGT-A wait costs thousands in extra flights and weeks of leave.\n"
            "3-16 sn [GEN-ART SOLUTION]: At GEN-ART Ankara, our Mikrogen genetics lab is under the same roof. Express PGT-A results arrive in just 24 hours.\n"
            "16-32 sn [REMOTE PREP]: Complete mandatory pre-tests in Australia, align your calendar remotely with our senior doctor, and complete your journey in one calm Ankara trip.\n"
            "32-45 sn [VOSS CTA]: How would eliminating the second flight change your plan this year? 'GEN-ART — Guided by science, toward hope.'"
        ),
        "visual_broll": "0-3 sn: Sydney/Melbourne → Ankara uçuş rotası '1 Trip vs 2 Trips' | 16-32 sn: 24-Hour Express PGT-A + ön test listesi.",
        "voss_cta": "Which pre-arrival tests would you like to complete in Australia before confirming your single Ankara trip?"
    },
    {
        "country": "🇦🇪 BAE & Körfez (Dubai / Suudi / Kuveyt)",
        "excel_cases": 15,
        "capacity_score": 94,
        "capacity_label": "Çok Yüksek Gelir & Büyüme Kapasitesi (VIP & Genetik)",
        "root_cause_cluster": "Yüksek Gelir VIP Mahremiyet & PGT-M / PGT-A",
        "root_causes": [
            "BAE/Suudi/Kuveyt'te Google Ads IVF kısıtlamaları nedeniyle hastaların Instagram Reels ve TikTok'tan klinik keşfetmesi",
            "Dubai/Riyad'da özel IVF+PGT maliyetinin $10.000–$16.000 bandında olması ve yüksek mahremiyet beklentisi",
            "Akraba evliliği kaynaklı PGT-M tek gen taraması, Mikro-TESE ve 24 saat Express PGT-A hızı"
        ],
        "what_they_lose": (
            "Kalabalık hastane zincirlerinde mahremiyet kaybı, haftalar süren genetik sonuç beklemesi ve bölgede 3 kat fazla tedavi maliyeti."
        ),
        "what_they_gain": (
            "Müstakil butik GEN-ART Ankara mahremiyeti, 24 saat Express PGT-A & PGT-M, Arapça/İngilizce VIP koordinasyon ve sakin başkent konforu."
        ),
        "video_title": "Dubai & Körfez'den Ankara'ya VIP Mahremiyet & 24 Saatte Express PGT-A",
        "language": "🇦🇪 Arapça + İngilizce (Çift Versiyon)",
        "platform": "📸 Instagram Reels (@genart.global) + 🎵 TikTok (@genart_global)",
        "best_time_tsi": "Perşembe & Cuma 19:00 – 21:30 TSİ (Dubai 20:00 – 22:30 GST)",
        "hook_3s": "Büyük hastanelerin kalabalığında mahremiyetinizi ve 4 haftanızı kaybetmek yerine, 24 saatte Express PGT-A sonucu alabileceğinizi biliyor muydunuz?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI]: Genetik sonuç için 4 hafta beklemek ve kalabalık genel hastanelerde mahremiyet kaybetmek zorunda değilsiniz.\n"
            "3-16 sn [BİLİMSEL ÜSTÜNLÜK]: Mikroskop embriyonun kromozomal yapısını göstermez; GEN-ART'ın Mikrogen laboratuvarında Express PGT-A sonuçları sadece 24 saatte hazırdır.\n"
            "16-32 sn [BUTİK VIP ANKARA]: Sadece üreme sağlığı ve genetiğe odaklanan butik merkez, Arapça/İngilizce özel koordinatör ve ST-0625 Sağlık Bakanlığı güvencesi.\n"
            "32-45 sn [VOSS CTA]: Mahremiyetinizi koruyarak 24 saat Express PGT-A planınızı nasıl oluşturmak istersiniz? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: Sakin butik klinik girişi + VIP mahremiyet vurgusu | 16-32 sn: 24 Saat Express PGT-A + Arapça/İngilizce koordinatör.",
        "voss_cta": "Online gizli dosya incelemesi için raporlarınızı Arapça veya İngilizce koordinatörümüze nasıl iletmek istersiniz?"
    },
    {
        "country": "🇬🇧 İngiltere (United Kingdom)",
        "excel_cases": 5,
        "capacity_score": 91,
        "capacity_label": "Çok Yüksek Büyüme Potansiyeli (NHS Kriz & £12K Özel Maliyet)",
        "root_cause_cluster": "NHS Bekleme Kuyruğu & Yüksek Özel Klinik Maliyeti",
        "root_causes": [
            "NHS'de 1–2 yıllık bekleme listeleri, posta kodu piyangosu (postcode lottery) ve katı BMI/yaş kısıtlamaları",
            "Londra özel kliniklerinde IVF + PGT-A paketinin £9.000 – £14.000 bandına çıkması",
            "İngiliz hastaların İstanbul trafiği yerine akademik, sakin, şeffaf fiyatlı ve 24 saat Express PGT-A sunan Ankara'ya ilgisi"
        ],
        "what_they_lose": (
            "NHS kuyruğunda 18 ay beklemek yumurta rezervini geri dönülmez şekilde düşürür; "
            "Londra özel kliniklerinde tek deneme ise £12.000+ bütçe kaybı demektir."
        ),
        "what_they_gain": (
            "NHS beklemesi olmadan, Londra'nın 3'te 1 maliyetine 24 saat Express PGT-A, 17 gün tek seyahat ve İngilizce tam raporlama (ST-0625)."
        ),
        "video_title": "Waiting 18 Months on the NHS or Paying £12,000 Privately? What Waiting Really Costs Your Fertility",
        "language": "🇬🇧 İngilizce (UK)",
        "platform": "▶️ YouTube (@genart.global) + 📸 Instagram Reels + 💼 LinkedIn",
        "best_time_tsi": "Salı – Cuma 20:30 – 22:30 TSİ (Londra 17:30 – 19:30 GMT)",
        "hook_3s": "Waiting 18 months on an NHS fertility waitlist isn't free—what is that delay silently costing your ovarian reserve?",
        "script_45s": (
            "0-3 sn [LOSS HOOK]: Waiting 18 months for NHS IVF—or paying £12,000+ privately in London—silently costs the one resource you can't buy back: biological time.\n"
            "3-15 sn [MICROSCOPY & PGT-A]: Embryos can look textbook-perfect under a microscope yet carry chromosomal abnormalities. PGT-A removes that guesswork.\n"
            "15-31 sn [GEN-ART ANKARA]: At Ministry-licensed GEN-ART (ST-0625) in calm Ankara, our in-house Mikrogen lab delivers Express PGT-A results in 24 hours—so you avoid a second flight.\n"
            "31-45 sn [VOSS CTA]: How would getting a transparent timeline and online doctor review this week change your next 6 months? 'GEN-ART — Guided by science, toward hope.'"
        ),
        "visual_broll": "0-3 sn: 'NHS 18-Month Wait vs 24h Express PGT-A' | 15-31 sn: Calm Ankara + Mikrogen lab | 31-45 sn: UK pre-test checklist CTA.",
        "voss_cta": "What clinical guarantee of clarity do you need before considering Ankara over an 18-month UK waitlist?"
    },
    {
        "country": "🇰🇿🇺🇿 Kazakistan & Özbekistan (Orta Asya / CIS)",
        "excel_cases": 13,
        "capacity_score": 86,
        "capacity_label": "Yüksek Büyüme Koridoru (Rusça/Türkçe & Genetik Açığı)",
        "root_cause_cluster": "Tekrarlayan IVF & İleri NGS/PGT-M Laboratuvar Açığı",
        "root_causes": [
            "Yerel kliniklerde ileri NGS (PGT-A / PGT-M / PGT-SR) ve tekrarlayan başarısızlık çözümlerinin sınırlı olması",
            "Almatı, Astana ve Taşkent'ten Türkiye'ye sık uçuşlar ve Rusça/Türkçe iletişim kolaylığı",
            "Ön testleri kendi ülkesinde yapıp Ankara'da kısa sürede (15–17 gün / uzaktan takip) net sonuç alma isteği"
        ],
        "what_they_lose": (
            "Genetik kök neden incelenmeden yerel merkezlerde tekrarlanan başarısız denemeler, "
            "hem aile bütçesini hem de en verimli biyolojik yılları tüketir."
        ),
        "what_they_gain": (
            "Rusça/Türkçe koordinatör, ön testlerin ülkede tamamlanması, Mikrogen 24 saat Express PGT-A ve akademik ikinci görüş."
        ),
        "video_title": "Almatı & Taşkent'ten Ankara'ya: Tekrarlayan Başarısızlıkta 24 Saat Express PGT-A Farkı",
        "language": "🇷🇺 Rusça + Türkçe Altyazı",
        "platform": "📸 Instagram Reels (@genart.global) + ▶️ YouTube Shorts",
        "best_time_tsi": "Salı, Çarşamba, Pazar 16:30 – 19:00 TSİ (Almatı/Taşkent 18:30 – 21:00)",
        "hook_3s": "Tekrarlayan IVF başarısızlığından sonra aynı protokolü bir kez daha denemek size sadece para değil, kaç ay kaybettiriyor?",
        "script_45s": (
            "0-3 sn [KAYIP KANCASI — RUSÇA/TR]: Embriyolar mikroskopta iyi görünse de genetik analiz yapılmadan yapılan her yeni deneme zaman ve umut kaybıdır.\n"
            "3-16 sn [KÖK NEDEN]: Orta Asya'dan bize gelen hastaların çoğu 2–3 başarısız deneme sonrası ilk kez kapsamlı kromozom taramasıyla tanışıyor.\n"
            "16-32 sn [GEN-ART FARKI]: GEN-ART Ankara'da kendi Mikrogen genetik laboratuvarımızda Express PGT-A sonuçları sadece 24 saatte hazırlanır; Rusça koordinatörümüz tüm ön test ve seyahatinizi baştan planlar.\n"
            "32-45 sn [VOSS CTA]: Yeni bir denemeye girmeden önce mevcut raporlarınızı genetik ekibimize nasıl inceletmek istersiniz? 'GEN-ART — Bilimin ışığında, geleceğe umutla.'"
        ),
        "visual_broll": "0-3 sn: Rusça/Türkçe büyük altyazı | 16-32 sn: Mikrogen 24 saat Express PGT-A + Rusça koordinatör | 32-45 sn: WhatsApp ön değerlendirme.",
        "voss_cta": "Ankara'ya gelmeden önce hangi testleri Almatı/Taşkent'te tamamlayıp kalış sürenizi kısaltmak istersiniz?"
    }
]


def _render_html(html_str: str) -> None:
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


def render_country_root_cause_video_studio(key_prefix: str = "cvr") -> None:
    """
    Renders the interactive Country Capacity & Root-Cause Video Recommendation Studio
    with side-by-side Loss Framing ('Ne Kaybeder?') vs Gain Framing ('Ne Kazanır?')
    and 1-click handoff to Module 12 (Dopamine Video Analyzer) & LinkedIn Studio.
    """
    _render_html("""
    <div class="section-card" style="border: 1.5px solid rgba(0, 240, 255, 0.45);">
        <div class="section-header">
            <span>🎯 Ülke Bazlı Pazar Kapasitesi &amp; GEN-ART'a Geliş Kök Nedenlerine Göre Video Öneri Stüdyosu</span>
            <span class="tag">12 Öncelikli Pazar • Excel Gerçek Vaka + Ne Kaybeder? (Loss) + 45 sn Senaryo</span>
        </div>
        <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
            Her ülkenin <b>yabancilar4.xlsx</b> gerçek hasta hacmi, toplam pazar kapasitesi ve hastaların <b>kendi ülkelerinde kalmayıp Ankara GEN-ART'a gelme kök nedenleri</b> (yasal PGT-A yasağı, maliyet farkı, genetik/Mikro-TESE açığı, vizesiz erişim) analiz edilmiştir.
            Her video önerisi yalnızca <i>"Ne kazanır?"</i> değil, özellikle <b>"GEN-ART'a gelmezse / ertelerse NE KAYBEDER?"</b> çerçevesiyle kurulmuştur.
        </div>
    </div>
    """)

    df_play = pd.DataFrame(COUNTRY_VIDEO_PLAYBOOK)

    # Top KPI summary
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Analiz Edilen Öncelikli Pazar", f"{len(df_play)} Ülke", "Excel Top Pazarlar + Büyüme Koridoru", icon="🌍", is_highlight=True)
    with k2:
        render_kpi_card("Kapsanan Gerçek Excel Vaka", f"{int(df_play['excel_cases'].sum())} Vaka", "Ülkesi Kayıtlı Vakaların %80+'ı", icon="📊", is_highlight=True)
    with k3:
        render_kpi_card("Ana Video Psikolojisi", "Kayıp + Kazanç", "Ne Kaybeder? + 24 Saat Express PGT-A", icon="📉")
    with k4:
        render_kpi_card("Resmi Marka Kapanışı", "Bilimin Işığında", "ST-0625 Uyumlu • Sıfır Klişe", icon="🧬")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # Visual Bubble/Scatter Matrix: Excel Volume vs Market Capacity colored by Root Cause
    fig = px.scatter(
        df_play,
        x="excel_cases",
        y="capacity_score",
        size="capacity_score",
        color="root_cause_cluster",
        text="country",
        hover_data={
            "excel_cases": True,
            "capacity_score": True,
            "root_cause_cluster": True,
            "video_title": True,
            "best_time_tsi": True
        },
        labels={
            "excel_cases": "Gerçek Excel Vaka Sayısı (yabancilar4.xlsx)",
            "capacity_score": "Ülke Pazar Kapasitesi & Video ROI Skoru (0–100)",
            "root_cause_cluster": "GEN-ART'a Geliş Kök Nedeni"
        },
        color_discrete_sequence=["#00F0FF", "#F5821F", "#10B981", "#A78BFA"]
    )
    fig.update_traces(textposition="top center", textfont=dict(size=10.5, color="#F8FAFC"), marker=dict(line=dict(width=1.2, color="#FFFFFF")))
    fig.update_layout(
        title="Ülke Kapasitesi vs. Gerçek Excel Hacmi & Geliş Kök Nedeni Haritası",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(9,34,43,0.45)",
        font=dict(color="#E2E8F0", size=11.5),
        height=370,
        margin=dict(t=42, b=40, l=45, r=20),
        legend=dict(orientation="h", yanchor="bottom", y=-0.30, xanchor="center", x=0.5),
        xaxis=dict(gridcolor="rgba(24,174,187,0.18)"),
        yaxis=dict(gridcolor="rgba(24,174,187,0.18)", range=[68, 104])
    )
    st.plotly_chart(fig, use_container_width=True)

    # Interactive Country Selector
    c_sel1, c_sel2 = st.columns([2.2, 1.2])
    with c_sel1:
        selected_country = st.selectbox(
            "🎬 Video Senaryosu ve Kök Neden Analizi İçin Ülke Seçin:",
            [item["country"] for item in COUNTRY_VIDEO_PLAYBOOK],
            index=0,
            key=f"{key_prefix}_country_select"
        )
    with c_sel2:
        root_filter = st.selectbox(
            "🔍 Kök Nedene Göre Tabloyu Filtrele:",
            ["Tümü"] + sorted(list({item["root_cause_cluster"] for item in COUNTRY_VIDEO_PLAYBOOK})),
            index=0,
            key=f"{key_prefix}_root_filter"
        )

    item = next(x for x in COUNTRY_VIDEO_PLAYBOOK if x["country"] == selected_country)

    # Selected Country Deep-Dive Card
    roots_li = "".join([f"<li style='margin-bottom:4px;'>{html.escape(r)}</li>" for r in item["root_causes"]])
    _render_html(f"""
    <div style="background: linear-gradient(135deg, rgba(9, 34, 43, 0.94), rgba(14, 47, 59, 0.92)); border: 1.5px solid #00F0FF; border-radius: 12px; padding: 16px 18px; margin-top: 8px; margin-bottom: 12px;">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; border-bottom: 1px solid rgba(24,174,187,0.3); padding-bottom: 10px; margin-bottom: 12px;">
            <div>
                <div style="font-size: 16.5px; font-weight: 800; color: #FFFFFF;">{html.escape(item['country'])} — {html.escape(item['video_title'])}</div>
                <div style="font-size: 12px; color: #94A3B8; margin-top: 3px;">
                    📊 Excel Gerçek: <b style="color:#00F0FF;">{item['excel_cases']} vaka</b> • 🎯 Kapasite: <b style="color:#FFA34D;">{item['capacity_score']}/100 ({html.escape(item['capacity_label'])})</b>
                </div>
            </div>
            <span style="background: rgba(245, 130, 31, 0.2); border: 1px solid #F5821F; color: #FFA34D; font-size: 11px; padding: 4px 10px; border-radius: 6px; font-weight: 700;">
                🔑 Kök Neden: {html.escape(item['root_cause_cluster'])}
            </span>
        </div>

        <div style="background: rgba(5, 19, 25, 0.65); border: 1px solid rgba(0, 240, 255, 0.25); border-radius: 8px; padding: 11px 14px; margin-bottom: 12px; font-size: 12.4px; color: #E2E8F0;">
            <div style="font-weight: 800; color: #00F0FF; margin-bottom: 5px;">🧭 Bu Ülkeden Hastalar Neden GEN-ART Ankara'ya Geliyor? (Geliş Kök Nedenleri)</div>
            <ul style="margin: 0; padding-left: 18px; line-height: 1.55;">{roots_li}</ul>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; font-size: 12.3px; line-height: 1.55;">
            <div style="background: rgba(127, 29, 29, 0.25); border: 1px solid rgba(248, 113, 113, 0.45); border-left: 4px solid #EF4444; border-radius: 8px; padding: 12px 14px;">
                <div style="color: #FCA5A5; font-weight: 800; margin-bottom: 5px;">📉 GELMEZSE / ERTELERSE NE KAYBEDER? (Loss Framing)</div>
                <div style="color: #FEE2E2;">{html.escape(item['what_they_lose'])}</div>
            </div>
            <div style="background: rgba(6, 78, 59, 0.28); border: 1px solid rgba(52, 211, 153, 0.45); border-left: 4px solid #10B981; border-radius: 8px; padding: 12px 14px;">
                <div style="color: #6EE7B7; font-weight: 800; margin-bottom: 5px;">✅ GEN-ART ANKARA'DA NE KAZANIR? (Klinik Çözüm)</div>
                <div style="color: #ECFDF5;">{html.escape(item['what_they_gain'])}</div>
            </div>
        </div>

        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; font-size: 11.8px; color: #CBD5E1; background: rgba(5, 19, 25, 0.55); border-radius: 8px; padding: 10px 12px; margin-bottom: 10px;">
            <div><b style="color:#00F0FF;">📱 Platform:</b><br/>{html.escape(item['platform'])}</div>
            <div><b style="color:#FFA34D;">🕒 En İyi Yayın Saati (TSİ):</b><br/>{html.escape(item['best_time_tsi'])}</div>
            <div><b style="color:#6EE7B7;">🗣️ Dil &amp; Altyazı:</b><br/>{html.escape(item['language'])}</div>
        </div>

        <div style="font-size: 12.2px; color: #E2E8F0; line-height: 1.55;">
            <b style="color:#FFA34D;">🎬 0–3 sn Kayıp Kancası (Hook):</b> <i>"{html.escape(item['hook_3s'])}"</i><br/>
            <b style="color:#00F0FF;">🎞️ Görsel &amp; B-Roll Notu:</b> {html.escape(item['visual_broll'])}<br/>
            <b style="color:#6EE7B7;">🎙️ Chris Voss Kapanış Sorusu:</b> <i>"{html.escape(item['voss_cta'])}"</i>
        </div>
    </div>
    """)

    st.markdown("**📝 Saniye Saniye Hazır 45 Saniyelik Video Senaryosu (Tek Tıkla Kopyalayın):**")
    st.code(item["script_45s"], language="markdown")

    # 1-Click Action Buttons
    b1, b2, b3 = st.columns([1.6, 1.5, 1.3])
    with b1:
        if st.button("🎬 Modül 12 (Video Retention & Kurgu Analizi)'ye Aktar", key=f"{key_prefix}_send_m12", use_container_width=True, type="primary"):
            st.session_state["pending_dop_hook"] = item["hook_3s"]
            st.session_state["pending_dop_script"] = item["script_45s"]
            st.session_state["current_module"] = "🎬 12. Video Retention & Kurgu Analizi"
            st.rerun()
    with b2:
        if st.button("💼 LinkedIn Yorum Stüdyosuna Aktar", key=f"{key_prefix}_send_li", use_container_width=True):
            st.session_state["li_post_draft_input"] = f"{item['video_title']}\n\n{item['what_they_lose']}\n\n{item['what_they_gain']}\n\nGEN-ART — Bilimin ışığında, geleceğe umutla."
            st.success("✅ Video özeti '💼 LinkedIn Yorum Öneri Üreticisi' sekmesindeki kutuya aktarıldı!")
    with b3:
        export_df = pd.DataFrame([
            {
                "Ülke": x["country"],
                "Excel Vaka": x["excel_cases"],
                "Pazar Kapasitesi (0-100)": x["capacity_score"],
                "Geliş Kök Nedeni": x["root_cause_cluster"],
                "Ne Kaybeder? (Loss)": x["what_they_lose"],
                "Ne Kazanır? (Gain)": x["what_they_gain"],
                "Video Başlığı": x["video_title"],
                "0-3 sn Kanca": x["hook_3s"],
                "45 sn Senaryo": x["script_45s"],
                "Platform": x["platform"],
                "Yayın Saati (TSİ)": x["best_time_tsi"],
                "Dil": x["language"]
            }
            for x in COUNTRY_VIDEO_PLAYBOOK
        ])
        st.download_button(
            "📥 12 Ülke Video Planını İndir (.CSV)",
            data=export_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="GEN_ART_Ulke_Kapasite_Kok_Neden_Video_Onerileri.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"{key_prefix}_dl_csv"
        )

    # Full 12-Country Comparison Matrix Table
    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    st.markdown("#### 📋 Tüm 12 Öncelikli Pazar — Kapasite, Geliş Kök Nedeni, Ne Kaybeder? & Video Özeti")
    filtered_rows = [
        x for x in COUNTRY_VIDEO_PLAYBOOK
        if root_filter == "Tümü" or x["root_cause_cluster"] == root_filter
    ]
    summary_df = pd.DataFrame([
        {
            "Ülke": x["country"],
            "Excel Vaka": x["excel_cases"],
            "Kapasite": f"{x['capacity_score']}/100",
            "Geliş Kök Nedeni": x["root_cause_cluster"],
            "📉 Ne Kaybeder? (Loss)": x["what_they_lose"],
            "🎬 Önerilen Video Başlığı": x["video_title"],
            "🕒 Yayın Saati (TSİ)": x["best_time_tsi"]
        }
        for x in filtered_rows
    ])
    st.dataframe(summary_df, use_container_width=True, hide_index=True)
