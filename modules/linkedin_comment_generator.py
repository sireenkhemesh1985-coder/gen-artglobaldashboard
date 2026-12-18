"""
GEN-ART Global Patient Intelligence - LinkedIn Comment Suggestion Generator
Analyzes a pasted LinkedIn post (in TR/EN/DE/AR) and generates 4 human, Sellbird-compliant,
zero-cliché comment recommendations (First Comment CTA, Engagement Question, Clinical Depth, Short Human Voice)
plus a quick LinkedIn algorithm & ST-0625 health check on the post text.
"""

import os
import re
import json
import urllib.request
from datetime import datetime
import streamlit as st
from utils.components import render_kpi_card
from utils.ai_memory_store import load_ai_memories


def _render_html(html_str: str):
    lines = [line.strip() for line in html_str.strip().split("\n") if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


# Quick sample LinkedIn posts so the user can test in 1 click
SAMPLE_LINKEDIN_POSTS = {
    "express_ngs": (
        "Cross-border IVF patients often face the same hidden burden: embryos are biopsied, frozen, and sent to an external genetics lab—forcing families to fly back to Turkey a second time weeks later.\n\n"
        "At GEN-ART & Mikrogen Genetics Center in Ankara, keeping our accredited molecular genetics lab inside the clinic enables our 17-day Express NGS protocol—helping eligible couples complete stimulation, genetic screening, and transfer in a single calm trip to Ankara."
    ),
    "b2b_doctor": (
        "Yurt dışındaki kadın doğum uzmanları ve tüp bebek merkezleriyle konuşurken en sık duyduğumuz iki konu: embriyo biyopsisi ve onkoloji genetik panellerinde 3-4 haftayı bulan bekleme süreleri ve hasta yönlendirildiğinde takibin kopması.\n\n"
        "GEN-ART Ankara & Mikrogen Genetik olarak hekimden hekime şeffaf iş birliği modeliyle çalışıyoruz: 7-10 iş gününde NGS raporlama ve hasta sadakat garantili ortak takip."
    ),
    "pre_tests": (
        "Ankara'ya tedavi için gelmeden önce kendi ülkenizde tamamlayacağınız ön tetkikler (Karyotip, bazal hormonlar, seroloji, Spermiogram) hem gereksiz uçuş stresini önler hem de ilk günden kişiye özel protokolünüzün hazır olmasını sağlar.\n\n"
        "Uzaktan takip modelimizle OPU ve embriyo transferi konaklama sürelerini minimuma indiriyoruz."
    )
}


# Topic detection map for genuine, context-aware comment generation
TOPIC_PROFILES = [
    {
        "id": "express_ngs",
        "keywords": ["17 gün", "17 gun", "17-day", "24 saat", "24-hour", "24 stunden", "express ngs", "express pgt", "pgt-a", "down sendrom", "mikroskop", "taze transfer", "fresh transfer", "tek seyahat", "single trip", "iki kez uç", "fly twice", "dondur"],
        "label_tr": "24 Saat Express PGT-A & 17 Gün Tek Seyahat",
        "label_en": "24-Hour Express PGT-A & Single-Trip IVF",
        "insight_tr": "Mikroskop embriyonun kromozomal yapısını tek başına göstermez; yerinde Mikrogen genetik laboratuvarımızda Express PGT-A sonuçları yalnızca 24 saat içinde hazır olduğu için zaman kaybı ve 2. seyahat yükü olmadan sağlıklı embriyo transferi planlanır. (GEN-ART — Bilimin ışığında, geleceğe umutla.)",
        "insight_en": "Microscopy alone cannot reveal an embryo's chromosomal health; with our in-house Mikrogen genetics lab delivering Express PGT-A results in just 24 hours, couples avoid external delays and complete transfer without a second flight.",
        "insight_de": "Ein Mikroskop allein zeigt die chromosomale Gesundheit eines Embryos nicht. Mit GEN-ART Express PGT-A in Ankara liegen die genetischen Ergebnisse bereits nach 24 Stunden vor – ohne wochenlanges Warten und ohne zweiten Flug.",
        "insight_ar": "المجهر وحده لا يكشف البنية الكروموسومية للجنين؛ ومع تقنية Express PGT-A في مختبرنا الداخلي بأنقرة تصدر النتائج الجينية خلال 24 ساعة فقط لتخطيط نقل الأجنة السليمة دون تأخير.",
        "question_tr": "Sizce uluslararası tüp bebek hastaları için en belirleyici fark hangisi: Express PGT-A sonucunun yalnızca 24 saatte çıkması mı, yoksa tüm sürecin aynı kıdemli hekimle tek seyahatte tamamlanması mı?",
        "question_en": "For colleagues working with cross-border fertility patients: what creates the biggest relief for your couples right now—24-hour Express PGT-A turnaround, or avoiding multi-trip travel logistics?",
        "question_de": "Was ist für internationale Kinderwunschpaare aus Ihrer Erfahrung der größte Unterschied: 24-Stunden-Express-PGT-A-Ergebnisse oder eine planbare Behandlung in nur einer Reise?",
        "question_ar": "من واقع خبرتكم مع المرضى القادمين من الخارج: ما العامل الأكثر راحة للأزواج؟ صدور نتائج Express PGT-A خلال 24 ساعة أم إتمام العلاج في رحلة واحدة؟"
    },
    {
        "id": "b2b_referral",
        "keywords": ["b2b", "hekim", "doktor", "doctor", "physician", "referral", "yönlendirme", "ortak takip", "outsource", "klinik", "hastane", "hospital", "partner", "iş birliği", "collaboration", "colleague"],
        "label_tr": "Hekimden Hekime (B2B) İş Birliği & Dış Lab",
        "label_en": "Doctor-to-Doctor Collaboration & Outsource Lab",
        "insight_tr": "B2B iş birliklerinde en hassas nokta hasta sadakati: stimülasyonu ve gebelik sonrası takibi tamamen yerel hekimde bırakan şeffaf ortak takip modeli iki taraf için de sürdürülebilir güven yaratıyor.",
        "insight_en": "In cross-border physician partnerships, patient continuity matters most: keeping stimulation and prenatal follow-up with the referring doctor builds long-term clinical trust.",
        "insight_de": "Bei grenzüberschreitenden Arztkooperationen ist Kontinuität entscheidend: Vor- und Nachsorge bleiben vollständig bei der betreuenden Praxis vor Ort.",
        "insight_ar": "في التعاون الطبي بين الأطباء، يبقى الحفاظ على متابعة الطبيب المحلي لمريضته قبل وبعد الإجراء هو الأساس لبناء شراكة طويلة الأمد.",
        "question_tr": "Yurt dışı hasta veya numune yönlendirmelerinde bir referans laboratuvarından ilk beklentiniz nedir: 7–10 günlük hızlı raporlama mı, yoksa doğrudan hekimden hekime vaka konseyi erişimi mi?",
        "question_en": "For fertility and oncology directors evaluating a reference genetics lab: what matters more in practice—7–10 day NGS turnaround, or direct case discussions with the lab geneticists?",
        "question_de": "Worauf legen Sie bei einem Referenz-Genetiklabor den größten Wert: kurze Befundzeiten (7–10 Tage) oder der direkte fachliche Austausch mit den Humangenetikern?",
        "question_ar": "ما المعيار الأهم بالنسبة لكم عند اختيار مختبر جيني مرجعي: سرعة صدور تقارير NGS خلال 7–10 أيام أم التواصل المباشر مع استشاريي الوراثة لمناقشة الحالات؟"
    },
    {
        "id": "pgt_genetics",
        "keywords": ["pgt", "pgd", "ngs", "genetik", "genetic", "mikrogen", "karyotip", "karyotype", "embryoseq", "sma", "talasemi", "thalassemia", "hla", "mozaik", "mosaic", "kromozom", "biopsy", "biyopsi"],
        "label_tr": "İleri Üreme Genetiği (PGT-A / PGT-M / PGT-HLA)",
        "label_en": "Advanced Reproductive Genetics (PGT-A / PGT-M / PGT-HLA)",
        "insight_tr": "Özellikle ileri anne yaşı, tekrarlayan kayıplar ve tek gen hastalıklarında (SMA, Talasemi) klinik embriyoloji ile moleküler genetiğin aynı çatı altında konuşması hata payını en aza indiriyor.",
        "insight_en": "In advanced maternal age, recurrent loss, and single-gene conditions (SMA, Thalassemia), having embryology and molecular genetics under one roof makes every protocol decision sharper.",
        "insight_de": "Gerade bei wiederholten Fehlgeburten oder monogenen Erkrankungen sorgt die enge Verzahnung von Embryologie und Molekulargenetik unter einem Dach für deutlich präzisere Entscheidungen.",
        "insight_ar": "في حالات الفشل المتكرر أو الأمراض الوراثية أحادية الجين (مثل الثلاسيميا وSMA)، يرفع تكامل مختبر الأجنة مع الوراثة الجزيئية تحت سقف واحد من دقة القرار العلاجي.",
        "question_tr": "PGT-A ve PGT-M süreçlerinde hastalardan en sık aldığınız soru hangisi? Bizimle yorumlarda paylaşabilirsiniz, bir sonraki içerikte ele alalım.",
        "question_en": "Which question do couples ask you most frequently before deciding on PGT-A or PGT-M? Share it below—we would love to address it in our next clinical note.",
        "question_de": "Welche Frage stellen Paare vor einer PGT-A- oder PGT-M-Entscheidung am häufigsten? Teilen Sie Ihre Erfahrung gerne in den Kommentaren.",
        "question_ar": "ما أكثر سؤال يطرحه الأزواج قبل اتخاذ قرار الفحص الجيني للأجنة (PGT-A أو PGT-M)؟ شاركونا في التعليقات لنخصص له منشوراً علمياً مفصلاً."
    },
    {
        "id": "oncology",
        "keywords": ["kanser", "cancer", "onkoloji", "oncology", "brca", "ctdna", "likit", "liquid biopsy", "hrd", "tümör", "tumor", "somatik", "somatic", "herediter", "93 gen"],
        "label_tr": "Onkoloji Genetiği & Hedefe Yönelik Tanı",
        "label_en": "Oncology Genetics & Precision Diagnostics",
        "insight_tr": "Somatik tümör panelleri, HRD skoru ve likit biyopsi (ctDNA) sonuçlarının 7–10 iş gününde NCCN/ESMO uyumlu raporlanması, medikal onkologların hedefe yönelik tedaviye zaman kaybetmeden başlamasını sağlıyor.",
        "insight_en": "Delivering NCCN/ESMO-aligned somatic panels, HRD, and liquid biopsy (ctDNA) reports within 7–10 business days directly shortens time-to-targeted therapy.",
        "insight_de": "NCCN/ESMO-konforme Befunde für somatische Panels, HRD und Liquid Biopsy (ctDNA) innerhalb von 7–10 Werktagen verkürzen den Weg zur zielgerichteten Therapie spürbar.",
        "insight_ar": "إصدار تقارير الأورام الجزيئية والخزعة السائلة (ctDNA) وفق إرشادات NCCN/ESMO خلال 7–10 أيام عمل يختصر وقت بدء العلاج الموجه للمريض.",
        "question_tr": "Klinik pratiğinizde likit biyopsi (ctDNA) ve kapsamlı genomik profillemeye erişimde en büyük darboğaz süre mi yoksa numune lojistiği mi?",
        "question_en": "In your oncology workflow, what is currently the tighter bottleneck for comprehensive genomic profiling—report turnaround time or sample logistics?",
        "question_de": "Wo liegt in Ihrem onkologischen Alltag aktuell der größere Engpass beim umfassenden genomischen Profiling: Befundlaufzeit oder Probenlogistik?",
        "question_ar": "في ممارستكم السريرية للأورام، أين يكمن التحدي الأكبر حالياً في الفحوصات الجينومية الشاملة: مدة التقرير أم لوجستيات نقل العينات؟"
    },
    {
        "id": "andrology",
        "keywords": ["erkek", "male", "sperm", "spermiogram", "azospermi", "azoospermia", "mikro-tese", "micro-tese", "androloji", "andrology", "dna hasarı", "dna fragmentation", "ros"],
        "label_tr": "İleri Androloji, Spermiogram & Mikro-TESE",
        "label_en": "Advanced Andrology, Spermiogram & Micro-TESE",
        "insight_tr": "Rutin spermiogram normal görünse bile tekrarlayan başarısızlıklarda Sperm DNA Hasarı (ROS) ve genetik değerlendirme, doğru protokolün kırılma noktası olabiliyor.",
        "insight_en": "Even when a standard semen analysis looks borderline or normal, evaluating Sperm DNA Fragmentation (ROS) and male genetics often explains repeated implantation failure.",
        "insight_de": "Selbst bei unauffälligem Standard-Spermiogramm liefern Spermien-DNA-Fragmentation (ROS) und genetische Abklärung oft den entscheidenden Hinweis bei wiederholtem Implantationsversagen.",
        "insight_ar": "حتى عندما يبدو تحليل السائل المنوي الروتيني طبيعياً، يكشف فحص تكسر الحمض النووي للحيوان المنوي (ROS) أحياناً السبب الخفي وراء تكرار فشل الانغراس.",
        "question_tr": "Tekrarlayan IVF başarısızlıklarında erkek faktörü ve sperm DNA hasarı değerlendirmesini kaçıncı denemede devreye alıyorsunuz?",
        "question_en": "In recurrent IVF failure, at what stage do you typically recommend Sperm DNA Fragmentation testing alongside standard semen analysis?",
        "question_de": "Ab welchem Versuch empfehlen Sie bei wiederholtem IVF-Misserfolg standardmäßig eine Spermien-DNA-Fragmentationsanalyse?",
        "question_ar": "في حالات الفشل المتكرر لأطفال الأنابيب، متى توصون بإجراء فحص تكسر الحمض النووي للحيوانات المنوية إلى جانب التحليل الروتيني؟"
    },
    {
        "id": "remote_pretests",
        "keywords": ["uzaktan", "remote", "ön test", "on test", "pre-arrival", "hazırlık", "ankara", "esenboğa", "vize", "visa", "st-0625", "seyahat", "travel", "journey", "konaklama"],
        "label_tr": "Uzaktan Takip, Ön Testler & Ankara Hasta Yolculuğu",
        "label_en": "Remote Monitoring, Pre-Arrival Tests & Ankara Journey",
        "insight_tr": "Ön tetkiklerin (Karyotip, bazal hormonlar, seroloji, Spermiogram) gelmeden önce incelenmesi ve uzaktan takip modeli sayesinde hastalar Ankara'da minimum konaklamayla (OPU maks. 3 gün / transfer 2 gün) stressiz bir süreç yaşıyor.",
        "insight_en": "Reviewing mandatory pre-arrival tests before departure and coordinating remote monitoring lets patients keep their Ankara stay calm, predictable, and focused on clinical care.",
        "insight_de": "Durch die digitale Vorabprüfung der Befunde und koordiniertes Remote-Monitoring lässt sich der Aufenthalt in Ankara planbar, ruhig und deutlich kürzer gestalten.",
        "insight_ar": "مراجعة الفحوصات المسبقة عن بُعد وتنسيق المتابعة الطبية قبل السفر يجعل إقامة المريض في أنقرة قصيرة ومنظمة وبأقل قدر من التوتر.",
        "question_tr": "Yurt dışından tedavi planlayan hastaların en çok zorlandığı aşama hangisi oluyor: ön test hazırlığı mı, yoksa işten izin ve seyahat takvimi planlamak mı?",
        "question_en": "For international patients planning fertility care abroad, which step usually feels most overwhelming first—completing pre-arrival tests locally, or coordinating work leave and flight dates?",
        "question_de": "Welcher Schritt ist für Paare bei einer Auslandsbehandlung anfangs die größte Hürde: die Voruntersuchungen zu Hause oder die zeitliche Abstimmung mit Beruf und Flug?",
        "question_ar": "ما المرحلة التي يجدها المرضى القادمون من الخارج الأكثر صعوبة في البداية: تجهيز الفحوصات المسبقة في بلدهم أم تنسيق الإجازة ومواعيد السفر؟"
    }
]


def _detect_topic(post_text: str):
    low = post_text.lower()
    best = None
    best_hits = 0
    for prof in TOPIC_PROFILES:
        hits = sum(1 for kw in prof["keywords"] if kw in low)
        if hits > best_hits:
            best_hits = hits
            best = prof
    if best is None:
        return {
            "id": "general_ivf",
            "label_tr": "Tüp Bebek, Kadın Sağlığı & Uluslararası Hasta Deneyimi",
            "label_en": "IVF, Women's Health & International Patient Care",
            "insight_tr": "Kanıta dayalı tıp, kıdemli hekim sürekliliği ve yerinde Mikrogen genetik laboratuvarı birleştiğinde hem klinik netlik hem hasta güveni kalıcı olarak yükseliyor.",
            "insight_en": "Combining evidence-based reproductive medicine, senior physician continuity, and in-house molecular genetics builds lasting clarity for both couples and referring doctors.",
            "insight_de": "Die Kombination aus evidenzbasierter Reproduktionsmedizin, fester ärztlicher Betreuung und eigenem Genetiklabor schafft nachhaltige Klarheit.",
            "insight_ar": "الجمع بين الطب المبني على الأدلة، واستمرارية متابعة الطبيب المختص، والمختبر الجيني الداخلي يمنح الأزواج والأطباء وضوحاً وثقة حقيقية.",
            "question_tr": "Bu konuda sizin klinik gözleminiz veya en çok karşılaştığınız soru nedir? Yorumlarda konuşalım.",
            "question_en": "What has been your biggest observation or most common patient question on this topic? Would love to hear your perspective below.",
            "question_de": "Welche Beobachtung oder Patientenfrage begegnet Ihnen zu diesem Thema am häufigsten? Teilen Sie Ihre Sicht gerne unten.",
            "question_ar": "ما أبرز ملاحظة أو سؤال يواجهكم حول هذا الموضوع؟ يسعدنا قراءة آرائكم في التعليقات."
        }
    return best


def _extract_focus_snippet(post_text: str) -> str:
    """Pulls a clean short phrase from the first meaningful line of the user's post."""
    lines = [ln.strip() for ln in post_text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        return ""
    first = re.sub(r"https?://\S+", "", lines[0]).strip()
    if len(first) > 95:
        first = first[:92].rsplit(" ", 1)[0] + "..."
    return first


def _audit_linkedin_post(post_text: str):
    """Runs fast LinkedIn algorithm & ST-0625 compliance checks on the user's pasted text."""
    warnings = []
    goods = []
    char_len = len(post_text.strip())
    hashtags = re.findall(r"#\w+", post_text)
    has_url = bool(re.search(r"https?://|www\.", post_text, re.I))

    if has_url:
        warnings.append("Ana gönderi metninde dış link tespit edildi — LinkedIn algoritması dış linkli gönderilerin erişimini düşürür. Linki metinden çıkarıp **1. Yorum** içine taşımanız önerilir.")
    else:
        goods.append("Ana metinde dış link yok — linki ilk yoruma koymak için algoritma açısından ideal.")

    if len(hashtags) > 5:
        warnings.append(f"Metinde {len(hashtags)} adet hashtag var (Sellbird kuralı: en fazla 3–5 odaklı hashtag kullanın, hashtag duvarından kaçının).")
    else:
        goods.append(f"Hashtag sayısı temiz ({len(hashtags)} adet).")

    if 300 <= char_len <= 1800:
        goods.append(f"Metin uzunluğu LinkedIn için ideal aralıkta ({char_len} karakter).")
    elif char_len < 150:
        warnings.append(f"Metin oldukça kısa ({char_len} karakter) — ilk yorumda 2–3 cümlelik ek klinik değer vererek gönderiyi zenginleştirin.")
    elif char_len > 2200:
        warnings.append(f"Metin uzun ({char_len} karakter) — ilk 2 satırın (See More öncesi kancanın) güçlü olduğundan emin olun.")

    risky = [w for w in ["%100", "garantili", "kesin gebelik", "guaranteed", "100% success", "en iyi klinik"] if w in post_text.lower()]
    if risky:
        warnings.append(f"ST-0625 Sağlık Mevzuatı Uyarısı: Metinde riskli/abartılı ifade tespit edildi ({', '.join(risky)}). Bilgilendirici ve kanıta dayalı ifadelerle değiştirin.")
    else:
        goods.append("ST-0625 sağlık bilgilendirme tonu açısından riskli/abartılı vaat tespit edilmedi.")

    return goods, warnings


def _call_gemini_for_comments(post_text: str, scenario: str, language: str, tone: str, cta_link: str, api_key: str):
    """Optional live Gemini API generation returning 4 structured LinkedIn comments."""
    if not api_key:
        return None

    system_prompt = (
        "You are Sireen Khemesh's LinkedIn strategist for GEN-ART IVF & Mikrogen Genetics Center (Ankara, Ministry Licensed ST-0625, linkedin.com/company/genart-global). "
        "STRICT RULES (Sellbird + Healthcare Compliance): "
        "1) Write like a real senior healthcare professional — ZERO AI clichés ('Great insights!', 'Game-changer!', 'Excited to announce!', 'In today's fast-paced world'). "
        "2) No hashtag walls. Max 1-2 subtle emojis or none. Keep each comment 2-4 crisp sentences. "
        "3) Follow T.C. Sağlık Bakanlığı ST-0625 ethical medical communication: informative, evidence-based, NEVER promise guaranteed pregnancy or 100% success. "
        "4) Respond ONLY with valid JSON: {\"comments\": [{\"type\": \"...\", \"title\": \"...\", \"text\": \"...\", \"tip\": \"...\"}, ...]} containing exactly 4 distinct comments."
    )
    user_prompt = (
        f"LinkedIn Post Text:\n\"\"\"\n{post_text}\n\"\"\"\n\n"
        f"Scenario: {scenario}\n"
        f"Output Language: {language}\n"
        f"Audience / Tone: {tone}\n"
        f"Optional Link / CTA to include in Comment #1: {cta_link or 'None'}\n\n"
        "Generate 4 distinct, directly relevant LinkedIn comments referencing the exact content of the post:\n"
        "1) First Comment with Link / Resource CTA (or clean next step if no link)\n"
        "2) Engagement / Open-ended Question Comment to spark peer discussion\n"
        "3) Clinical Depth / Mikrogen & Ankara Value-Add Comment\n"
        "4) Short, Warm, Natural Human-Voice Comment"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {"temperature": 0.55, "maxOutputTokens": 1200, "responseMimeType": "application/json"}
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw_txt = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(raw_txt)
            if isinstance(parsed, dict) and isinstance(parsed.get("comments"), list) and len(parsed["comments"]) >= 3:
                return parsed["comments"][:4]
    except Exception:
        return None
    return None


def generate_linkedin_comments(post_text: str, scenario: str, language: str, tone: str, cta_link: str = "", custom_api_key: str = None):
    """Generates 4 tailored, zero-cliché LinkedIn comment suggestions for the given post text."""
    api_key = custom_api_key or os.getenv("GEMINI_API_KEY", "")
    if api_key:
        live = _call_gemini_for_comments(post_text, scenario, language, tone, cta_link, api_key)
        if live:
            return live, "Gemini Canlı AI"

    topic = _detect_topic(post_text)
    snippet = _extract_focus_snippet(post_text)
    is_own_first = "Kendi Paylaşımım" in scenario
    is_other_post = "Başka Bir" in scenario
    is_reply = "Gelen Bir Yoruma" in scenario

    link_str = cta_link.strip()

    # Select language code
    if "İngilizce" in language and "Çift Dilli" not in language:
        lang = "en"
    elif "Çift Dilli" in language:
        lang = "bi"
    elif "Almanca" in language:
        lang = "de"
    elif "Arapça" in language:
        lang = "ar"
    else:
        lang = "tr"

    # Build 4 tailored, natural comments per scenario & language
    comments = []

    if is_own_first:
        # 1. Link / Resource First Comment
        if lang == "tr":
            c1 = (
                f"{topic['label_tr']} sürecimiz, ön tetkik listesi ve uluslararası hasta koordinasyonu detaylarını tek sayfada incelemek isteyenler için bağlantıyı buraya bırakıyorum:\n"
                f"{link_str if link_str else 'https://genart.com.tr/tr/international-patients/'}\n\n"
                f"Hekim iş birliği veya vaka ön değerlendirmesi için doğrudan mesajdan da ulaşabilirsiniz."
            )
            c2 = (
                f"{topic['question_tr']}\n\n"
                f"Sektörden meslektaşlarımızın ve hastalarımızın deneyimlerini yorumlarda okumak bizi çok mutlu eder."
            )
            c3 = (
                f"Ek bir klinik not olarak paylaşalım: {topic['insight_tr']}\n\n"
                f"T.C. Sağlık Bakanlığı Yetkili Sağlık Turizmi Merkezi (ST-0625) olarak tüm süreci şeffaf protokollerle yürütüyoruz."
            )
            c4 = (
                f"Bu başlığı özellikle son haftalarda bize en sık gelen sorulardan yola çıkarak hazırladık. "
                f"Merak ettiğiniz spesifik bir aşama varsa aşağıya yazabilirsiniz, sıradaki paylaşımda detaylandıralım."
            )
        elif lang == "en":
            c1 = (
                f"Sharing the direct resource here for anyone looking into {topic['label_en']} details, pre-arrival checklist, or physician coordination:\n"
                f"{link_str if link_str else 'https://genart.com.tr/en/international-patients/'}\n\n"
                f"Feel free to message us directly if you would like our 1-page clinical protocol."
            )
            c2 = (
                f"{topic['question_en']}\n\n"
                f"Always appreciate hearing practical perspectives from colleagues across different countries."
            )
            c3 = (
                f"One practical detail to add: {topic['insight_en']}\n\n"
                f"(GEN-ART IVF & Mikrogen Genetics Center, Ankara — Ministry of Health Licensed ST-0625.)"
            )
            c4 = (
                f"We wrote this note based on the exact questions international patients and partner physicians asked us this month. "
                f"If there is a specific protocol step you would like us to break down next, drop it below."
            )
        elif lang == "bi":
            c1 = (
                f"🇬🇧 Full clinical guide & coordination details ({topic['label_en']}):\n"
                f"{link_str if link_str else 'https://genart.com.tr/en/international-patients/'}\n\n"
                f"🇹🇷 Süreç detayları, ön test listesi ve hekim/hasta koordinasyonu için yukarıdaki bağlantıdan veya DM üzerinden ulaşabilirsiniz."
            )
            c2 = (
                f"🇬🇧 {topic['question_en']}\n\n"
                f"🇹🇷 {topic['question_tr']}"
            )
            c3 = (
                f"🇬🇧 Clinical note: {topic['insight_en']}\n\n"
                f"🇹🇷 Klinik not: {topic['insight_tr']}"
            )
            c4 = (
                f"🇬🇧 Happy to share our 1-page physician or patient checklist via DM—no pressure at all.\n"
                f"🇹🇷 1 sayfalık hekim/hasta ön hazırlık listemizi talep edenlere mesajdan memnuniyetle iletebiliriz."
            )
        elif lang == "de":
            c1 = (
                f"Alle Details zu unserem Ablauf ({topic['label_en']}), den Voruntersuchungen und der Koordination in Ankara finden Sie hier:\n"
                f"{link_str if link_str else 'https://genart.com.tr/en/international-patients/'}\n\n"
                f"Für ärztliche Rückfragen oder eine unverbindliche Ersteinschätzung schreiben Sie uns gerne direkt."
            )
            c2 = f"{topic['question_de']}"
            c3 = (
                f"Ergänzender klinischer Hinweis: {topic['insight_de']}\n\n"
                f"(GEN-ART & Mikrogen Genetikzentrum Ankara — Staatlich lizenziert ST-0625.)"
            )
            c4 = (
                f"Dieser Beitrag entstand aus den häufigsten Fragen, die uns deutschsprachige Paare und Fachkollegen aktuell stellen. "
                f"Welches Detail sollen wir im nächsten Beitrag vertiefen?"
            )
        else:  # ar
            c1 = (
                f"للاطلاع على تفاصيل البروتوكول وقائمة الفحوصات المسبقة والتنسيق الطبي في أنقرة:\n"
                f"{link_str if link_str else 'https://genart.com.tr/ar/international-patients/'}\n\n"
                f"يسعدنا الرد على استفسارات الأطباء والمرضى مباشرة عبر الرسائل."
            )
            c2 = f"{topic['question_ar']}"
            c3 = (
                f"ملاحظة سريرية إضافية: {topic['insight_ar']}\n\n"
                f"(مركز جين-آرت ومختبر ميكروجين الجيني في أنقرة — ترخيص السياحة العلاجية ST-0625)."
            )
            c4 = (
                f"أعددنا هذا المنشور بناءً على أكثر الأسئلة التي تردنا أسبوعياً من الأزواج والأطباء. "
                f"إذا كانت هناك نقطة محددة تودون شرحها في المنشور القادم، اكتبوها لنا في التعليقات."
            )

        comments = [
            {
                "type": "🔗 1. Link & Kaynak İlk Yorumu (Algoritma Dostu)",
                "text": c1,
                "tip": "Paylaşımı yaptıktan sonraki ilk 2 dakika içinde ilk yorum olarak bırakın. Dış link ana metinde olmadığı için erişim düşmez."
            },
            {
                "type": "❓ 2. Tartışma & Etkileşim Başlatıcı Yorum (Soru Kancası)",
                "text": c2,
                "tip": "Özellikle ilk 60 dakikada yorum akışını tetikler; LinkedIn algoritması yorum alan gönderileri 2.–3. derece hekimlere yayar."
            },
            {
                "type": "🧬 3. Klinik Derinlik & Ek Değer Yorumu (Mikrogen / ST-0625)",
                "text": c3,
                "tip": "Gönderiye bilimsel otorite ve ek bilgi katar; okuyan doktor ve hastalarda kurumsal güven oluşturur."
            },
            {
                "type": "🤝 4. Kısa, Doğal & İnsan Sesi Yorumu",
                "text": c4,
                "tip": "Sıfır satış baskısı, yüksek samimiyet — yorumlarda doğal sohbet başlatmak ve sonraki içerik fikirlerini toplamak için idealdir."
            }
        ]

    elif is_other_post:
        # Commenting on another doctor/clinic's post (Sellbird Warm-Up — NO sales pitch!)
        ref_line = f'"{snippet}"' if snippet else "paylaştığınız bu nokta"
        if lang == "en":
            c1 = f"Appreciate you highlighting this point ({ref_line}). In our cross-border reproductive genetics work in Ankara, we see the exact same pattern when clinical and lab teams coordinate early."
            c2 = f"Very practical observation. {topic['question_en']}"
            c3 = f"This resonates strongly—{topic['insight_en']} Curious how your team handles the pre-cycle coordination step locally?"
            c4 = f"Well put. Clear communication between the local physician and the embryology/genetics team makes all the difference for patients."
        elif lang == "de":
            c1 = f"Vielen Dank für diesen wichtigen Punkt. In unserer täglichen Arbeit in der Reproduktionsgenetik beobachten wir genau dasselbe Zusammenspiel zwischen Klinik und Labor."
            c2 = f"Sehr praxisnah zusammengefasst. {topic['question_de']}"
            c3 = f"Genau dieser Aspekt wird oft unterschätzt: {topic['insight_de']}"
            c4 = f"Treffend auf den Punkt gebracht—eine transparente Abstimmung zwischen betreuender Praxis und Labor entlastet Paare enorm."
        elif lang == "ar":
            c1 = f"نقطة علمية مهمة جداً. نلاحظ الأمر نفسه يومياً في عملنا السريري بمجال الخصوبة والوراثة الجزيئية في أنقرة عندما يتم التنسيق المبكر بين الطبيب والمختبر."
            c2 = f"طرح عملي ومفيد للغاية. {topic['question_ar']}"
            c3 = f"أتفق تماماً مع هذا الطرح؛ {topic['insight_ar']}"
            c4 = f"لخصت الفكرة بوضوح تام—التنسيق الشفاف بين الطبيب المعالج والمختبر يصنع فرقاً حقيقياً للمرضى."
        else:
            c1 = f"Çok yerinde bir noktaya değinmişsiniz ({ref_line}). Ankara'daki üreme genetiği ve klinik pratiğimizde de hekim ve laboratuvar erken aşamada birlikte planlama yaptığında aynı etkiyi net biçimde gözlemliyoruz."
            c2 = f"Oldukça pratik bir özet olmuş. {topic['question_tr']}"
            c3 = f"Tam da sahada sık karşılaştığımız bir başlık: {topic['insight_tr']}"
            c4 = f"Çok net özetlemişsiniz—yerel hekim ile laboratuvar ekibi arasındaki şeffaf iletişim hastanın tüm sürecini kolaylaştırıyor."

        comments = [
            {
                "type": "🤝 1. Meslektaş Onayı & Deneyim Paylaşımı (Sellbird Warm-Up)",
                "text": c1,
                "tip": "Satış linki koymadan görünürlük kazandırır; bu yorumdan 2–3 gün sonra hekime LinkedIn bağlantı isteği göndermek kabul oranını %25 artırır."
            },
            {
                "type": "❓ 2. Akıllı Soru ile Sohbet Başlatıcı Yorum",
                "text": c2,
                "tip": "Gönderi sahibinin yanıt verme olasılığını en yükseğe çıkarır; yanıt gelirse DM'de doğal tanışma zemini oluşur."
            },
            {
                "type": "🧬 3. Bilimsel Ek Katkı Yorumu",
                "text": c3,
                "tip": "Sizin uzmanlığınızı reklamsız biçimde gönderiyi okuyan diğer doktorlara da gösterir."
            },
            {
                "type": "💬 4. Kısa & Samimi Profesyonel Yorum",
                "text": c4,
                "tip": "Yoğun günlerde hızlıca ilişki sıcaklığı korumak için 1–2 cümlelik doğal yorum."
            }
        ]

    else:
        # Replying to a comment received on GEN-ART's post
        if lang == "en":
            c1 = f"Thank you for sharing this perspective! {topic['insight_en']} Happy to send over our 1-page overview via DM if it would be helpful."
            c2 = f"Great point—{topic['question_en']}"
            c3 = f"Thanks for reaching out! You can find the full step-by-step details here: {link_str if link_str else 'https://genart.com.tr/en/'} — or feel free to message us directly for a specific case."
            c4 = f"Really appreciate your comment—thank you for adding to the conversation!"
        elif lang == "de":
            c1 = f"Vielen Dank für Ihre Rückmeldung! {topic['insight_de']} Gerne senden wir Ihnen bei Interesse unsere kompakte Übersicht per Direktnachricht."
            c2 = f"Ein sehr wichtiger Punkt—{topic['question_de']}"
            c3 = f"Vielen Dank für Ihr Interesse! Alle Details finden Sie hier: {link_str if link_str else 'https://genart.com.tr/en/'} — oder schreiben Sie uns gerne direkt."
            c4 = f"Herzlichen Dank für Ihren wertvollen Beitrag zur Diskussion!"
        elif lang == "ar":
            c1 = f"شكراً جزيلاً لمشاركتكم هذا الرأي القيم! {topic['insight_ar']} يسعدنا إرسال البروتوكول المختصر عبر الرسائل الخاصة عند الرغبة."
            c2 = f"نقطة ممتازة—{topic['question_ar']}"
            c3 = f"شكراً لتواصلكم! يمكنكم الاطلاع على التفاصيل الكاملة هنا: {link_str if link_str else 'https://genart.com.tr/ar/'} أو مراسلتنا مباشرة."
            c4 = f"نقدّر تعليقكم وإضافتكم القيّمة للنقاش—شكراً جزيلاً لكم!"
        else:
            c1 = f"Değerli katkınız için çok teşekkür ederiz! {topic['insight_tr']} Dilerseniz 1 sayfalık klinik protokol özetimizi mesajdan da paylaşabiliriz."
            c2 = f"Çok güzel bir noktaya temas ettiniz—{topic['question_tr']}"
            c3 = f"İlginiz için teşekkür ederiz! Tüm aşamaları ve detayları şuradan inceleyebilirsiniz: {link_str if link_str else 'https://genart.com.tr/tr/'} — özel bir vaka için doğrudan DM atabilirsiniz."
            c4 = f"Güzel yorumunuz ve katkınız için çok teşekkürler!"

        comments = [
            {
                "type": "🤝 1. Değer Veren + DM'e Taşıyan Yanıt",
                "text": c1,
                "tip": "Baskı yapmadan konuşmayı özel mesaja (DM) taşır — B2B doktor ve B2C hasta adayları için en yüksek dönüşümlü yanıttır."
            },
            {
                "type": "❓ 2. Sohbeti Uzatan Algoritma Yanıtı",
                "text": c2,
                "tip": "Yoruma soruyla yanıt vermek gönderinin yorum zincirini büyütür ve LinkedIn akışında görünürlüğü uzatır."
            },
            {
                "type": "🔗 3. Bilgi & Link Yönlendirmeli Yanıt",
                "text": c3,
                "tip": "Doğrudan bilgi/detay isteyen yorumlara net yönlendirme sağlar."
            },
            {
                "type": "💬 4. Kısa & Sıcak Teşekkür Yanıtı",
                "text": c4,
                "tip": "Tebrik veya kısa destek yorumlarına hızlı ve samimi dönüş."
            }
        ]

    return comments, f"GEN-ART Klinik & Sellbird Motoru ({topic['label_tr']})"


def render_linkedin_comment_generator():
    """Renders the interactive LinkedIn Comment Suggestion Studio inside Module 4."""
    if "li_post_draft_input" not in st.session_state:
        st.session_state["li_post_draft_input"] = ""
    if "li_comment_history" not in st.session_state:
        st.session_state["li_comment_history"] = []

    _render_html("""
    <div class="section-card">
        <div class="section-header">
            <span>💼 LinkedIn Paylaşım Altı Yorum (Comment) Öneri Stüdyosu</span>
            <span class="tag">company/genart-global • Sellbird + ST-0625 Uyumlu</span>
        </div>
        <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
            LinkedIn'de paylaşacağınız metni (veya yorum yapmak istediğiniz bir doktor/kurum gönderisini) aşağıya yapıştırın. Sistem metninizi analiz ederek <b>ilk 2 dakikada paylaşabileceğiniz 4 farklı, yapay zeka klişesinden uzak, tek tıkla kopyalanabilir yorum önerisi</b> ve <b>algoritma/mevzuat kontrolü</b> üretir.
        </div>
    </div>
    """)

    # Top Quick KPIs
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Bağlı LinkedIn Sayfası", "genart-global", "Resmi B2B & Uluslararası Hesap", icon="💼", is_highlight=True)
    with k2:
        render_kpi_card("İlk Yorum Kuralı", "İlk 2 Dakika", "Linki İlk Yoruma Koy = +%30 Erişim", icon="⚡", is_highlight=True)
    with k3:
        render_kpi_card("İdeal B2B Yayın Saati", "Sal–Per 10:30", "TSİ (MENA/CIS) • 16:30 (AB/ABD)", icon="🕒")
    with k4:
        render_kpi_card("İletişim Standardı", "Sellbird + ST-0625", "Sıfır Klişe • Bilimsel & Etik Dil", icon="🛡️")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # Quick Sample Fill Toolbar
    st.markdown("<div style='font-size: 12px; color: #94A3B8; margin-bottom: 6px;'>⚡ Hızlı Test İçin Örnek Paylaşım Yükleyin veya Kendi Metninizi Aşağıya Yapıştırın:</div>", unsafe_allow_html=True)
    sb1, sb2, sb3, sb4 = st.columns([1.2, 1.2, 1.2, 0.7])
    with sb1:
        if st.button("🧬 Örnek 1: 17 Gün Express NGS (EN)", key="li_sample_1", use_container_width=True):
            st.session_state["li_post_draft_input"] = SAMPLE_LINKEDIN_POSTS["express_ngs"]
            st.rerun()
    with sb2:
        if st.button("🤝 Örnek 2: B2B Hekim Ortaklığı (TR)", key="li_sample_2", use_container_width=True):
            st.session_state["li_post_draft_input"] = SAMPLE_LINKEDIN_POSTS["b2b_doctor"]
            st.rerun()
    with sb3:
        if st.button("🩺 Örnek 3: Ön Test & Uzaktan Takip (TR)", key="li_sample_3", use_container_width=True):
            st.session_state["li_post_draft_input"] = SAMPLE_LINKEDIN_POSTS["pre_tests"]
            st.rerun()
    with sb4:
        if st.button("🗑️ Temizle", key="li_sample_clear", use_container_width=True):
            st.session_state["li_post_draft_input"] = ""
            st.rerun()

    # Load directly from Persistent AI Memory Bank (data/ai_memory_bank.json)
    saved_mems = load_ai_memories()
    if saved_mems:
        mem_options = {f"{m.get('id')} • {m.get('market')} — {m.get('title')}": m.get("content", "") for m in saved_mems}
        ml_c1, ml_c2 = st.columns([3.3, 1.1])
        with ml_c1:
            chosen_mem_label = st.selectbox(
                "🧠 Kalıcı AI Hafızasından Kayıtlı Marka Metni Yükle (İsteğe Bağlı):",
                list(mem_options.keys()),
                key="li_load_mem_select"
            )
        with ml_c2:
            st.markdown("<div style='height: 26px;'></div>", unsafe_allow_html=True)
            if st.button("📥 Hafızadan Yükle", key="btn_li_load_mem", use_container_width=True):
                st.session_state["li_post_draft_input"] = mem_options[chosen_mem_label]
                st.rerun()

    # Main Input Area
    post_text = st.text_area(
        "📝 LinkedIn Paylaşım Metninizi Buraya Yapıştırın:",
        key="li_post_draft_input",
        height=165,
        placeholder="LinkedIn'de paylaşacağınız gönderi metnini buraya yapıştırın (Türkçe, İngilizce, Almanca veya Arapça olabilir)..."
    )

    # Settings 2x2 Grid
    opt_c1, opt_c2 = st.columns(2)
    with opt_c1:
        scenario = st.selectbox(
            "🎯 Yorum Senaryosu:",
            [
                "📌 Kendi Paylaşımımın Altına İlk Yorum (First Comment — Erişim & CTA)",
                "🤝 Başka Bir Doktor / Kurum Paylaşımına Uzman Yorumu (B2B Warm-Up)",
                "💬 Paylaşımıma Gelen Bir Yoruma Profesyonel Yanıt"
            ],
            index=0,
            key="li_comment_scenario"
        )
        tone = st.selectbox(
            "🎙️ Hedef Kitle & Ton:",
            [
                "🏥 B2B Hekim & Klinik Ortaklığı (Profesyonel)",
                "👨‍👩‍👧 Uluslararası Hasta & Aile (Güven Verici)",
                "🧬 Bilimsel / Akademik (Mikrogen & NGS Otoritesi)",
                "💬 Kısa & Sohbet Başlatıcı (Algoritma Odaklı)"
            ],
            index=0,
            key="li_comment_tone"
        )

    with opt_c2:
        language = st.selectbox(
            "🌍 Yorum Dili:",
            [
                "🇹🇷 Türkçe",
                "🇬🇧 İngilizce (Global)",
                "🌍 Çift Dilli (İngilizce + Türkçe)",
                "🇩🇪 Almanca (DE)",
                "🇮🇶 Arapça (AR)"
            ],
            index=0,
            key="li_comment_lang"
        )
        cta_choice = st.selectbox(
            "🔗 İlk Yoruma Eklenecek Link / CTA:",
            [
                "🌐 Web — Uluslararası Hastalar (https://genart.com.tr/en/international-patients/)",
                "🌐 Web — Türkçe Ana Sayfa (https://genart.com.tr/tr/)",
                "▶️ YouTube Global (https://www.youtube.com/@genart.global)",
                "📸 Instagram Global (https://www.instagram.com/genart.global/)",
                "📲 WhatsApp Koordinatör (+90 312 447 18 18)",
                "✏️ Özel Link Gir / Link Ekleme"
            ],
            index=0,
            key="li_comment_cta_choice"
        )

    custom_link = ""
    if cta_choice.startswith("✏️"):
        custom_link = st.text_input("🔗 Özel Link (Boş bırakırsanız linksiz üretir):", placeholder="https://genart.com.tr/...", key="li_custom_cta_link")
    else:
        m_link = re.search(r"\(([^)]+)\)", cta_choice)
        custom_link = m_link.group(1) if m_link else ""

    gen_clicked = st.button("✨ Metne Özel 4 LinkedIn Yorum Önerisi Üret", type="primary", use_container_width=True, key="btn_generate_li_comments")

    if gen_clicked:
        if not post_text.strip():
            st.warning("Lütfen önce yukarıdaki kutuya LinkedIn paylaşım metninizi yapıştırın (veya örnek butonlarından birine tıklayın).")
        else:
            goods, warnings = _audit_linkedin_post(post_text)
            user_api_key = st.session_state.get("gemini_user_api_key", None)
            with st.spinner("Metniniz analiz ediliyor ve 4 farklı LinkedIn yorum önerisi hazırlanıyor..."):
                suggestions, engine_label = generate_linkedin_comments(
                    post_text=post_text.strip(),
                    scenario=scenario,
                    language=language,
                    tone=tone,
                    cta_link=custom_link,
                    custom_api_key=user_api_key
                )
            result_pkg = {
                "timestamp": datetime.now().strftime("%H:%M"),
                "engine": engine_label,
                "scenario": scenario,
                "language": language,
                "post_preview": _extract_focus_snippet(post_text),
                "goods": goods,
                "warnings": warnings,
                "suggestions": suggestions
            }
            st.session_state["li_latest_result"] = result_pkg
            st.session_state["li_comment_history"].insert(0, result_pkg)
            st.session_state["li_comment_history"] = st.session_state["li_comment_history"][:8]

    # Display Latest Generated Suggestions
    if "li_latest_result" in st.session_state and st.session_state["li_latest_result"]:
        res = st.session_state["li_latest_result"]
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

        # Post Algorithm & Compliance Health Check
        good_html = "".join([f"<div style='color:#6EE7B7; margin-bottom:3px;'>✅ {g}</div>" for g in res["goods"]])
        warn_html = "".join([f"<div style='color:#FCA5A5; margin-bottom:3px;'>⚠️ {w}</div>" for w in res["warnings"]])
        _render_html(f"""
        <div style="background: rgba(9, 34, 43, 0.88); border: 1px solid rgba(0, 240, 255, 0.4); border-radius: 10px; padding: 13px 16px; margin-bottom: 14px;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 6px;">
                <span style="font-size: 13.5px; font-weight: 800; color: #00F0FF;">🔎 Gönderi Algoritma &amp; ST-0625 Hızlı Kontrolü</span>
                <span style="font-size: 11px; color: #94A3B8;">Motor: <b style="color:#FFA34D;">{res['engine']}</b> • {res['timestamp']}</span>
            </div>
            <div style="font-size: 12px; line-height: 1.55;">{warn_html}{good_html}</div>
        </div>
        """)

        # 4 Copy-Ready Comment Cards (2x2 Grid)
        st.markdown("<div style='font-size: 14px; font-weight: 800; color: #FFFFFF; margin-bottom: 8px;'>💬 Metninize Özel 4 LinkedIn Yorum Önerisi (Sağ Üstteki İkondan Tek Tıkla Kopyalayın):</div>", unsafe_allow_html=True)
        c_row1 = st.columns(2)
        c_row2 = st.columns(2)
        slots = [c_row1[0], c_row1[1], c_row2[0], c_row2[1]]

        export_lines = [f"GEN-ART LINKEDIN YORUM ÖNERİLERİ ({res['timestamp']})", f"Senaryo: {res['scenario']} | Dil: {res['language']}", "=" * 60]
        for idx, item in enumerate(res["suggestions"][:4]):
            txt = item.get("text", "")
            char_cnt = len(txt)
            export_lines.append(f"\n{item.get('type', f'Öneri {idx+1}')}\n{txt}\nİpucu: {item.get('tip', '')}")
            with slots[idx]:
                _render_html(f"""
                <div style="background: rgba(14, 47, 59, 0.78); border: 1px solid rgba(24, 174, 187, 0.4); border-radius: 10px; padding: 12px 14px; margin-bottom: 6px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 4px;">
                        <span style="font-size: 12.8px; font-weight: 800; color: #00F0FF;">{item.get('type', f'Öneri {idx+1}')}</span>
                        <span style="font-size: 10.5px; color: #94A3B8;">{char_cnt} karakter</span>
                    </div>
                    <div style="font-size: 11.3px; color: #CBD5E1; line-height: 1.45;">💡 {item.get('tip', '')}</div>
                </div>
                """)
                st.code(txt, language="markdown")

        st.download_button(
            "📥 Bu 4 Yorum Önerisini İndir (.TXT)",
            data="\n".join(export_lines).encode("utf-8"),
            file_name="GEN_ART_LinkedIn_Yorum_Onerileri.txt",
            mime="text/plain",
            use_container_width=True,
            key="dl_li_comments_txt"
        )

    # Recent History Expander
    if len(st.session_state["li_comment_history"]) > 1:
        with st.expander(f"🕒 Son Üretilen LinkedIn Yorum Geçmişi ({len(st.session_state['li_comment_history'])} kayıt)", expanded=False):
            for h_idx, h in enumerate(st.session_state["li_comment_history"], 1):
                st.markdown(f"**#{h_idx} ({h['timestamp']}) — {h['language']} | {h['scenario'].split('(')[0].strip()}**")
                st.caption(f"Paylaşım özeti: {h['post_preview']}")
                for s in h["suggestions"]:
                    st.markdown(f"- **{s.get('type', '')}:** {s.get('text', '')}")
                st.markdown("---")
