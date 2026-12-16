"""
GEN-ART Global Patient Intelligence Platform Configuration
Visual Identity: Dark Navy & Turquoise Executive Design
"""

APP_TITLE = "GEN-ART | Global Patient Intelligence"
APP_SUBTITLE = "AI-Powered International Patient Acquisition, Market Intelligence & Conversion Management"
HEALTH_TOURISM_AUTH = "ST-0625"
CLINIC_LOCATION = "Ankara, Türkiye"
CLINIC_COORDINATES = [32.8597, 39.9334]  # Ankara Lon, Lat

# Color Palette (Gen-Art Official Brand: Teal #15736D, Cyan #18AEBB, Orange #F5821F)
THEME_COLORS = {
    "background": "#051319",
    "background_gradient": "radial-gradient(circle at 15% 10%, #0d2a35 0%, #051319 65%, #020a0e 100%)",
    "surface": "#09222B",
    "surface_card": "#0E2F3B",
    "surface_card_hover": "#133C4B",
    "border": "#174C5E",
    "teal": "#15736D",
    "turquoise": "#00F0FF",
    "cyan_logo": "#18AEBB",
    "orange_logo": "#F5821F",
    "orange_neon": "#FF8C1A",
    "turquoise_glow": "rgba(0, 240, 255, 0.4)",
    "orange_glow": "rgba(245, 130, 31, 0.4)",
    "text_primary": "#F8FAFC",
    "text_secondary": "#A5C4CF",
    "text_muted": "#6E93A0",
    "success": "#10B981",
    "warning": "#F5821F",
    "danger": "#EF4444",
    "purple": "#8B5CF6"
}

# Country Groups & Focus Markets (Aligned with Official Spec & Global Cross-Border IVF Demand)
MARKET_GROUPS = {
    "Middle East & Gulf": ["Iraq", "Jordan", "Saudi Arabia", "Kuwait", "Qatar", "UAE", "Oman", "Syria", "Iran", "Lebanon", "Palestine"],
    "Central Asia & CIS": ["Azerbaijan", "Kazakhstan", "Uzbekistan", "Kyrgyzstan", "Russia", "Afghanistan", "Pakistan", "India", "Singapore"],
    "Europe": ["Germany", "United Kingdom", "Netherlands", "Italy", "France", "United States", "Austria", "Sweden", "Australia", "Canada", "Cyprus", "Norway", "Switzerland", "Belgium", "Denmark", "Spain", "Ireland", "Poland", "Luxembourg"],
    "Balkans": ["Serbia", "Albania", "Kosovo", "Bosnia", "Bulgaria", "North Macedonia"],
    "North Africa & Other": ["Libya", "Algeria", "Egypt", "Georgia", "Somalia", "Djibouti", "Guinea", "Chad", "Mauritania", "Nigeria", "South Africa", "Tanzania", "Zimbabwe", "Solomon Islands", "Other International"]
}

COUNTRY_COORDINATES = {
    "Iraq": {"lat": 33.3152, "lon": 44.3661, "code": "IQ", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Jordan": {"lat": 31.9522, "lon": 35.2332, "code": "JO", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Saudi Arabia": {"lat": 24.7136, "lon": 46.6753, "code": "SA", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Kuwait": {"lat": 29.3759, "lon": 47.9774, "code": "KW", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Qatar": {"lat": 25.2854, "lon": 51.5310, "code": "QA", "region": "Middle East & Gulf", "lang": "Arabic"},
    "UAE": {"lat": 24.4539, "lon": 54.3773, "code": "AE", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Oman": {"lat": 23.5859, "lon": 58.4059, "code": "OM", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Syria": {"lat": 33.5138, "lon": 36.2765, "code": "SY", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Iran": {"lat": 35.6892, "lon": 51.3890, "code": "IR", "region": "Middle East & Gulf", "lang": "Persian/Turkish"},
    "Lebanon": {"lat": 33.8938, "lon": 35.5018, "code": "LB", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Palestine": {"lat": 31.9522, "lon": 35.2332, "code": "PS", "region": "Middle East & Gulf", "lang": "Arabic"},
    "Azerbaijan": {"lat": 40.4093, "lon": 49.8671, "code": "AZ", "region": "Central Asia & CIS", "lang": "Turkish/Azeri"},
    "Kazakhstan": {"lat": 51.1694, "lon": 71.4491, "code": "KZ", "region": "Central Asia & CIS", "lang": "Russian/Kazakh"},
    "Uzbekistan": {"lat": 41.2995, "lon": 69.2401, "code": "UZ", "region": "Central Asia & CIS", "lang": "Russian/Uzbek"},
    "Kyrgyzstan": {"lat": 42.8746, "lon": 74.5698, "code": "KG", "region": "Central Asia & CIS", "lang": "Russian/Kyrgyz"},
    "Russia": {"lat": 55.7558, "lon": 37.6173, "code": "RU", "region": "Central Asia & CIS", "lang": "Russian"},
    "Afghanistan": {"lat": 34.5553, "lon": 69.2075, "code": "AF", "region": "Central Asia & CIS", "lang": "Pashto/Dari"},
    "Pakistan": {"lat": 33.6844, "lon": 73.0479, "code": "PK", "region": "Central Asia & CIS", "lang": "Urdu/English"},
    "India": {"lat": 28.6139, "lon": 77.2090, "code": "IN", "region": "Central Asia & CIS", "lang": "English/Hindi"},
    "Singapore": {"lat": 1.3521, "lon": 103.8198, "code": "SG", "region": "Central Asia & CIS", "lang": "English"},
    "Germany": {"lat": 52.5200, "lon": 13.4050, "code": "DE", "region": "Europe", "lang": "German/Turkish"},
    "United Kingdom": {"lat": 51.5074, "lon": -0.1278, "code": "GB", "region": "Europe", "lang": "English"},
    "Netherlands": {"lat": 52.3676, "lon": 4.9041, "code": "NL", "region": "Europe", "lang": "Dutch/Turkish"},
    "Italy": {"lat": 41.9028, "lon": 12.4964, "code": "IT", "region": "Europe", "lang": "Italian/English"},
    "France": {"lat": 48.8566, "lon": 2.3522, "code": "FR", "region": "Europe", "lang": "French/English"},
    "United States": {"lat": 38.9072, "lon": -77.0369, "code": "US", "region": "Europe", "lang": "English"},
    "Austria": {"lat": 48.2082, "lon": 16.3738, "code": "AT", "region": "Europe", "lang": "German"},
    "Sweden": {"lat": 59.3293, "lon": 18.0686, "code": "SE", "region": "Europe", "lang": "Swedish"},
    "Australia": {"lat": -35.2809, "lon": 149.1300, "code": "AU", "region": "Europe", "lang": "English"},
    "Canada": {"lat": 45.4215, "lon": -75.6972, "code": "CA", "region": "Europe", "lang": "English/French"},
    "Cyprus": {"lat": 35.1856, "lon": 33.3823, "code": "CY", "region": "Europe", "lang": "Turkish"},
    "Norway": {"lat": 59.9139, "lon": 10.7522, "code": "NO", "region": "Europe", "lang": "Norwegian"},
    "Switzerland": {"lat": 46.9480, "lon": 7.4474, "code": "CH", "region": "Europe", "lang": "German/French"},
    "Belgium": {"lat": 50.8503, "lon": 4.3517, "code": "BE", "region": "Europe", "lang": "French/Dutch"},
    "Denmark": {"lat": 55.6761, "lon": 12.5683, "code": "DK", "region": "Europe", "lang": "Danish"},
    "Spain": {"lat": 40.4168, "lon": -3.7038, "code": "ES", "region": "Europe", "lang": "Spanish"},
    "Ireland": {"lat": 53.3498, "lon": -6.2603, "code": "IE", "region": "Europe", "lang": "English"},
    "Poland": {"lat": 52.2297, "lon": 21.0122, "code": "PL", "region": "Europe", "lang": "Polish"},
    "Luxembourg": {"lat": 49.6116, "lon": 6.1319, "code": "LU", "region": "Europe", "lang": "French/German"},
    "Serbia": {"lat": 44.7866, "lon": 20.4489, "code": "RS", "region": "Balkans", "lang": "Serbian/English"},
    "Albania": {"lat": 41.3275, "lon": 19.8187, "code": "AL", "region": "Balkans", "lang": "Albanian/English"},
    "Kosovo": {"lat": 42.6629, "lon": 21.1655, "code": "XK", "region": "Balkans", "lang": "Albanian/English"},
    "Bosnia": {"lat": 43.8563, "lon": 18.4131, "code": "BA", "region": "Balkans", "lang": "Bosnian/Turkish"},
    "Bulgaria": {"lat": 42.6977, "lon": 23.3219, "code": "BG", "region": "Balkans", "lang": "Bulgarian/Turkish"},
    "North Macedonia": {"lat": 41.9981, "lon": 21.4254, "code": "MK", "region": "Balkans", "lang": "Macedonian/Turkish"},
    "Georgia": {"lat": 41.7151, "lon": 44.8271, "code": "GE", "region": "North Africa & Other", "lang": "Georgian/Russian"},
    "Libya": {"lat": 32.8872, "lon": 13.1913, "code": "LY", "region": "North Africa & Other", "lang": "Arabic"},
    "Algeria": {"lat": 36.7538, "lon": 3.0588, "code": "DZ", "region": "North Africa & Other", "lang": "Arabic/French"},
    "Egypt": {"lat": 30.0444, "lon": 31.2357, "code": "EG", "region": "North Africa & Other", "lang": "Arabic/English"},
    "Somalia": {"lat": 2.0469, "lon": 45.3182, "code": "SO", "region": "North Africa & Other", "lang": "Somali/Arabic"},
    "Djibouti": {"lat": 11.5721, "lon": 43.1456, "code": "DJ", "region": "North Africa & Other", "lang": "French/Arabic"},
    "Guinea": {"lat": 9.6412, "lon": -13.5784, "code": "GN", "region": "North Africa & Other", "lang": "French"},
    "Chad": {"lat": 12.1348, "lon": 15.0557, "code": "TD", "region": "North Africa & Other", "lang": "French/Arabic"},
    "Mauritania": {"lat": 18.0735, "lon": -15.9582, "code": "MR", "region": "North Africa & Other", "lang": "Arabic/French"},
    "Nigeria": {"lat": 9.0765, "lon": 7.3986, "code": "NG", "region": "North Africa & Other", "lang": "English"},
    "South Africa": {"lat": -25.7479, "lon": 28.2293, "code": "ZA", "region": "North Africa & Other", "lang": "English"},
    "Tanzania": {"lat": -6.7924, "lon": 39.2083, "code": "TZ", "region": "North Africa & Other", "lang": "English/Swahili"},
    "Zimbabwe": {"lat": -17.8252, "lon": 31.0335, "code": "ZW", "region": "North Africa & Other", "lang": "English"},
    "Solomon Islands": {"lat": -9.4456, "lon": 159.9729, "code": "SB", "region": "North Africa & Other", "lang": "English"},
    "Other International": {"lat": 39.9334, "lon": 32.8597, "code": "INT", "region": "North Africa & Other", "lang": "English"}
}

# Infertility / Genetics Clinical Segments
CLINICAL_SEGMENTS = [
    "Previous Unsuccessful IVF (Tekrarlayan Başarısız IVF)",
    "Severe Male Infertility & Andrology (Şiddetli Erkek Kısırlığı)",
    "Inherited Genetic Disease & PGT (Kalıtsal Hastalıklar / PGT)",
    "Patients Exploring IVF Abroad (Yurtdışı Tüp Bebek Planlama)",
    "Fertility Preservation (Doğurganlık Koruma & Oosit Dondurma)"
]

# Funnel Stages & Sequence
FUNNEL_STAGES = [
    "1. Inquiry Received (Yeni Başvuru)",
    "2. Qualified Lead (Nitelikli Ön Değerlendirme)",
    "3. Medical Consultation (Doktor Konsültasyonu)",
    "4. Treatment Plan Accepted (Tedavi Planı Kabulü)",
    "5. Treatment Started - Ankara (Tedavi Başlangıcı)"
]

# Drop-off Reasons (Closed-Lost)
DROP_OFF_REASONS = [
    "Treatment Affordability (Maliyet / Bütçe)",
    "Travel & Visa Barriers (Seyahat & Vize Zorluğu)",
    "Changed Mind / Postponed (Vazgeçti / Erteledi)",
    "Clinical Non-eligibility (Tıbbi Uygunsuzluk)",
    "Slow Response / Follow-up Delay (Gecikmiş İletişim)",
    "Selected Competitor (Başka Klinik Tercihi)"
]

# Clinical IVF Protocols (Extracted directly from IVF SÜREÇLERİ.xlsx)
IVF_TREATMENT_PROTOCOLS = [
    {
        "id": "standard_fresh",
        "name": "Standart IVF Protokolü (PGT'siz & Taze Transfer)",
        "original_text": "Standart ivf protocol( no pgt and fresh embrio transfer)",
        "start_day": "Adetin 2. veya 3. günü",
        "stay_days": 17,
        "visits": 1,
        "description": "Adetin 2. veya 3. gününde başlar ve 17 gün kesintisiz kalış gerektirir. Stimülasyon, OPU ve 5. gün taze embriyo transferi tamamlanır.",
        "target_group": "Genetik risk taşımayan standart infertilite vakaları",
        "visa_req": "Tek girişli (Single Entry) 30 günlük vize yeterli",
        "color": "#00B4D8"
    },
    {
        "id": "pgt_freeze",
        "name": "IVF + PGT (Embriyo Dondurmalı - 2 Aşamalı)",
        "original_text": "Ivf + pgt , with embrio freezing.",
        "start_day": "1. Aşama Adetin 2-3. günü / 2. Aşama 1-2 ay sonra",
        "stay_days": 15, # 12 + 3 (2 aşamalı toplam 15 gün)
        "first_stay": 12,
        "second_stay": 3,
        "visits": 2,
        "description": "Toplam 15 gün Ankara kalışı gerektirir. 1. Ziyaret: Adetin 2-3. günü başlar, 12 gün kalış (OPU + Biyopsi + Dondurma). 1-2 ay sonra 2. Ziyaret: Uzaktan hazırlık sonrası 3 gün kalış ile donmuş embriyo transferi yapılır.",
        "target_group": "Kalıtsal genetik hastalık (PGT-M/SR), translokasyon ve detaylı genetik tarama vakaları",
        "visa_req": "Çift girişli veya Çoklu (Multiple Entry) medikal vize gerektirir",
        "color": "#8B5CF6"
    },
    {
        "id": "pgt_express",
        "name": "IVF + PGT (Express PGT-A NGS - Taze Transfer)",
        "original_text": "Ivf+pgt (express pgt -A NGS ) Fresh embrio transfer",
        "start_day": "Adetin 2. veya 3. günü",
        "stay_days": 17,
        "visits": 1,
        "description": "Adetin 2. veya 3. gününde başlar ve 17 gün kesintisiz kalış gerektirir. GEN-ART akredite genetik laboratuvarında Express NGS ile embriyolar dondurulmadan taze transfer edilir.",
        "target_group": "İleri anne yaşı, tekrarlayan başarısız IVF ve 2. kez seyahat masrafı istemeyen uluslararası hastalar",
        "visa_req": "Tek girişli (Single Entry) 30 günlük vize yeterli (Yüksek maliyet/zaman tasarrufu)",
        "color": "#00F0FF"
    },
    {
        "id": "fet_transfer",
        "name": "Donmuş Embriyo Transferi (FET - Frozen Embryo Transfer)",
        "original_text": "Frozen embrio transfer",
        "start_day": "Adetin 2. veya 3. günü",
        "stay_days": 15,
        "visits": 1,
        "description": "Adetin 2. veya 3. gününde başlar ve 14-15 gün kalış gerektirir. Endometrium hazırlığı sonrasında dondurulmuş embriyonun transferi gerçekleştirilir.",
        "target_group": "Dondurulmuş embriyosu bulunan veya 2. aşamaya gelen hastalar",
        "visa_req": "Tek girişli 30 günlük vize yeterli",
        "color": "#10B981"
    },
    {
        "id": "remote_monitoring",
        "name": "Uzaktan Takip Protokolü (Remote Monitoring)",
        "original_text": "Remote monitoring protocol (OPU max 3 days / Transfer 2 days in Ankara)",
        "start_day": "Adetin 2-3. günü uzaktan USG/AFC kontrolü ile başlar",
        "stay_days": 2,
        "visits": 1,
        "description": "1. Aşama ön testler (Karyotip & HSG/HS/SIS MUST dahil), 2-3. Aşama folikül takibi uzaktan yürütülür; OPU günü klinikte maksimum 3 gün konaklama, 1-2 siklus sonra uzaktan endometrium/ilaç hazırlığı ile Embriyo Transferi için 2 gün konaklama yeterlidir.",
        "target_group": "İş veya aile nedeniyle uzun izin alamayan, minimum Ankara konaklaması (OPU maks. 3 gün / Transfer 2 gün) isteyen uluslararası hastalar",
        "visa_req": "Kısa süreli seyahat / çoklu giriş vizesi (OPU maks. 3 gün, Transfer 2 gün)",
        "color": "#F5821F"
    }
]
CHANNELS = [
    "Google Ads (Search & Discovery)",
    "Meta Campaigns (IG & FB)",
    "Organic Search & SEO",
    "Direct Website & Live Chat",
    "WhatsApp Healthline",
    "Medical Referral / Partner"
]

# Multilingual Coordinators
COORDINATORS = [
    {"name": "Dr. Layla Mansour", "languages": "Arabic, English", "region": "Middle East & Gulf, North Africa"},
    {"name": "Elnur Mammadov", "languages": "Turkish, Azeri, Russian", "region": "Central Asia & CIS"},
    {"name": "Selin Aydin", "languages": "English, German, French, Turkish", "region": "Europe"},
    {"name": "Mirza Kovacevic", "languages": "Bosnian, Serbian, Italian, English", "region": "Balkans"},
    {"name": "Zeynep Karaca", "languages": "Turkish, English, Russian, Arabic", "region": "General"}
]
