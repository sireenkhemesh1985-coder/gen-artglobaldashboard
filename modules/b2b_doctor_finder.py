"""
GEN-ART Global Patient Intelligence - B2B Doctor, Hospital & Clinic Prospecting Engine
Integrates:
1) Live 1-Click Doctor / Hospital / Clinic Discovery (Sellbird Google X-Ray, LinkedIn, Google Maps, PubMed, Instagram)
2) Synced 22+ International Hospital, Lab, University & Doctor Directory (shared live with Module 9)
3) Inline "Add New Doctor / Hospital" form + CSV Export
4) Country-by-Country Market Expansion Playbook & Sellbird LinkedIn/Email Outreach Sequences
"""

from urllib.parse import quote_plus
import streamlit as st
import pandas as pd
from data.genetics_data import DEFAULT_B2B_PARTNERS, get_all_world_b2b_partners
from data.travel_data_loader import get_full_travel_dataframe
from data.world_countries_tr import format_bilingual_country
from utils.components import render_kpi_card


def _render_html(html_str: str):
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


# Target Countries & Cities for Doctor/Hospital Discovery
TARGET_MARKETS_B2B = {
    "🇩🇪 Almanya (Berlin, Münih, Frankfurt, Köln, Düsseldorf)": {
        "en_loc": "Germany",
        "cities": ["Berlin", "Munich", "Frankfurt", "Cologne", "Düsseldorf", "Hamburg", "Stuttgart"],
        "local_terms": "Gynäkologie OR Kinderwunschzentrum OR Reproduktionsmedizin OR Frauenarzt",
        "why": "Excel 1. pazarımız (243 vaka). Almanya'da PGT-A yasak/kısıtlı olduğu için Türk ve Alman kadın doğum uzmanları hastalarını genetik tarama için Ankara'ya yönlendirmeye açık.",
        "best_offer": "Hasta Sadakat Garantili Çapraz Sevk (Stimülasyon Almanya'da, sadece OPU+17 Gün Express NGS Ankara'da, gebelik takibi tekrar Alman hekime döner)."
    },
    "🇮🇶 Irak (Erbil, Bağdat, Basra, Süleymaniye)": {
        "en_loc": "Iraq",
        "cities": ["Erbil", "Baghdad", "Basra", "Sulaymaniyah", "Najaf"],
        "local_terms": "IVF OR Fertility OR Gynecology OR أطفال الأنابيب OR نسائية وتوليد",
        "why": "Excel 2. pazarımız (117 vaka). Akraba evliliği yüksek; yerel merkezlerde akredite PGT-M (Talasemi/SMA) ve ileri androloji altyapısı eksik.",
        "best_offer": "Outsource Mikrogen PGT-A / PGT-M biyopsi sevkiyatı (7-10 günde Arapça/İngilizce rapor) + Mikro-TESE zorlu vaka yönlendirmesi."
    },
    "🇦🇿 Azerbaycan (Bakü, Gence, Sumgayıt)": {
        "en_loc": "Azerbaijan",
        "cities": ["Baku", "Ganja", "Sumqayit"],
        "local_terms": "IVF OR Ginekoloq OR Onkologiya OR Süni mayalanma OR Fertility",
        "why": "Excel 3. pazarımız (98 vaka). Vizesiz, 2 saat direkt uçuş, sıfır dil bariyeri. Özel jinekologlar ve onkoloji merkezleri dış genetik lab arıyor.",
        "best_offer": "İlk 2 embriyo biyopsisi / onkoloji paneli ücretsiz pilot testi + Bakü'den Ankara'ya 2 günlük VIP Hekim Ağırlama (FAM Trip)."
    },
    "🇺🇿🇰🇿 Orta Asya & CIS (Taşkent, Almatı, Astana, Bişkek, Tiflis)": {
        "en_loc": "Uzbekistan OR Kazakhstan OR Georgia",
        "cities": ["Tashkent", "Almaty", "Astana", "Bishkek", "Tbilisi"],
        "local_terms": "IVF OR ЭКО OR Репродуктолог OR Гинеколог OR Онколог",
        "why": "Hızla büyüyen özel IVF ve onkoloji klinikleri var ancak NGS cihaz yatırımı maliyetli; Ankara'ya numune/hasta sevkiyatı çok kârlı.",
        "best_offer": "Konsinye Dış Genetik Lab Protokolü (%25-%35 kurumsal klinik marjı) + Rusça çift dilli hekim portalı."
    },
    "🇦🇪🇸🇦 Körfez & Ürdün (Dubai, Abu Dabi, Riyad, Cidde, Amman, Kuveyt)": {
        "en_loc": "UAE OR Saudi Arabia OR Jordan OR Kuwait",
        "cities": ["Dubai", "Abu Dhabi", "Riyadh", "Jeddah", "Amman", "Kuwait City"],
        "local_terms": "IVF OR Fertility Clinic OR Reproductive Endocrinology OR OBGYN",
        "why": "Yüksek gelirli hasta grubu; tek gen hastalıkları (PGT-M / PGT-HLA) ve ikinci görüş (second opinion) için ileri genetik merkez arıyorlar.",
        "best_offer": "Aylık Online Genetik & Tümör Konseyi'ne ücretsiz hekim daveti + ST-0625 VIP protokol."
    },
    "🇬🇧🇺🇸 İngiltere & ABD (Londra, Manchester, New York, New Jersey)": {
        "en_loc": "United Kingdom OR United States",
        "cities": ["London", "Manchester", "Birmingham", "New York", "New Jersey"],
        "local_terms": "Fertility Specialist OR OBGYN OR Medical Tourism OR IVF Coordinator",
        "why": "ABD'de $18.000-$25.000, İngiltere'de uzun NHS bekleme listeleri; özel doğurganlık danışmanları ve diaspora hekimleri ekonomik ve akredite alternatif arıyor.",
        "best_offer": "17 Gün Tek Seyahat Express NGS (£3,200–€4,200) + Ön testlerin lokal klinikte yapılması."
    },
    "🇽🇰🇧🇦 Balkanlar (Priştine, Saraybosna, Tiran, Üsküp, Belgrad)": {
        "en_loc": "Kosovo OR Bosnia OR Albania OR North Macedonia",
        "cities": ["Pristina", "Sarajevo", "Tirana", "Skopje", "Belgrade"],
        "local_terms": "IVF OR Gjinekolog OR Ginekologija OR Fertility Clinic",
        "why": "Coğrafi ve kültürel yakınlık + Bahçeci/Acıbadem'in yüksek fiyatlarına karşı butik ve genetik odaklı Ankara alternatifi.",
        "best_offer": "Çapraz vaka yönlendirme + Mikrogen genetik dış lab ortaklığı."
    }
}


SPECIALTY_PROFILES = {
    "👩‍⚕️ Kadın Doğum & İnfertilite Uzmanı (OB/GYN / Fertility)": {
        "linkedin_q": '("OBGYN" OR "Gynecologist" OR "Fertility Specialist" OR "Reproductive Endocrinologist" OR "Frauenarzt" OR "Ginekoloq")',
        "maps_q": "Gynecology Fertility Clinic",
        "pubmed_q": "(IVF OR infertility OR PGT)",
        "ig_q": '("gynecologist" OR "fertility" OR "ivf" OR "kadın doğum" OR "ginekoloq")',
        "email_hook": "Hasta Sadakat Garantili Çapraz Sevk (Referral Retention)"
    },
    "🏥 Tüp Bebek Merkezi Medikal Direktörü / Başhekim (IVF Director)": {
        "linkedin_q": '("IVF" OR "Fertility") ("Medical Director" OR "Founder" OR "Head of" OR "Chief Physician" OR "Clinic Director")',
        "maps_q": "IVF Center Fertility Clinic",
        "pubmed_q": "(assisted reproduction OR in vitro fertilization OR blastocyst)",
        "ig_q": '("ivf clinic" OR "fertility center" OR "tüp bebek" OR "أطفال الأنابيب")',
        "email_hook": "Outsource Mikrogen PGT-A / PGT-M (Sıfır Cihaz Maliyeti, 7-10 Gün TAT)"
    },
    "🔬 Kıdemli Embriyolog / Lab Direktörü (Embryologist)": {
        "linkedin_q": '("Embryologist" OR "Lab Director" OR "Laboratory Director" OR "Clinical Embryologist") ("IVF" OR "Fertility")',
        "maps_q": "IVF Embryology Genetics Laboratory",
        "pubmed_q": "(embryo biopsy OR PGT-A OR NGS OR vitrification)",
        "ig_q": '("embryologist" OR "ivf lab" OR "embriyolog")',
        "email_hook": "IATA 650 Biyopsi Lojistiği + İlk 2 Biyopsi Ücretsiz Pilot Analizi"
    },
    "👨‍⚕️ Üroloji & Androloji Uzmanı (Mikro-TESE / Erkek İnfertilitesi)": {
        "linkedin_q": '("Urologist" OR "Andrologist" OR "Male Infertility") ("Micro-TESE" OR "Andrology" OR "Urology")',
        "maps_q": "Urology Andrology Clinic",
        "pubmed_q": "(azoospermia OR micro-TESE OR sperm DNA fragmentation)",
        "ig_q": '("urologist" OR "andrology" OR "male infertility")',
        "email_hook": "Sperm DNA Hasarı (ROS) + Azospermi Mikro-TESE & NGS Ortak Protokolü"
    },
    "🧬 Tıbbi Onkolog & Genetik Uzmanı (Mikrogen Kanser / PGT-M)": {
        "linkedin_q": '("Medical Oncologist" OR "Clinical Geneticist" OR "Oncology Director" OR "Molecular Pathology")',
        "maps_q": "Oncology Hospital Genetics Laboratory",
        "pubmed_q": "(hereditary cancer OR BRCA OR liquid biopsy OR ctDNA OR NGS)",
        "ig_q": '("oncologist" OR "genetics lab" OR "oncology clinic")',
        "email_hook": "93 Gen Kanser Paneli, Sıvı Biyopsi (ctDNA) & Ücretsiz Sanal Tümör Konseyi"
    },
    "✈️ Sağlık Turizmi Acentesi & Medikal Koordinatör": {
        "linkedin_q": '("Medical Tourism" OR "Health Tourism" OR "Patient Coordinator" OR "International Patient") ("IVF" OR "Healthcare" OR "Turkey")',
        "maps_q": "Medical Tourism Agency",
        "pubmed_q": "(cross-border reproductive care OR medical tourism IVF)",
        "ig_q": '("medical tourism" OR "health tourism" OR "sağlık turizmi")',
        "email_hook": "ST-0625 Yetkili Merkez • Tek Seyahat 17 Gün Express NGS • Şeffaf Kurumsal Protokol"
    }
}


def render_b2b_doctor_finder():
    """Renders the integrated Doctor, Hospital & Clinic Finder + Live Synced 195-Country Directory + Market Expansion Playbook."""
    # Ensure shared session state with Module 9 includes ALL 196 world countries (bilingual TR + EN)
    if (
        "b2b_partners_db" not in st.session_state
        or len(st.session_state["b2b_partners_db"]) < 190
        or "country_display" not in st.session_state["b2b_partners_db"][0]
    ):
        st.session_state["b2b_partners_db"] = get_all_world_b2b_partners()
    partners_db = st.session_state["b2b_partners_db"]

    from data.clinical_data_loader import load_real_clinical_dataset
    if "_cached_world_travel_df" not in st.session_state:
        st.session_state["_cached_world_travel_df"] = get_full_travel_dataframe(load_real_clinical_dataset())
    travel_df = st.session_state["_cached_world_travel_df"]
    total_unique_in_db = len(set(p["country"] for p in partners_db))
    total_world_countries = total_unique_in_db

    _render_html(f"""
    <div style="background: linear-gradient(135deg, rgba(9, 34, 43, 0.95), rgba(14, 47, 59, 0.92)); border: 1.5px solid #00F0FF; border-radius: 12px; padding: 16px 20px; margin-bottom: 14px;">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 6px;">
            <span style="font-size: 16px; font-weight: 800; color: #00F0FF;">
                🔍 Canlı Doktor, Hastane, Klinik &amp; Laboratuvar Bulma Motoru — Tüm Dünya ({total_world_countries} Ülke)
            </span>
            <span style="background: rgba(16, 185, 129, 0.2); border: 1px solid #10B981; color: #6EE7B7; font-size: 11px; padding: 3px 10px; border-radius: 6px; font-weight: 700;">
                Sellbird B2B X-Ray + Modül 9 Canlı Senkronize ({total_unique_in_db} Ülke • {len(partners_db)} Kayıt)
            </span>
        </div>
        <div style="font-size: 12.5px; color: #E2E8F0; line-height: 1.6;">
            Ücretli Apollo/Sales Navigator araçlarına gerek kalmadan <b>dünyadaki tüm {total_world_countries} ülkede</b> (Excel vakası 0 olan tüm ülkeler + Türkiye dahil, Türkçe ve İngilizce aranabilir) <b>Kadın Doğum Uzmanları, IVF Direktörleri, Embriyologlar, Ürologlar, Onkologlar ve Hastaneleri</b> tek tıkla canlı olarak bulun ve havuza kaydedin.
        </div>
    </div>
    """)

    # =========================================================================
    # SECTION 1: 1-CLICK LIVE DOCTOR & HOSPITAL FINDER (ALL 196 WORLD COUNTRIES, TR + EN!)
    # =========================================================================
    world_country_options = []
    country_meta_lookup = {}
    excel_rows = travel_df[travel_df["excel_patients"] > 0].sort_values(by=["excel_patients", "country"], ascending=[False, True])
    other_rows = travel_df[travel_df["excel_patients"] == 0].sort_values(by="country", ascending=True)

    for _, r in excel_rows.iterrows():
        c_en = r["country"]
        c_disp = format_bilingual_country(c_en)
        cnt = int(r["excel_patients"])
        lbl = f"⭐ {c_disp} — {cnt} Excel Vaka ({r['region']})"
        world_country_options.append(lbl)
        country_meta_lookup[lbl] = {"en": c_en, "disp": c_disp, "region": r["region"], "excel": cnt}

    # Include Türkiye + all 141 0-case world countries in alphabetical Turkish order
    zero_case_list = [("Turkey", "Türkiye / Domestic")] + [(r["country"], r["region"]) for _, r in other_rows.iterrows()]
    zero_case_list.sort(key=lambda x: format_bilingual_country(x[0]))
    for c_en, reg in zero_case_list:
        c_disp = format_bilingual_country(c_en)
        lbl = f"🌐 {c_disp} ({reg})"
        world_country_options.append(lbl)
        country_meta_lookup[lbl] = {"en": c_en, "disp": c_disp, "region": reg, "excel": 0}

    # Helper to fetch rich regional hints if country belongs to one of the priority playbooks
    def _get_market_hint(c_en, region):
        for k, v in TARGET_MARKETS_B2B.items():
            if c_en.lower() in v["en_loc"].lower():
                return v
        return {
            "en_loc": c_en,
            "cities": [],
            "local_terms": "IVF OR Fertility OR Gynecology OR Oncology OR Genetics",
            "why": f"{c_en} ({region}) pazarında yerel PGT/NGS veya ileri androloji altyapısı kısıtlı olan klinikler için GEN-ART Ankara ST-0625 ve Mikrogen Genetik güçlü bir referans merkezidir.",
            "best_offer": "Outsource Mikrogen NGS/PGT-M (7–10 iş günü) veya Hasta Sadakat Garantili Çapraz Sevk (17 Gün Express NGS)."
        }

    f1, f2, f3 = st.columns([1.3, 1.2, 0.9])
    with f1:
        sel_country_lbl = st.selectbox(f"🌍 1. Hedef Ülke Seçin (Tüm {total_world_countries} Dünya Ülkesi):", world_country_options, index=0, key="b2b_finder_world_country")
    c_meta = country_meta_lookup[sel_country_lbl]
    c_en_sel = c_meta["en"]
    mkt_info = _get_market_hint(c_en_sel, c_meta["region"])

    with f2:
        sel_spec = st.selectbox("👨‍⚕️ 2. Ulaşmak İstediğiniz Doktor / Kurum Tipi:", list(SPECIALTY_PROFILES.keys()), index=0, key="b2b_finder_spec")
    with f3:
        city_opts = ["Tüm Ülke"] + mkt_info.get("cities", [])
        sel_city = st.selectbox("📍 3. Şehir Odakla:", city_opts, index=0, key="b2b_finder_city")

    c_extra1, c_extra2 = st.columns([1.5, 1.5])
    with c_extra1:
        custom_city = st.text_input("✏️ Veya Özel Şehir Yazın (Opsiyonel):", placeholder=f"Örn: {c_en_sel} başkenti veya hedef şehir...", key="b2b_finder_custom_city")
    with c_extra2:
        extra_kw = st.text_input("🔎 Ek Anahtar Kelime (Opsiyonel):", placeholder="Örn: Turkish, PGT, Oncology, Private Clinic...", key="b2b_finder_extra_kw")

    spec_info = SPECIALTY_PROFILES[sel_spec]
    loc_str = custom_city.strip() if custom_city.strip() else (sel_city if sel_city != "Tüm Ülke" else c_en_sel)
    kw_part = f' "{extra_kw.strip()}"' if extra_kw.strip() else ""

    # Build 5 Live High-Precision Prospecting Queries
    q_linkedin = f'site:linkedin.com/in {spec_info["linkedin_q"]} "{loc_str}"{kw_part}'
    q_maps = f'{spec_info["maps_q"]} {loc_str} {extra_kw.strip()}'.strip()
    q_emails = f'({mkt_info["local_terms"]}) "{loc_str}" ("team" OR "doctors" OR "contact" OR "email" OR "@"){kw_part}'
    q_pubmed = f'{spec_info["pubmed_q"]} AND ({loc_str}[Affiliation])'
    q_instagram = f'site:instagram.com {spec_info["ig_q"]} "{loc_str}"{kw_part}'

    url_linkedin = f"https://www.google.com/search?q={quote_plus(q_linkedin)}"
    url_maps = f"https://www.google.com/maps/search/{quote_plus(q_maps)}"
    url_emails = f"https://www.google.com/search?q={quote_plus(q_emails)}"
    url_pubmed = f"https://pubmed.ncbi.nlm.nih.gov/?term={quote_plus(q_pubmed)}"
    url_instagram = f"https://www.google.com/search?q={quote_plus(q_instagram)}"

    # Render 5 Direct 1-Click Live Search Action Cards
    _render_html(f"""
    <div style="background: rgba(14, 47, 59, 0.72); border: 1px solid rgba(24, 174, 187, 0.38); border-radius: 10px; padding: 14px 16px; margin-top: 8px; margin-bottom: 14px;">
        <div style="font-size: 13.5px; font-weight: 800; color: #FFFFFF; margin-bottom: 10px;">
            ⚡ Tek Tıkla Canlı Doktor &amp; Hastane Arama Kanalları — Hedef: <span style="color:#00F0FF;">{loc_str}</span> • <span style="color:#FFA34D;">{sel_spec.split('(')[0].strip()}</span>
        </div>
        <div style="display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-bottom: 12px;">
            <a href="{url_linkedin}" target="_blank" style="text-decoration:none; background: rgba(10, 102, 194, 0.25); border: 1.5px solid #38BDF8; border-radius: 8px; padding: 10px; text-align:center; color:#FFFFFF;">
                <div style="font-size: 18px;">💼</div>
                <div style="font-size: 12px; font-weight: 800; color: #38BDF8; margin-top:2px;">LinkedIn X-Ray</div>
                <div style="font-size: 10.5px; color: #CBD5E1; margin-top:2px;">İsimli Doktor &amp; Direktör Bul</div>
            </a>
            <a href="{url_maps}" target="_blank" style="text-decoration:none; background: rgba(16, 185, 129, 0.2); border: 1.5px solid #10B981; border-radius: 8px; padding: 10px; text-align:center; color:#FFFFFF;">
                <div style="font-size: 18px;">🏥</div>
                <div style="font-size: 12px; font-weight: 800; color: #34D399; margin-top:2px;">Google Haritalar</div>
                <div style="font-size: 10.5px; color: #CBD5E1; margin-top:2px;">Klinik, Telefon &amp; Web Sitesi</div>
            </a>
            <a href="{url_emails}" target="_blank" style="text-decoration:none; background: rgba(245, 130, 31, 0.2); border: 1.5px solid #F5821F; border-radius: 8px; padding: 10px; text-align:center; color:#FFFFFF;">
                <div style="font-size: 18px;">📧</div>
                <div style="font-size: 12px; font-weight: 800; color: #FFA34D; margin-top:2px;">E-posta &amp; Ekip Ara</div>
                <div style="font-size: 10.5px; color: #CBD5E1; margin-top:2px;">Klinik Hekim Kadrosu &amp; Mail</div>
            </a>
            <a href="{url_pubmed}" target="_blank" style="text-decoration:none; background: rgba(139, 92, 246, 0.22); border: 1.5px solid #A855F7; border-radius: 8px; padding: 10px; text-align:center; color:#FFFFFF;">
                <div style="font-size: 18px;">🎓</div>
                <div style="font-size: 12px; font-weight: 800; color: #C084FC; margin-top:2px;">PubMed Akademik</div>
                <div style="font-size: 10.5px; color: #CBD5E1; margin-top:2px;">Yayın Yapan Prof &amp; Kurumsal Mail</div>
            </a>
            <a href="{url_instagram}" target="_blank" style="text-decoration:none; background: rgba(236, 72, 153, 0.2); border: 1.5px solid #F472B6; border-radius: 8px; padding: 10px; text-align:center; color:#FFFFFF;">
                <div style="font-size: 18px;">📸</div>
                <div style="font-size: 12px; font-weight: 800; color: #F472B6; margin-top:2px;">Instagram Hekim</div>
                <div style="font-size: 10.5px; color: #CBD5E1; margin-top:2px;">Dijital Aktif Doktor &amp; Klinik</div>
            </a>
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-size: 12px; line-height: 1.55;">
            <div style="background: rgba(9, 34, 43, 0.7); padding: 10px 12px; border-radius: 8px; border-left: 3px solid #00F0FF; color: #E2E8F0;">
                <b style="color:#00F0FF;">🎯 {c_en_sel} Pazarında Neden Fırsat Var?</b><br/>{mkt_info['why']}
            </div>
            <div style="background: rgba(9, 34, 43, 0.7); padding: 10px 12px; border-radius: 8px; border-left: 3px solid #10B981; color: #ECFDF5;">
                <b style="color:#34D399;">🤝 Hekimi İkna Eden 1 Numaralı Teklif ({spec_info['email_hook']}):</b><br/>{mkt_info['best_offer']}
            </div>
        </div>
    </div>
    """)

    # Sellbird Ready-to-Use LinkedIn + Cold Email Playbook for the Selected Country & Doctor
    with st.expander("✉️ Bulduğunuz Doktora Nasıl Ulaşacaksınız? (Sellbird 3-Adımlı LinkedIn & E-posta Şablonu — Kopyala-Yapıştır)", expanded=False):
        s_c1, s_c2 = st.columns(2)
        with s_c1:
            st.markdown("**💼 LinkedIn Warm-Up & Bağlantı Dizisi (`company/genart-global`)**")
            st.code(f"""ADIM 1 (Bağlantı İsteği — Satış Yapmadan, <300 karakter):
"Hello Dr. [Soyadı] — I noticed your work in reproductive medicine/genetics in {loc_str}. We run GEN-ART IVF & Mikrogen Genetics Center in Ankara and love connecting with senior peers across {c_en_sel}. Would be glad to connect."

ADIM 2 (Bağlantı Kabulünden 2 Gün Sonra — Kısa Soru, Link Yok):
"Thanks for connecting, Dr. [Soyadı]! Quick peer question: for patients in {loc_str} who need rapid PGT-A/PGT-M (NGS) or complex male infertility support, how are you currently managing turnaround times?"

ADIM 3 (Yanıt Gelirse — Düşük Baskılı Teklif):
"That makes total sense. Because our Mikrogen genetics lab is inside our Ankara clinic, we return PGT reports in 7–10 days (and 17-day single-trip fresh transfers) — and patients always return to their referring doctor for prenatal follow-up. Happy to share our doctor-to-doctor protocol if useful — no pressure at all." """, language="markdown")
        with s_c2:
            st.markdown("**📧 Soğuk E-posta Dizisi (3 E-posta • Kısa & Yapay Zeka Klişesiz)**")
            st.code(f"""KONU: {loc_str} PGT / complex IVF referral question — GEN-ART Ankara

Dr. [Soyadı],

Saw your clinic's focus on fertility/women's health in {loc_str}.

Many doctors we speak with in {c_en_sel} run into the same bottleneck: sending embryo biopsies or cancer genetics samples abroad takes 3–4 weeks, or referring IVF patients means losing prenatal follow-up.

At GEN-ART & Mikrogen Genetics Center (Ankara, Ministry Licensed ST-0625), we work strictly on a doctor-to-doctor basis:
- Outsource NGS / PGT-A / PGT-M / Oncology panels (7–10 business days, IATA 650 courier)
- Or shared-care IVF: you manage stimulation locally, patient visits Ankara only for OPU/transfer, and returns directly to you once pregnant.

Would you be open to reviewing our 1-page physician protocol (or testing 2 pilot samples free)?

Best regards,
[Adınız / Göreviniz]
GEN-ART Global & Mikrogen Genetics Center, Ankara
LinkedIn: linkedin.com/company/genart-global | Web: genart.com.tr""", language="markdown")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # =========================================================================
    # SECTION 2: LIVE SYNCED ALL-WORLD 195-COUNTRY B2B DIRECTORY (MODÜL 4 & 9)
    # =========================================================================
    _render_html(f"""
    <div class="section-card">
        <div class="section-header">
            <span>🏥 Tüm Dünya Uluslararası Hastane, Klinik, Lab &amp; Doktor Havuzu ({total_unique_in_db} Ülke • {len(partners_db)} Kayıt)</span>
            <span class="tag">Modül 9 Senkronize • Canlı LinkedIn &amp; Harita Linkleri</span>
        </div>
        <div style="font-size: 12.5px; color: #CBD5E1; line-height: 1.55;">
            Tüm <b>{total_unique_in_db} dünya ülkesi</b> (en üstte <code>yabancilar4.xlsx</code>'te hastamız gelen 54 öncelikli ülke ve 71 gerçek referans hastane/üniversite merkezi, devamında tüm dünya ülkeleri) canlı LinkedIn doktor taraması ve Google Haritalar hastane linkleriyle listelenmiştir.
        </div>
    </div>
    """)

    df_p = pd.DataFrame(partners_db)
    if "excel_patients" not in df_p.columns:
        df_p["excel_patients"] = 0
    if "country_display" not in df_p.columns:
        df_p["country_display"] = df_p["country"].map(format_bilingual_country)

    p_c0, p_c1, p_c2, p_c3 = st.columns([1.15, 1.25, 1.15, 0.8])
    with p_c0:
        scope_p = st.selectbox(
            "🌐 Kapsam:",
            [
                f"🌍 Tüm Dünya ({total_unique_in_db} Ülke — 0 Vaka Dahil)",
                "⭐ Excel Hasta Ülkeleri (54 Ülke)",
                "🆕 Excel Vakası 0 Olan Yeni Pazarlar (142 Ülke)",
                "🏥 Detaylı Referans Hastaneler (72+ Merkez)"
            ],
            index=0,
            key="b2b_dir_scope"
        )
    # Build complete 196-country bilingual filter dropdown (ALWAYS includes ALL countries, including 0-case!)
    all_bilingual_countries = sorted(df_p["country_display"].unique().tolist())
    with p_c1:
        p_countries = [f"Tüm Ülkeler ({len(all_bilingual_countries)} Ülke — TR/EN Ara)"] + all_bilingual_countries
        sel_p_country = st.selectbox("🇺🇳 Ülkeye Göre Filtrele (Türkçe veya İngilizce Yazın):", p_countries, index=0, key="b2b_dir_country")
    with p_c2:
        p_search = st.text_input("🔎 Hastane, Doktor, Şehir veya Ülke Ara:", placeholder="Örn: Almanya, Mısır, Japonya, Bakü, Erbil...", key="b2b_dir_search")
    with p_c3:
        st.markdown("<div style='height: 26px;'></div>", unsafe_allow_html=True)
        st.download_button(
            "📥 Tüm Listeyi İndir (.CSV)",
            data=df_p.to_csv(index=False).encode("utf-8-sig"),
            file_name="GEN_ART_B2B_Tum_Dunya_196_Ulke_Doktor_ve_Hastane.csv",
            mime="text/csv",
            use_container_width=True,
            key="dl_b2b_dir_mod4"
        )

    view_p = df_p.copy()
    if scope_p.startswith("⭐ Excel"):
        view_p = view_p[view_p["excel_patients"] > 0]
    elif scope_p.startswith("🆕 Excel Vakası 0"):
        view_p = view_p[view_p["excel_patients"] == 0]
    elif scope_p.startswith("🏥 Detaylı"):
        view_p = view_p[~view_p["institution_type"].str.contains("Tarama Havuzu", case=False, na=False)]

    if not sel_p_country.startswith("Tüm Ülkeler"):
        view_p = view_p[view_p["country_display"] == sel_p_country]
    if p_search.strip():
        sq = p_search.strip().lower()
        view_p = view_p[
            view_p["country"].str.lower().str.contains(sq, na=False)
            | view_p["country_display"].str.lower().str.contains(sq, na=False)
            | view_p["institution_name"].str.lower().str.contains(sq, na=False)
            | view_p["contact_name"].str.lower().str.contains(sq, na=False)
            | view_p["city"].str.lower().str.contains(sq, na=False)
            | view_p["specialty"].str.lower().str.contains(sq, na=False)
            | view_p["market_info"].str.lower().str.contains(sq, na=False)
        ]

    st.caption(f"📊 Gösterilen: **{len(view_p)} kayıt** • **{view_p['country'].nunique()} ülke** (Toplam havuz: {len(df_p)} kayıt / {total_unique_in_db} dünya ülkesi)")

    st.dataframe(
        view_p[["country_display", "excel_patients", "city", "institution_name", "contact_name", "specialty", "linkedin_url", "website", "status"]].rename(columns={
            "country_display": "Ülke (TR / EN)",
            "excel_patients": "Excel Vaka",
            "city": "Şehir",
            "institution_name": "Hastane / Klinik / Lab",
            "contact_name": "Doktor / Karar Verici",
            "specialty": "Uzmanlık",
            "linkedin_url": "LinkedIn Doktor Ara",
            "website": "Web / Harita",
            "status": "Durum"
        }),
        use_container_width=True,
        height=390,
        hide_index=True,
        column_config={
            "LinkedIn Doktor Ara": st.column_config.LinkColumn("LinkedIn Doktor Ara", display_text="Doktorları Aç 🔗"),
            "Web / Harita": st.column_config.LinkColumn("Web / Harita", display_text="Hastane / Harita 🏥")
        }
    )

    # Inline Quick Add New Doctor / Hospital Form (Syncs Live with Module 9!)
    with st.expander("➕ Canlı Taramada Bulduğunuz Yeni Doktor / Hastane / Kliniği Havuza Ekle", expanded=False):
        with st.form("b2b_quick_add_doctor_form", clear_on_submit=True):
            a1, a2, a3 = st.columns(3)
            with a1:
                n_country = st.text_input("Ülke *", placeholder="Örn: Germany, Iraq, Azerbaijan")
                n_city = st.text_input("Şehir *", placeholder="Örn: Berlin, Erbil, Bakü")
                n_inst = st.text_input("Hastane / Klinik / Lab Adı *", placeholder="Örn: Kinderwunschzentrum Berlin")
            with a2:
                n_doc = st.text_input("Doktor / Karar Verici Adı *", placeholder="Örn: Dr. Ayşe Yılmaz")
                n_spec = st.text_input("Uzmanlık *", placeholder="Örn: Kadın Doğum / IVF / Onkoloji")
                n_phone = st.text_input("Telefon / WhatsApp", placeholder="+49 ...")
            with a3:
                n_email = st.text_input("E-posta", placeholder="dr@clinic.de")
                n_li = st.text_input("LinkedIn / Web Adresi", placeholder="https://linkedin.com/in/...")
                n_status = st.selectbox("Temas Durumu", [
                    "Potansiyel / Aday Kurum (İletişim Kurulmadı)",
                    "İlk Mesaj / E-posta Gönderildi",
                    "Online Toplantı Planlandı",
                    "Aktif & Sözleşmeli Partner"
                ])
            n_notes = st.text_input("Pazar & Görüşme Notu", placeholder="Örn: PGT-A için hasta yönlendirmeye sıcak bakıyor")
            submitted = st.form_submit_button("✅ Doktoru / Hastaneyi Havuza Kaydet (Modül 4 & 9 Senkronize)", use_container_width=True)
            if submitted:
                if n_country.strip() and n_inst.strip() and n_doc.strip():
                    st.session_state["b2b_partners_db"].insert(0, {
                        "id": f"NEW-{len(st.session_state['b2b_partners_db']) + 1:02d}",
                        "country": n_country.strip(),
                        "country_display": format_bilingual_country(n_country.strip()),
                        "excel_patients": 0,
                        "city": n_city.strip() or "-",
                        "institution_name": n_inst.strip(),
                        "institution_type": "Özel Klinik / Hastane",
                        "contact_name": n_doc.strip(),
                        "title": n_spec.strip() or "Uzman Hekim",
                        "specialty": n_spec.strip() or "IVF / Kadın Doğum",
                        "phone": n_phone.strip() or "-",
                        "email": n_email.strip() or "-",
                        "linkedin_url": n_li.strip() or "https://www.linkedin.com",
                        "website": n_li.strip() or "-",
                        "market_info": n_notes.strip() or "Modül 4 canlı doktor bulucu üzerinden eklendi.",
                        "status": n_status,
                        "sample_logistics": "Planlama Aşamasında",
                        "priority": "Çok Yüksek"
                    })
                    st.success(f"✅ {n_doc} ({n_inst}) başarıyla havuza eklendi! Hem burada hem Modül 9'da görünecektir.")
                    st.rerun()
                else:
                    st.warning("Lütfen en az Ülke, Hastane/Klinik Adı ve Doktor Adı alanlarını doldurun.")
