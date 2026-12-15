"""
GEN-ART Global Patient Intelligence - Blog & Content SEO Strategy Module
Includes live sector audit of Turkish & Cyprus IVF competitor blogs
and actionable, multilingual SEO blog roadmap for GEN-ART & Mikrogen Lab.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.components import render_kpi_card
from utils.loss_voss_framework import render_loss_and_voss_section


def _render_html(html_str: str):
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


# Real Web-Audited Competitor Blog Benchmarks (Dec 2026 Audit)
COMPETITOR_BLOG_AUDIT = [
    {
        "competitor": "Bahçeci Sağlık Grubu",
        "domain": "bahceci.com / bahceci.com/en",
        "city": "İstanbul (Bakü & Tiflis şubeli)",
        "blog_maturity": "Çok Yüksek (9/10)",
        "multilingual_seo": "Türkçe + İngilizce + Arapça + Boşnakça",
        "core_topics": "7 Aşamada Tüp Bebek Rehberi, 'IVF at Home' Yurt Dışı Hazırlık Rehberi, Erkek İnfertilitesi, Rahim Dinlendirme, Mitoscore, Yapay Zeka Sperm Seçimi, ERA Testi.",
        "strong_point": "Çok kategorili düzenli blog mimarisi ve yurt dışı hastaların kendi ülkelerinde ön test yaptırıp gelmesini anlatan 'IVF at Home' rehberleri yüksek organik trafik toplar.",
        "content_gap": "İçerikler genel hastane düzeyinde; derin tek gen hastalıkları (PGT-M), PGT-HLA veya tek seyahatte taze transfer (17 Gün Express NGS) hızını kanıtlayan teknik içerik yok. Almanca (DE) yasal karşılaştırma eksik.",
        "genart_counter": "GEN-ART, 'IVF at Home' konseptini bir üst seviyeye taşıyıp '17 Günde Tek Seyahatte Express NGS Taze Transfer: İstanbul'da 2 Kez Uçmaya Son' pillar rehberiyle Bahçeci trafiğini yakalamalı.",
        "score_seo": 90,
        "score_genetics": 55,
        "score_intl": 85
    },
    {
        "competitor": "Memorial Sağlık Grubu (Prof. Dr. Semra Kahraman)",
        "domain": "memorial.com.tr / tupbebek-genetik.com",
        "city": "İstanbul (Şişli / Ataşehir)",
        "blog_maturity": "Çok Yüksek (9.5/10)",
        "multilingual_seo": "Türkçe + İngilizce + Rusça + Arapça (Kısmi)",
        "core_topics": "Sağlık Kütüphanesi (Tüp Bebek, Androloji, Üreme Genetiği), İleri Anne Yaşı, Tekrarlayan Başarısızlık, Adenomyozis, Uterin Septum, IMSI, Mikro-TESE, AI Embriyo Skorlama, PGT/PGD.",
        "strong_point": "Dev hastane domain otoritesi + ayrı bir niş domain (tupbebek-genetik.com) kullanımı sayesinde 'tekrarlayan tüp bebek başarısızlığı' ve 'PGT' aramalarında üst sıralarda yer alır.",
        "content_gap": "Akademik ama mesafeli kurumsal dil. Şeffaf kalış süresi / bütçe optimizasyonu (tek seyahat vs çift seyahat €3.000+ tasarruf) ve Ankara sakinliği/erişilebilirliği yok.",
        "genart_counter": "Prof. Dr. Volkan Baltacı + Mikrogen Genetik Uzmanı çift imzalı, akademik kaynaklı ama hasta dostu rehberlerle Memorial'ın zorlu vaka ve genetik aramalarına doğrudan rakip olunmalı.",
        "score_seo": 95,
        "score_genetics": 80,
        "score_intl": 80
    },
    {
        "competitor": "Acıbadem Sağlık Grubu",
        "domain": "acibadem.com.tr (Sağlık Rehberi / Hayat)",
        "city": "İstanbul / Bodrum / Bursa",
        "blog_maturity": "Çok Yüksek (9/10)",
        "multilingual_seo": "Türkçe + İngilizce + Rusça + Bulgarca + Arapça",
        "core_topics": "Tüp Bebek Nedir?, Tüp Bebekte Beslenme, Transfer Sonrası Yatmak Gerekir mi?, Embriyoskop, RI Witness RFID Güvenlik Sistemi, Yumurtalık PRP.",
        "strong_point": "Yüksek arama hacimli temel hasta kaygılarına ('transfer sonrası beslenme', 'yatak istirahati miti', 'embriyo karışma korkusu / RI Witness') yanıt veren güçlü ansiklopedik trafik.",
        "content_gap": "Üst huni (top-of-funnel) genel bilgi ağırlıklı; uluslararası genetik hasta (PGT-M, SMA, Talasemi, akraba evliliği taraması, Almanya PGT-A yasağı) için yüksek dönüşümlü derinlik zayıf.",
        "genart_counter": "Acıbadem'in 'RI Witness' güvenlik içeriklerine karşı GEN-ART'ın 'Dijital Kriyo İzlenebilirlik + Aynı Binada Mikrogen Akredite Genetik Laboratuvarı' şeffaflık makaleleri öne çıkarılmalı.",
        "score_seo": 92,
        "score_genetics": 50,
        "score_intl": 78
    },
    {
        "competitor": "Anatolia Tüp Bebek (Prof. Dr. Hakan Yaralı)",
        "domain": "anatoliatupbebek.com.tr",
        "city": "Ankara (Çankaya - Doğrudan Yerel Rakip)",
        "blog_maturity": "Orta-Yüksek (7.5/10)",
        "multilingual_seo": "Türkçe + İngilizce + İtalyanca",
        "core_topics": "Tüp Bebek Öncesi Merak Edilenler (Akdeniz Beslenmesi, Vitamin, Cinsel Perhiz), Gün Gün Tedavi Süreci, Ca-İonofor, 'Etkinliği Kanıtlanmamış Tedaviler (Scratching Eleştirisi)'.",
        "strong_point": "Kanıta dayalı tıp (evidence-based) tonu ve gereksiz test/uygulamaları eleştiren dürüst hekim dili, özellikle eğitimli Türk ve Avrupalı hastalarda yüksek güven oluşturuyor.",
        "content_gap": "Genetik testlerde muhafazakar; yerinde genetik Ar-Ge (EmbryoSeq, PGT-M, PGT-HLA, WES) içeriği yok. Arapça (Irak/Körfez) ve Azerice/Rusça uluslararası blog tarafı çok zayıf.",
        "genart_counter": "Anatolia'nın kanıta dayalı güven dilini benimseyip, buna Mikrogen'in bilimsel NGS/PGT-M/Sperm DNA Hasarı (ROS) otoritesini ve Irak/Almanya/Azerbaycan dillerini ekleyin.",
        "score_seo": 74,
        "score_genetics": 45,
        "score_intl": 65
    },
    {
        "competitor": "Gürgan Clinic (Prof. Dr. Timur Gürgan)",
        "domain": "gurganclinic.com (+ YouTube / Haber Portalları)",
        "city": "Ankara (Çankaya - Doğrudan Yerel Rakip)",
        "blog_maturity": "Düşük-Orta (4.5/10 — Site İçi Zayıf)",
        "multilingual_seo": "Ağırlıklı Türkçe (3. parti portallar & YouTube)",
        "core_topics": "Balanslama Tekniği, Kumulüs Ko-Kültür, Mikroçip Sperm Seçimi, Yapay Zeka, Düşük Yumurta Rezervi, Başarısız Deneme Sonrası Ne Yapmalı?",
        "strong_point": "Kişisel hekim markası, TV/Anadolu Ajansı PR'ı ve 'Balanslama' gibi akılda kalıcı konsept isimleriyle sosyal medyada ve haber aramalarında görünürlük sağlıyor.",
        "content_gap": "Kendi alan adında düzenli, yapılandırılmış ve çok dilli bir SEO blog dizini çok zayıf; organik trafik Doktorsitesi ve haber sitelerine kaçıyor.",
        "genart_counter": "Ankara yerel ve Azerbaycan/CIS aramalarında 'genart.com.tr/blog' altında düzenli, yapılandırılmış, kendi domaininde otorite biriktiren kalıcı içerik merkezi kurun.",
        "score_seo": 45,
        "score_genetics": 40,
        "score_intl": 35
    },
    {
        "competitor": "Medicana / Jinemed / Eurofertil",
        "domain": "medicana.com.tr / jinemed.com.tr / eurofertil.com",
        "city": "İstanbul / Ankara / İzmir",
        "blog_maturity": "Orta-Yüksek (7/10)",
        "multilingual_seo": "Türkçe + Temel İngilizce/Arapça",
        "core_topics": "Transfer Sonrası Kasık Ağrısı, İmplantasyon (Tutunma) Kanaması, Aşılama (IUI) vs Tüp Bebek Farkı, Antioksidan Beslenme, Yumurtalık PRP.",
        "strong_point": "Semptom ve tedavi sonrası kaygı aramalarından ('transfer sonrası 5. gün kanama normal mi?') çok yüksek hacimli uzun kuyruk (long-tail) organik trafik çekerler.",
        "content_gap": "Birbirinin kopyası jenerik içerikler; klinik farklılaşma, genetik derinlik ve uluslararası hasta yolculuğu/vize/uçuş rehberleri neredeyse yok.",
        "genart_counter": "Yüksek hacimli semptom sorularını 'GEN-ART Uzman Yanıtlıyor' kısa FAQ serisiyle yakalayıp, yazı içinden Genetik & Tekrarlayan Başarısızlık pillar sayfalarına link verin.",
        "score_seo": 70,
        "score_genetics": 35,
        "score_intl": 45
    },
    {
        "competitor": "Kıbrıs Merkezleri (Dünya IVF / Cyprus IVF)",
        "domain": "dunyaivf.com / cyprusivf.net",
        "city": "KKTC (Lefkoşa / Girne — Bölgesel Dolaylı Rakip)",
        "blog_maturity": "Yüksek (8/10 — İngilizce/Uluslararası Odaklı)",
        "multilingual_seo": "İngilizce + Almanca + Türkçe + Arapça",
        "core_topics": "PGT & Blastocyst 5-Day Culture, IVF Abroad Packages, Advanced Age Success, Gender Selection, Egg Donation.",
        "strong_point": "Yurt dışı hastanın doğrudan aradığı 'IVF cost abroad', 'PGT-A NGS Europe alternative' gibi yüksek satın alma niyetli (commercial intent) İngilizce/Almanca içeriklerde çok agresifler.",
        "content_gap": "Donasyon ve cinsiyet seçimi algısı nedeniyle kendi biyolojik embriyosuyla etik, T.C. Sağlık Bakanlığı ruhsatlı (ST-0625) ileri genetik merkez arayan çiftlere güven veremiyorlar.",
        "genart_counter": "İngilizce ve Almanca bloglarda 'Ethical, Ministry-Licensed (ST-0625) Biological IVF & In-House NGS Genetics in Ankara vs. EU Restrictions' mesajıyla yüksek nitelikli hastaları çekin.",
        "score_seo": 82,
        "score_genetics": 60,
        "score_intl": 92
    }
]


# Actionable 20-Article Multilingual Blog & SEO Roadmap for GEN-ART
GENART_BLOG_RECOMMENDATIONS = [
    # Pillar 1: 17 Gün Express NGS & Tek Seyahat (Unique White Space)
    {
        "priority": "P1 - Kritik",
        "pillar": "17 Gün Express NGS & Seyahat",
        "market": "🇩🇪 Almanya (DE/TR)",
        "language": "Almanca + Türkçe",
        "title": "Almanya'da PGT-A Yasal Kısıtlamaları (Embryonenschutzgesetz) ve Ankara'da 17 Günde Express NGS ile Tek Seyahatte Taze Transfer Rehberi",
        "target_keyword": "Präimplantationsdiagnostik Türkei / PGT-A IVF Ankara / Almanya tüp bebek genetik",
        "intent": "Yüksek Satın Alma Niyeti (Commercial)",
        "beats_competitor": "Bahçeci, Memorial & Kıbrıs",
        "cta_hook": "WhatsApp'ta Almanca/Türkçe Ön Dosya Değerlendirmesi + 17 Gün Seyahat Takvimi PDF"
    },
    {
        "priority": "P1 - Kritik",
        "pillar": "17 Gün Express NGS & Seyahat",
        "market": "🇬🇧🇺🇸 Avrupa & ABD (EN)",
        "language": "İngilizce (EN)",
        "title": "Why Fly Twice for PGT-A? How In-House Express NGS Delivers Fresh Embryo Transfer in One 17-Day Trip to Ankara (Save €3,000+)",
        "target_keyword": "IVF PGT-A Turkey single trip / Express NGS fresh transfer Ankara / IVF cost Turkey vs USA",
        "intent": "Yüksek Satın Alma Niyeti (Commercial)",
        "beats_competitor": "Bahçeci (IVF at Home) & Memorial EN",
        "cta_hook": "İnteraktif 17 Günlük Ankara Tedavi & Kalış Hesaplayıcısı CTA"
    },
    {
        "priority": "P1 - Kritik",
        "pillar": "17 Gün Express NGS & Seyahat",
        "market": "🇮🇶 Irak & Körfez (AR)",
        "language": "Arapça (AR - Irak/Körfez)",
        "title": "علاج أطفال الأنابيب مع الفحص الجيني السريع (Express NGS) في أنقرة خلال 17 يوماً فقط: دليلك الشامل من بغداد وأربيل",
        "target_keyword": "أطفال الأنابيب في أنقرة / الفحص الجيني للأجنة تركيا / علاج العقم تركيا للعراقيين",
        "intent": "Yüksek Satın Alma Niyeti (Commercial)",
        "beats_competitor": "Bahçeci AR & Medicana",
        "cta_hook": "Arapça Koordinatör WhatsApp Hattı + ST-0625 48 Saat Medikal Vize Davetiyesi"
    },
    {
        "priority": "P1 - Kritik",
        "pillar": "17 Gün Express NGS & Seyahat",
        "market": "🇦🇿 Azerbaycan & CIS (AZ/RU)",
        "language": "Azerice + Rusça",
        "title": "Bakıdan Ankaraya 2 Saatlıq Uçuşla 17 Gündə Genetik Testli (NGS) Süni Mayalanma: Vizasız və Tək Səfərlə Müalicə Bələdçisi",
        "target_keyword": "Ankarada süni mayalanma / PGT genetik test Türkiyə / ЭКО с ПГТ в Анкаре",
        "intent": "Yüksek Satın Alma Niyeti (Commercial)",
        "beats_competitor": "Bahçeci Bakü & Gürgan Clinic",
        "cta_hook": "Kimlikle Vizesiz Geliş Kontrol Listesi & Bakü-ESB Direkt Uçuş Planlayıcı"
    },
    {
        "priority": "P1 - Kritik",
        "pillar": "17 Gün Express NGS & Seyahat",
        "market": "🇹🇷 Türkiye & Diaspora (TR)",
        "language": "Türkçe (TR)",
        "title": "Ankara mı İstanbul mu? Tüp Bebek Tedavisinde Stres (Kortizol), Ulaşım, Konaklama ve Yerinde Genetik Laboratuvar Karşılaştırması",
        "target_keyword": "Ankara tüp bebek merkezi / Ankara mı İstanbul mu tüp bebek / yerinde genetik lab IVF",
        "intent": "Karşılaştırma (Comparison)",
        "beats_competitor": "Bahçeci, Memorial & Acıbadem (İstanbul)",
        "cta_hook": "Ankara vs. İstanbul Maliyet & Konfor Karşılaştırma Tablosu"
    },

    # Pillar 2: Mikrogen İleri Genetik & PGT-M / PGT-HLA Otoritesi
    {
        "priority": "P1 - Kritik",
        "pillar": "PGT & İleri Genetik (Mikrogen)",
        "market": "🇮🇶 Irak & Körfez (AR)",
        "language": "Arapça + Türkçe",
        "title": "Akraba Evliliklerinde Sağlıklı Bebek: Talasemi, SMA ve Orak Hücreli Anemi İçin PGT-M (Tek Gen) ve WES Taşıyıcılık Taraması",
        "target_keyword": "فحص الأمراض الوراثية قبل الزراعة / akraba evliliği PGT-M / SMA tüp bebek Ankara",
        "intent": "Yüksek Niyetli Klinik Arama",
        "beats_competitor": "Tüm Rakipler (Mikrogen Tek Çatı Avantajı)",
        "cta_hook": "Ücretsiz Genetik Rapor Ön İncelemesi (Mikrogen Genetik Uzmanı)"
    },
    {
        "priority": "P1 - Kritik",
        "pillar": "PGT & İleri Genetik (Mikrogen)",
        "market": "🇹🇷 Türkiye & Diaspora (TR)",
        "language": "Türkçe + İngilizce",
        "title": "PGT-A, PGT-M, PGT-SR ve PGT-HLA Arasındaki Farklar Nelerdir? Hangi Çifte Hangi Genetik Test Gerekir? (2026 Kılavuzu)",
        "target_keyword": "PGT-A PGT-M farkı / PGT-HLA kardeş kurtarıcı bebek / NGS embriyo biyopsisi",
        "intent": "Otorite Pillar Rehber",
        "beats_competitor": "Memorial (tupbebek-genetik.com) & Anatolia",
        "cta_hook": "Mikrogen Genetik Panel Seçici & Uzman Danışmanlık Formu"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "PGT & İleri Genetik (Mikrogen)",
        "market": "🇬🇧🇺🇸 Avrupa & ABD (EN)",
        "language": "İngilizce (EN)",
        "title": "PGT-HLA (Savior Sibling IVF) in Turkey: Legal Framework, Timeline, and In-House Molecular Genetics at GEN-ART & Mikrogen",
        "target_keyword": "PGT-HLA Turkey / savior sibling IVF Ankara / single gene PGT-M Europe",
        "intent": "Niş Yüksek Değerli Vaka",
        "beats_competitor": "Memorial & Kıbrıs Merkezleri",
        "cta_hook": "Hematoloji & Genetik Kurul Ön Değerlendirme Talebi"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "PGT & İleri Genetik (Mikrogen)",
        "market": "🇩🇪 Almanya (DE/TR)",
        "language": "Almanca (DE)",
        "title": "EmbryoSeq & Modernes NGS: Wie hausinterne Genetiklabore Fehlgeburten bei Frauen über 37 Jahren drastisch senken",
        "target_keyword": "IVF über 37 Jahre Türkei / NGS Embryonentest Ankara / wiederholte Fehlgeburten PGT-A",
        "intent": "Bilimsel Güven & İkna",
        "beats_competitor": "Kıbrıs & Almanya Klinikleri",
        "cta_hook": "Prof. Dr. Volkan Baltacı ile Online İkinci Görüş (Second Opinion)"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "PGT & İleri Genetik (Mikrogen)",
        "market": "🇹🇷 Türkiye & Diaspora (TR)",
        "language": "Türkçe (TR)",
        "title": "Mozaik Embriyo Transfer Edilir mi? NGS Genetik Sonuçlarını Okuma Rehberi ve Güncel ESHRE Kılavuzları",
        "target_keyword": "mozaik embriyo transferi / NGS sonucu nasıl okunur / genetik testli embriyo",
        "intent": "İkinci Görüş (Second Opinion)",
        "beats_competitor": "Memorial & Anatolia",
        "cta_hook": "Mevcut PGT Raporunuzu Yükleyin — Genetik Uzmanımız Yorumlasın"
    },

    # Pillar 3: Tekrarlayan Başarısızlık & İleri Androloji
    {
        "priority": "P1 - Kritik",
        "pillar": "Tekrarlayan Başarısızlık & Erkek Faktörü",
        "market": "🇹🇷 Türkiye & Diaspora (TR)",
        "language": "Türkçe + Arapça",
        "title": "Tekrarlayan Tüp Bebek Başarısızlığı Neden Olur? 3+ Başarısız Denemede Bakılması Gereken 7 Kritik Genetik ve Androlojik Test",
        "target_keyword": "tekrarlayan tüp bebek başarısızlığı Ankara / 3 kez tutmayan tüp bebek / sperm DNA hasarı",
        "intent": "Yüksek Niyetli Klinik Arama",
        "beats_competitor": "Memorial, Gürgan & Bahçeci",
        "cta_hook": "Önceki Siklus Epikrizinizi Gönderin — 24 Saatte Hekim Değerlendirmesi"
    },
    {
        "priority": "P1 - Kritik",
        "pillar": "Tekrarlayan Başarısızlık & Erkek Faktörü",
        "market": "🇮🇶 Irak & Körfez (AR)",
        "language": "Arapça + İngilizce",
        "title": "Azospermi ve Şiddetli Erkek Kısırlığında Mikro-TESE, Sperm DNA Hasarı (ROS) ve Genetik Y-Kromozom Mikrodelesyon Analizi",
        "target_keyword": "علاج انعدام الحيوانات المنوية تركيا / Micro-TESE Ankara / sperm DNA fragmentation ROS",
        "intent": "Yüksek Niyetli Klinik Arama",
        "beats_competitor": "Bahçeci & Memorial Androloji",
        "cta_hook": "Androloji & Genetik Ortak Konsey Değerlendirmesi"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "Tekrarlayan Başarısızlık & Erkek Faktörü",
        "market": "🇹🇷 Türkiye & Diaspora (TR)",
        "language": "Türkçe (TR)",
        "title": "Tüp Bebekte Bilimsel Olarak Kanıtlanmış Yöntemler vs. Popüler Ama Kanıtsız 'Add-On' Uygulamalar (Dürüst Hekim Rehberi)",
        "target_keyword": "tüp bebek kanıta dayalı tıp / rahim çizdirme işe yarar mı / tüp bebek PRP gerçekleri",
        "intent": "Otorite & Güven İnşası",
        "beats_competitor": "Anatolia (doğrudan hamle) & Gürgan",
        "cta_hook": "Kişiye Özel Kanıta Dayalı Protokol Planlama"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "Tekrarlayan Başarısızlık & Erkek Faktörü",
        "market": "🇬🇧🇺🇸 Avrupa & ABD (EN)",
        "language": "İngilizce (EN)",
        "title": "Low AMH & Diminished Ovarian Reserve Over 38: Realistic Protocol Design, Embryo Pooling, and Genetic Screening in Ankara",
        "target_keyword": "low AMH IVF Turkey / diminished ovarian reserve embryo pooling Ankara",
        "intent": "Yüksek Niyetli Klinik Arama",
        "beats_competitor": "Memorial & Kıbrıs",
        "cta_hook": "AMH & FSH Değerlerinizle Ön Görüşme Planlayın"
    },

    # Pillar 4: Hasta Soruları, Şeffaflık & Dönüşüm Trafiği (Top/Mid Funnel)
    {
        "priority": "P1 - Kritik",
        "pillar": "Hasta Soruları, Lojistik & Güven",
        "market": "🇬🇧🇺🇸 Avrupa & ABD (EN)",
        "language": "İngilizce + Almanca + Arapça",
        "title": "Before You Fly to Ankara: Complete Pre-Arrival Blood Test & Ultrasound Checklist (Do Your Prep Tests at Home)",
        "target_keyword": "tests required before IVF Turkey / pre-IVF checklist international patients",
        "intent": "Hazırlık & Dönüşüm (Mid-Funnel)",
        "beats_competitor": "Bahçeci ('IVF at Home')",
        "cta_hook": "İndirilebilir PDF Ön Test Listesi (GEN-ART Resmi Excel Protokolü)"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "Hasta Soruları, Lojistik & Güven",
        "market": "🇹🇷 Türkiye & Diaspora (TR)",
        "language": "Türkçe (TR)",
        "title": "Embriyo Transferi Sonrası Gün Gün Belirtiler, Tutunma Kanaması ve Yatak İstirahati Miti: Bilim Ne Diyor?",
        "target_keyword": "embriyo transferi sonrası belirtiler / tutunma kanaması ne zaman olur / transfer sonrası yatmak",
        "intent": "Yüksek Hacimli Organik Trafik",
        "beats_competitor": "Acıbadem, Medicana & Eurofertil",
        "cta_hook": "Transfer Sonrası 12 Günlük Takip Rehberi + Koordinatör Desteği"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "Hasta Soruları, Lojistik & Güven",
        "market": "🇹🇷 Türkiye & Diaspora (TR)",
        "language": "Türkçe (TR)",
        "title": "Tüp Bebek Laboratuvarında Güvenlik: Embriyoların Karışma İhtimali Var mı? Dijital İzlenebilirlik ve Kriyo Tank Güvenliği",
        "target_keyword": "tüp bebekte embriyo karışır mı / dijital izlenebilirlik IVF laboratuvarı",
        "intent": "Güven & İtiraz Giderme",
        "beats_competitor": "Acıbadem (RI Witness)",
        "cta_hook": "GEN-ART & Mikrogen Laboratuvar Sanal Turu Videosu"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "Hasta Soruları, Lojistik & Güven",
        "market": "🇦🇿 Azerbaycan & CIS (AZ/RU)",
        "language": "Rusça + Azerice",
        "title": "ЭКО в Турции (Анкара) для пациентов из Азербайджана, Казахстана и Узбекистана: Цены, Виза, Перелёт в ESB и Генетика",
        "target_keyword": "ЭКО в Турции Анкара цены / клиника ЭКО Анкара отзывы / ПГТ в Турции",
        "intent": "Yüksek Satın Alma Niyeti (Commercial)",
        "beats_competitor": "Acıbadem RU & Bahçeci",
        "cta_hook": "Rusça/Azerice Hasta Koordinatörü ile Ücretsiz Ön Görüşme"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "Hasta Soruları, Lojistik & Güven",
        "market": "🇩🇪 Almanya (DE/TR)",
        "language": "Türkçe + Almanca",
        "title": "Avrupa'dan Tüp Bebek İçin Türkiye'ye Gelirken Vize, Sağlık Turizmi Yetki Belgesi (ST-0625) ve Yasal Haklarınız",
        "target_keyword": "sağlık turizmi yetki belgesi tüp bebek / Türkiye tüp bebek güvenilir klinik nasıl seçilir",
        "intent": "Güven & Mevzuat Doğrulama",
        "beats_competitor": "Kıbrıs & Merdiven Altı Acenteler",
        "cta_hook": "ST-0625 Resmi Yetki Doğrulama + Ücretsiz Online Konsültasyon"
    },
    {
        "priority": "P2 - Yüksek",
        "pillar": "Hasta Soruları, Lojistik & Güven",
        "market": "🇹🇷 Türkiye & Diaspora (TR)",
        "language": "Türkçe (TR)",
        "title": "Tüp Bebek Öncesi 90 Günlük Beslenme, D Vitamini, Folat ve Sperm/Yumurta Kalitesi Hazırlık Programı",
        "target_keyword": "tüp bebek öncesi beslenme / yumurta kalitesi nasıl artar / sperm kalitesi artırma",
        "intent": "Yüksek Hacimli Organik Trafik",
        "beats_competitor": "Acıbadem, Anatolia & Medicana",
        "cta_hook": "90 Günlük Hazırlık Rehberi + Online Ön Değerlendirme"
    }
]


def render_blog_seo_strategy():
    """Renders Tab 8 of Module 4: Competitor Blog Audit + GEN-ART Blog & Content SEO Roadmap."""
    _render_html("""
    <div class="section-card">
        <div class="section-header">
            <span>📝 Sektörel Rakip Blog İstihbaratı & GEN-ART İçerik / SEO Stratejisi</span>
            <span class="tag">Canlı Web Denetimi (7 Rakip Grup + 20 Blog Önerisi)</span>
        </div>
        <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
            Türkiye ve KKTC'deki başlıca tüp bebek &amp; genetik merkezlerinin (<b>Bahçeci, Memorial, Acıbadem, Anatolia, Gürgan, Medicana/Jinemed, Kıbrıs</b>) gerçek blog yapıları ve SEO stratejileri incelenerek; <b>GEN-ART &amp; Mikrogen</b> için yüksek dönüşümlü, çok dilli (TR / DE / AR / EN / AZ-RU) blog yol haritası oluşturulmuştur.
        </div>
    </div>
    """)

    # Top KPI Summary
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("İncelenen Rakip Blogu", "7 Büyük Grup", "Bahçeci, Memorial, Acıbadem, Anatolia...", icon="🕵️", is_highlight=True)
    with k2:
        render_kpi_card("En Büyük Rakip Boşluğu", "17 Gün NGS", "Yerinde Genetik + Tek Seyahat İçeriği Yok", icon="👑", is_highlight=True)
    with k3:
        render_kpi_card("Önerilen Blog Planı", "20 Makale", "5 Hedef Dil • 4 İçerik Sütunu (90 Gün)", icon="📝")
    with k4:
        render_kpi_card("Önerilen Yayın Ritmi", "Haftada 2 Yazı", "1 Pillar (Derin) + 1 Çok Dilli Cluster", icon="🚀")

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # Sub-tabs inside Blog & SEO Strategy for clean navigation
    sub_audit, sub_whitespace, sub_roadmap, sub_eeat = st.tabs([
        "🕵️ 1. Rakip Blog Analiz Raporu (7 Grup)",
        "👑 2. GEN-ART'ın 4 İçerik Boşluğu (White Space)",
        "📅 3. GEN-ART Blog Öneri Kütüphanesi (20 Makale)",
        "✅ 4. Medikal SEO, E-E-A-T & ST-0625 Yayın Standartları"
    ])

    # ==========================================================
    # SUB-TAB 1: COMPETITOR BLOG AUDIT
    # ==========================================================
    with sub_audit:
        # Comparative Radar / Grouped Bar Chart
        comp_labels = [c["competitor"].split("(")[0].strip() for c in COMPETITOR_BLOG_AUDIT] + ["GEN-ART (Hedef Konum)"]
        seo_scores = [c["score_seo"] for c in COMPETITOR_BLOG_AUDIT] + [90]
        gen_scores = [c["score_genetics"] for c in COMPETITOR_BLOG_AUDIT] + [98]
        intl_scores = [c["score_intl"] for c in COMPETITOR_BLOG_AUDIT] + [94]

        fig_blog = go.Figure()
        fig_blog.add_trace(go.Bar(name="Genel Blog SEO Olgunluğu", x=comp_labels, y=seo_scores, marker_color="#00F0FF"))
        fig_blog.add_trace(go.Bar(name="İleri Genetik / PGT-M Derinliği", x=comp_labels, y=gen_scores, marker_color="#10B981"))
        fig_blog.add_trace(go.Bar(name="Çok Dilli Uluslararası Seyahat SEO", x=comp_labels, y=intl_scores, marker_color="#F5821F"))
        fig_blog.update_layout(
            title="Rakip Blogların İçerik Gücü Kıyaslaması vs. GEN-ART Hedef Konumu (0-100)",
            barmode="group",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#CBD5E1", size=11),
            height=340,
            margin=dict(l=10, r=10, t=40, b=40),
            yaxis=dict(range=[0, 108], gridcolor="rgba(24, 174, 187, 0.15)"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_blog, use_container_width=True, key="blog_comp_comparison_chart")

        # Filter & Export bar
        fc1, fc2 = st.columns([2, 1])
        with fc1:
            audit_search = st.text_input(
                "🔍 Rakip Bloglarında Ara:",
                placeholder="Örn: Bahçeci, Anatolia, PGT, PRP, Arapça, IVF at Home...",
                key="blog_audit_search"
            )
        with fc2:
            audit_df = pd.DataFrame([{
                "Rakip": c["competitor"],
                "Domain": c["domain"],
                "Şehir": c["city"],
                "Blog Olgunluğu": c["blog_maturity"],
                "Diller": c["multilingual_seo"],
                "Öne Çıkan Konular": c["core_topics"],
                "Güçlü Yönü": c["strong_point"],
                "İçerik Boşluğu / Zayıf Yönü": c["content_gap"],
                "GEN-ART Karşı Hamlesi": c["genart_counter"]
            } for c in COMPETITOR_BLOG_AUDIT])
            st.markdown("<div style='height: 26px;'></div>", unsafe_allow_html=True)
            st.download_button(
                "📥 Rakip Blog Raporunu İndir (.CSV)",
                data=audit_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="GEN_ART_Rakip_Blog_Analiz_Raporu.csv",
                mime="text/csv",
                use_container_width=True,
                key="dl_blog_audit_csv"
            )

        filtered_audit = COMPETITOR_BLOG_AUDIT
        if audit_search.strip():
            q = audit_search.strip().lower()
            filtered_audit = [
                c for c in COMPETITOR_BLOG_AUDIT
                if q in c["competitor"].lower()
                or q in c["core_topics"].lower()
                or q in c["content_gap"].lower()
                or q in c["multilingual_seo"].lower()
                or q in c["genart_counter"].lower()
            ]

        for c in filtered_audit:
            _render_html(f"""
            <div style="background: rgba(14, 47, 59, 0.78); border: 1.5px solid rgba(24, 174, 187, 0.4); border-radius: 12px; padding: 16px; margin-bottom: 14px;">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(24, 174, 187, 0.25); padding-bottom: 8px; margin-bottom: 10px; flex-wrap: wrap; gap: 8px;">
                    <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
                        <span style="font-size: 15.5px; font-weight: 800; color: #FFFFFF;">🏥 {c['competitor']}</span>
                        <span style="background: rgba(0, 240, 255, 0.14); border: 1px solid rgba(0, 240, 255, 0.4); color: #00F0FF; font-size: 11px; padding: 2px 9px; border-radius: 6px;">🌐 {c['domain']}</span>
                        <span style="color: #94A3B8; font-size: 11.5px;">📍 {c['city']}</span>
                    </div>
                    <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                        <span style="background: rgba(245, 130, 31, 0.18); border: 1px solid #F5821F; color: #FFA34D; font-size: 11.5px; padding: 3px 10px; border-radius: 6px; font-weight: 700;">📊 Blog Gücü: {c['blog_maturity']}</span>
                        <span style="background: rgba(139, 92, 246, 0.18); border: 1px solid #8B5CF6; color: #C4B5FD; font-size: 11.5px; padding: 3px 10px; border-radius: 6px;">🗣️ {c['multilingual_seo']}</span>
                    </div>
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 12.2px; line-height: 1.55; margin-bottom: 10px;">
                    <div style="background: rgba(9, 34, 43, 0.65); padding: 11px; border-radius: 8px; border: 1px solid rgba(24, 174, 187, 0.22);">
                        <div style="color: #00F0FF; font-weight: 700; font-size: 11px; text-transform: uppercase; margin-bottom: 4px;">📚 Öne Çıkan Blog Konuları &amp; Güçlü Yönü</div>
                        <div style="color: #E2E8F0; margin-bottom: 6px;"><b>Konular:</b> {c['core_topics']}</div>
                        <div style="color: #94A3B8;"><b>Güçlü Yön:</b> {c['strong_point']}</div>
                    </div>
                    <div style="background: rgba(9, 34, 43, 0.65); padding: 11px; border-radius: 8px; border: 1px solid rgba(239, 68, 68, 0.28);">
                        <div style="color: #F87171; font-weight: 700; font-size: 11px; text-transform: uppercase; margin-bottom: 4px;">⚠️ Rakibin İçerik Boşluğu / Zayıf Noktası</div>
                        <div style="color: #F1F5F9;">{c['content_gap']}</div>
                    </div>
                </div>
                <div style="background: rgba(16, 185, 129, 0.12); border: 1px solid #10B981; border-radius: 8px; padding: 10px 14px; font-size: 12.5px; color: #ECFDF5; line-height: 1.55;">
                    <b style="color: #34D399;">👑 GEN-ART Karşı İçerik Hamlesi:</b> {c['genart_counter']}
                </div>
            </div>
            """)

    # ==========================================================
    # SUB-TAB 2: GEN-ART'S 4 CONTENT WHITE SPACES + LIVE WEB AUDIT
    # ==========================================================
    with sub_whitespace:
        _render_html("""
        <div style="background: linear-gradient(135deg, rgba(9, 34, 43, 0.95), rgba(14, 47, 59, 0.92)); border: 1.5px solid #F5821F; border-radius: 12px; padding: 16px 20px; margin-bottom: 14px;">
            <div style="font-size: 15.5px; font-weight: 800; color: #FFA34D; margin-bottom: 8px;">
                🔍 Canlı Teknik SEO &amp; Dijital Ekosistem Denetimi: genart.com.tr + GEN-ART Global Kanalları
            </div>
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; font-size: 12px; margin-bottom: 10px;">
                <div style="background: rgba(9, 34, 43, 0.75); border: 1px solid rgba(0, 240, 255, 0.3); border-radius: 8px; padding: 10px;">
                    <div style="color: #94A3B8; font-size: 10.5px; text-transform: uppercase;">Sitemap Sayfa Sayısı</div>
                    <div style="color: #00F0FF; font-size: 18px; font-weight: 800;">52 URL</div>
                    <div style="color: #CBD5E1; font-size: 11px;">13 sayfa × 4 dil (/en /tr /ru /ar)</div>
                </div>
                <div style="background: rgba(9, 34, 43, 0.75); border: 1px solid rgba(239, 68, 68, 0.45); border-radius: 8px; padding: 10px;">
                    <div style="color: #94A3B8; font-size: 10.5px; text-transform: uppercase;">İndeksli Blog Makalesi</div>
                    <div style="color: #F87171; font-size: 18px; font-weight: 800;">0 Makale</div>
                    <div style="color: #CBD5E1; font-size: 11px;">sitemap.xml'de /blog/ yok!</div>
                </div>
                <div style="background: rgba(9, 34, 43, 0.75); border: 1px solid rgba(239, 68, 68, 0.45); border-radius: 8px; padding: 10px;">
                    <div style="color: #94A3B8; font-size: 10.5px; text-transform: uppercase;">Almanca (/de/) &amp; hreflang</div>
                    <div style="color: #F87171; font-size: 18px; font-weight: 800;">EKSİK</div>
                    <div style="color: #CBD5E1; font-size: 11px;">1. pazar Almanya (243 vaka) yok!</div>
                </div>
                <div style="background: rgba(9, 34, 43, 0.75); border: 1px solid rgba(245, 130, 31, 0.45); border-radius: 8px; padding: 10px;">
                    <div style="color: #94A3B8; font-size: 10.5px; text-transform: uppercase;">Sosyal Medya Bağlantıları</div>
                    <div style="color: #FFA34D; font-size: 18px; font-weight: 800;">Eski Linkler</div>
                    <div style="color: #CBD5E1; font-size: 11px;">@genart.global / TikTok / YT bağlı değil</div>
                </div>
            </div>
            <div style="font-size: 12px; color: #E2E8F0; line-height: 1.55;">
                ✅ <b>Acil Teknik SEO Reçetesi:</b> (1) <code>genart.com.tr</code> içine <code>/en/blog/</code>, <code>/tr/blog/</code>, <code>/ar/blog/</code>, <code>/ru/blog/</code> ve <b><code>/de/blog/</code></b> yapısını açın; (2) Tüm dil sayfalarına <code>hreflang</code> etiketleri ekleyin; (3) Sitedeki eski sosyal linkleri (<code>@genarttupbebek</code>) uluslararası sayfalarda resmi <b><code>@genart.global</code></b> (IG, FB, TikTok, YouTube, LinkedIn) hesaplarınızla güncelleyin.
            </div>
        </div>

        <div style="background: rgba(9, 34, 43, 0.85); border: 1.5px solid rgba(0, 240, 255, 0.4); border-radius: 12px; padding: 18px; margin-bottom: 14px;">
            <div style="font-size: 16px; font-weight: 800; color: #00F0FF; margin-bottom: 6px;">
                💎 GEN-ART (genart.com.tr &amp; mikrogenlab.com) Rakiplerin Boş Bıraktığı 4 Altın İçerik Alanı
            </div>
            <div style="font-size: 12.5px; color: #CBD5E1; line-height: 1.6;">
                Mevcut sitelerimizde Prof. Dr. Volkan Baltacı liderliğinde güçlü hizmet sayfaları (PGT-A, PGT-M, PGT-HLA, Sperm DNA Hasarı/ROS, EmbryoSeq Ar-Ge) bulunuyor; ancak bunlar <b>statik hizmet sayfası</b> formatında. Rakipler "tüp bebek nedir, nasıl beslenmeli" gibi jenerik konularda savaşırken GEN-ART aşağıdaki <b>4 yüksek dönüşümlü içerik boşluğunu</b> domine edebilir:
            </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px; font-size: 12.5px; line-height: 1.6;">
            <div style="background: rgba(14, 47, 59, 0.78); padding: 16px; border-radius: 10px; border-top: 3px solid #00F0FF;">
                <div style="font-weight: 800; color: #00F0FF; font-size: 14px; margin-bottom: 6px;">1. 17 Gün Express NGS "Tek Seyahat" İçerik Serisi</div>
                • <b>Neden Boşluk?</b> Hiçbir İstanbul veya Ankara rakibi kendi binasında akredite genetik lab ile 17 günde taze transfer anlatamıyor (dış lab = 4 hafta bekleme + 2. uçuş).<br/>
                • <b>İçerik Fırsatı:</b> "Neden 2 Kez Uçmayasınız?", "€3.000+ Seyahat Tasarrufu Hesabı", gün gün 17 günlük Ankara tedavi takvimi rehberleri.<br/>
                • <b>Dönüşüm Etkisi:</b> Direkt karar aşamasındaki (high-intent) Avrupa/ABD/Irak hastalarını yakalar.
            </div>
            <div style="background: rgba(14, 47, 59, 0.78); padding: 16px; border-radius: 10px; border-top: 3px solid #10B981;">
                <div style="font-weight: 800; color: #10B981; font-size: 14px; margin-bottom: 6px;">2. Ülke Bazlı Yasal, Vize &amp; Uçuş Rehberleri (Excel'deki İlk 5 Pazar)</div>
                • <b>Neden Boşluk?</b> Rakipler aynı İngilizce metni tüm dünyaya çeviriyor; ülke bazlı yasal engellere değinmiyor.<br/>
                • <b>İçerik Fırsatı:</b> Almanya (243 vaka) için <i>Embryonenschutzgesetz PGT-A yasağı</i>; Irak (117 vaka) için <i>ST-0625 48 saat vize + Erbil/Bağdat ESB uçuşu</i>; Azerbaycan (98 vaka) için <i>kimlikle vizesiz 2 saatlik yolculuk</i>.<br/>
                • <b>Dönüşüm Etkisi:</b> Google'da düşük rekabetli, çok yüksek dönüşümlü ülke aramalarında 1. sıra.
            </div>
            <div style="background: rgba(14, 47, 59, 0.78); padding: 16px; border-radius: 10px; border-top: 3px solid #F5821F;">
                <div style="font-weight: 800; color: #F5821F; font-size: 14px; margin-bottom: 6px;">3. Mikrogen İleri Genetik &amp; Androloji Otorite Kütüphanesi</div>
                • <b>Neden Boşluk?</b> Anatolia genetikte muhafazakar, Gürgan PR odaklı, Acıbadem/Medicana yüzeysel.<br/>
                • <b>İçerik Fırsatı:</b> SMA/Talasemi PGT-M, kardeş kurtarıcı PGT-HLA, mozaik embriyo yorumlama, EmbryoSeq Ar-Ge ve Sperm DNA Hasarı (ROS) + Mikro-TESE bilimsel rehberleri.<br/>
                • <b>Dönüşüm Etkisi:</b> Hem B2C zorlu vakaları hem de yurt dışı hekimlerin B2B yönlendirmelerini çeker.
            </div>
            <div style="background: rgba(14, 47, 59, 0.78); padding: 16px; border-radius: 10px; border-top: 3px solid #A855F7;">
                <div style="font-weight: 800; color: #C084FC; font-size: 14px; margin-bottom: 6px;">4. Kanıta Dayalı Güven &amp; Ankara Butik Hekim Deneyimi</div>
                • <b>Neden Boşluk?</b> Kıbrıs merkezleri donasyon algısıyla, İstanbul zincirleri fabrikasyon kalabalıkla anılıyor.<br/>
                • <b>İçerik Fırsatı:</b> "Kanıtlanmamış Tüp Bebek Eklentilerine Karşı Bilimsel Rehber", "Ankara vs. İstanbul Kortizol/Trafik/Otel Maliyeti", "ST-0625 Yetki Belgesi Neden Önemli?".<br/>
                • <b>Dönüşüm Etkisi:</b> İkinci görüş (second opinion) arayan bilinçli çiftlerde marka güvenini zirveye taşır.
            </div>
        </div>
        """)

    # ==========================================================
    # SUB-TAB 3: 20-ARTICLE MULTILINGUAL BLOG ROADMAP
    # ==========================================================
    with sub_roadmap:
        rc1, rc2, rc3 = st.columns([1.2, 1.2, 1])
        markets = ["Tüm Pazarlar"] + sorted(list(set(b["market"] for b in GENART_BLOG_RECOMMENDATIONS)))
        pillars = ["Tüm İçerik Sütunları"] + sorted(list(set(b["pillar"] for b in GENART_BLOG_RECOMMENDATIONS)))
        with rc1:
            sel_market = st.selectbox("🌍 Hedef Ülke / Dil Filtrele:", markets, index=0, key="blog_rec_market")
        with rc2:
            sel_pillar = st.selectbox("🧬 İçerik Sütunu Filtrele:", pillars, index=0, key="blog_rec_pillar")
        with rc3:
            sel_prio = st.selectbox("🔥 Öncelik:", ["Tümü", "P1 - Kritik", "P2 - Yüksek"], index=0, key="blog_rec_prio")

        filtered_recs = GENART_BLOG_RECOMMENDATIONS
        if sel_market != "Tüm Pazarlar":
            filtered_recs = [b for b in filtered_recs if b["market"] == sel_market]
        if sel_pillar != "Tüm İçerik Sütunları":
            filtered_recs = [b for b in filtered_recs if b["pillar"] == sel_pillar]
        if sel_prio != "Tümü":
            filtered_recs = [b for b in filtered_recs if b["priority"] == sel_prio]

        rec_df = pd.DataFrame([{
            "Öncelik": b["priority"],
            "İçerik Sütunu": b["pillar"],
            "Hedef Pazar": b["market"],
            "Dil": b["language"],
            "Önerilen SEO Blog Başlığı": b["title"],
            "Hedef Anahtar Kelimeler": b["target_keyword"],
            "Arama Niyeti": b["intent"],
            "Hangi Rakibin Trafiğini Alır?": b["beats_competitor"],
            "Makale İçi Dönüşüm CTA'sı": b["cta_hook"]
        } for b in filtered_recs])

        dc1, dc2 = st.columns([2, 1])
        with dc1:
            st.markdown(f"<div style='font-size: 12.5px; color: #94A3B8; padding-top: 8px;'>Gösterilen öneri sayısı: <b style='color:#00F0FF;'>{len(filtered_recs)}</b> makale</div>", unsafe_allow_html=True)
        with dc2:
            st.download_button(
                "📥 Blog Öneri Planını İndir (.CSV)",
                data=rec_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="GEN_ART_Blog_SEO_Oneri_Plani_20_Makale.csv",
                mime="text/csv",
                use_container_width=True,
                key="dl_blog_recs_csv"
            )

        for idx, b in enumerate(filtered_recs, 1):
            p_color = "#F5821F" if "P1" in b["priority"] else "#00F0FF"
            p_bg = "rgba(245, 130, 31, 0.18)" if "P1" in b["priority"] else "rgba(0, 240, 255, 0.14)"
            _render_html(f"""
            <div style="background: rgba(14, 47, 59, 0.72); border: 1px solid rgba(24, 174, 187, 0.35); border-left: 4px solid {p_color}; border-radius: 10px; padding: 14px 16px; margin-bottom: 10px;">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; margin-bottom: 6px;">
                    <div style="display: flex; gap: 8px; flex-wrap: wrap; align-items: center;">
                        <span style="background: {p_bg}; border: 1px solid {p_color}; color: {p_color}; font-size: 11px; padding: 2px 8px; border-radius: 5px; font-weight: 800;">#{idx} • {b['priority']}</span>
                        <span style="background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.45); color: #6EE7B7; font-size: 11px; padding: 2px 8px; border-radius: 5px;">{b['market']} • {b['language']}</span>
                        <span style="color: #94A3B8; font-size: 11px;">📂 {b['pillar']}</span>
                    </div>
                    <span style="color: #FFA34D; font-size: 11px; font-weight: 700;">🎯 {b['intent']}</span>
                </div>
                <div style="font-size: 14px; font-weight: 700; color: #FFFFFF; margin-bottom: 8px; line-height: 1.45;">
                    {b['title']}
                </div>
                <div style="display: grid; grid-template-columns: 1.2fr 0.9fr 1fr; gap: 10px; font-size: 11.5px; color: #CBD5E1;">
                    <div><b style="color: #00F0FF;">🔑 Anahtar Kelime:</b> {b['target_keyword']}</div>
                    <div><b style="color: #F87171;">⚔️ Rakip Hedefi:</b> {b['beats_competitor']}</div>
                    <div><b style="color: #34D399;">📲 Dönüşüm CTA:</b> {b['cta_hook']}</div>
                </div>
            </div>
            """)

    # ==========================================================
    # SUB-TAB 4: E-E-A-T, MEDICAL SEO & ST-0625 CHECKLIST
    # ==========================================================
    with sub_eeat:
        _render_html("""
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px; font-size: 12.5px; line-height: 1.65;">
            <div style="background: rgba(14, 47, 59, 0.78); border: 1px solid rgba(0, 240, 255, 0.35); border-radius: 10px; padding: 16px;">
                <div style="font-size: 14.5px; font-weight: 800; color: #00F0FF; margin-bottom: 8px;">🏆 Google Medikal SEO (YMYL / E-E-A-T) Altın Kuralları</div>
                • <b>Çift Uzman İmzası (Author Schema):</b> Her makale <i>"Tıbbi İnceleme: Prof. Dr. Volkan Baltacı &amp; Mikrogen Genetik Uzmanı"</i> kutusu, diploma/yayın linki ve güncel tarih etiketi taşımalıdır.<br/>
                • <b>AI Overviews &amp; FAQ Schema:</b> Her yazının ilk 60 kelimesinde net, doğrudan bilimsel yanıt verin; sonuna 4-5 soruluk <code>FAQPage</code> yapılandırılmış verisi ekleyin.<br/>
                • <b>İç Link Mimarisi (Hub &amp; Spoke):</b> <code>genart.com.tr/blog</code> yazıları ile <code>mikrogenlab.com</code> test sayfaları arasında karşılıklı otorite linkleri kurun.<br/>
                • <b>Hreflang Çok Dilli Kurulum:</b> Türkçe (<code>/tr/</code>), İngilizce (<code>/en/</code>), Almanca (<code>/de/</code>), Arapça (<code>/ar/</code> — RTL uyumlu) ve Rusça/Azerice (<code>/ru/</code>, <code>/az/</code>) klasörlerini doğru <code>hreflang</code> etiketleriyle bağlayın.<br/>
                • <b>Görsel &amp; Video Zenginliği:</b> Her ana makaleye 60-90 saniyelik doktor açıklamalı YouTube/Reels videosu ve infografik (17 Gün Express NGS zaman çizelgesi) gömün.
            </div>
            <div style="background: rgba(14, 47, 59, 0.78); border: 1px solid rgba(245, 130, 31, 0.4); border-radius: 10px; padding: 16px;">
                <div style="font-size: 14.5px; font-weight: 800; color: #FFA34D; margin-bottom: 8px;">⚖️ Sağlık Turizmi Mevzuatı (ST-0625) &amp; Dönüşüm Kuralları</div>
                • <b>Bilgilendirici &amp; Etik Dil:</b> T.C. Sağlık Bakanlığı yönetmeliği gereği <i>"%100 kesin gebelik", "garantili bebek", "en iyi klinik"</i> gibi abartılı/yasak iddialardan kesinlikle kaçının; yerine ESHRE/ASRM kılavuzlarına ve bilimsel protokollere atıf yapın.<br/>
                • <b>Yurt Dışı Hedefli Bilgilendirme:</b> Sağlık turizmi kapsamında uluslararası hastalara yönelik fiyat şeffaflığı ve tedavi süreci açıklamaları yabancı dil alt klasörlerinde (<code>/en/</code>, <code>/de/</code>, <code>/ar/</code>) ST-0625 ruhsat numarasıyla sunulmalıdır.<br/>
                • <b>Sürtünmesiz Dönüşüm Hunisi:</b> Her blog yazısının ortasında ve sonunda doğrudan ilgili dildeki hasta koordinatörüne bağlanan <b>WhatsApp Ön Değerlendirme</b> ve <b>Ön Test PDF İndirme</b> kutusu yer almalıdır.<br/>
                • <b>Ölçümleme (GA4 &amp; UTM):</b> Hangi blog yazısının sadece okunma değil, <b>gerçek WhatsApp mesajı ve Ankara tedavisi</b> ürettiğini izlemek için her CTA butonuna makale bazlı UTM parametresi ekleyin.
            </div>
        </div>
        """)
        render_loss_and_voss_section(channel="blog", key_prefix="blog_lv")
