"""
Integrated AIDA + PAS + BAB + 4Ps B2B MedTech & IVF Ad Copywriting Studio
Designed for ZEUS Bioscience (IVF laboratory devices) & GEN-ART B2B clinical outreach.
Maps all four classic frameworks into one unified 8-stage scientific conversion architecture:
  1. Attention (AIDA)
  2. Problem (PAS)
  3. Agitation (PAS)
  4. Promise (4Ps)
  5. Transformation (BAB: Before -> After / 4Ps: Picture)
  6. Solution (PAS + BAB: Bridge)
  7. Proof (4Ps — verified specs, certifications, traceable evidence)
  8. Action (AIDA + 4Ps: Push — single commercially relevant B2B CTA)
"""

from typing import Dict, List
import pandas as pd
import streamlit as st

ZEUS_DEVICES: Dict[str, Dict[str, str]] = {
    "ZEUS Piezo-ICSI Pulse Stimulator": {
        "category": "Micromanipulation & Oocyte Membrane Penetration",
        "problem": "Conventional mechanical ICSI subjects fragile or aged oocytes to membrane indentation, cytoplasmic shear stress, and operator-dependent variability.",
        "agitation": "In high-volume IVF labs, even minor oocyte degeneration or inconsistent fertilization directly impacts laboratory KPIs, embryologist throughput, and clinic reputation.",
        "promise": "Controlled, programmable piezo-actuated micro-pulses engineered for reproducible, low-trauma membrane penetration across diverse oocyte morphologies.",
        "before": "Manual membrane rupture requiring deep aspiration, inconsistent tactile resistance, and higher inter-operator variability on fragile oocytes.",
        "after": "Smooth, standardized AC/DC pulse-controlled penetration with minimal cytoplasmic distortion and repeatable micromanipulation workflow.",
        "solution": "The ZEUS Pulse Stimulator bridges precision engineering and daily embryology ergonomics via an intuitive touchscreen interface with programmable DC and AC/DC operating modes.",
        "proof": "Precision-calibrated piezo pulse architecture • Programmable DC & AC/DC modes • Designed for standard inverted IVF micromanipulator workstations • Full technical dossier & clinical evaluation data available upon request.",
    },
    "ZEUS Mismatch Blocker (Electronic Witnessing)": {
        "category": "IVF Laboratory Traceability & Chain-of-Custody",
        "problem": "Manual double-witnessing in busy embryology labs interrupts procedures, consumes senior staff hours, and still leaves room for human transcription fatigue.",
        "agitation": "A single sample-identification failure carries irreversible clinical, legal, and accreditation consequences—while manual sign-offs bottleneck peak OPU and transfer windows.",
        "solution": "ZEUS Mismatch Blocker acts as an automated electronic witnessing bridge integrated directly into lab benches, alerting operators immediately before any mismatch can occur.",
        "promise": "Continuous, auditable electronic chain-of-custody that safeguards every gamete and embryo step without slowing down laboratory throughput.",
        "before": "Two embryologists pausing critical dishes to verbally verify handwritten labels and paper logs during peak lab hours.",
        "after": "Automated real-time barcode/RFID verification at every workstation with instant digital audit logs ready for accreditation inspections.",
        "proof": "Real-time mismatch lock & acoustic/visual alert protocol • Full digital audit trail for ISO/ESHRE compliance workflows • Compatible with existing IVF lab consumables • Technical validation pack available.",
    },
    "ZEUS Cryo Barcode System": {
        "category": "Cryopreservation Inventory & Vitrification Traceability",
        "problem": "Handwritten cryo-straw labels degrade in liquid nitrogen, creating illegible inventory records, slow tank retrieval, and audit exposure.",
        "agitation": "Searching liquid nitrogen tanks for poorly labeled straws risks temperature fluctuations for neighboring samples and consumes valuable embryologist time.",
        "promise": "Cryo-resistant barcode identification and structured tank mapping engineered for instant, error-free specimen retrieval.",
        "before": "Smudged hand-labeled vitrification carriers, spreadsheet discrepancies, and prolonged cane exposure during retrieval.",
        "after": "Crisp cryo-grade barcoded carriers linked to exact tank/canister/cane coordinates for rapid, auditable retrieval.",
        "solution": "ZEUS Cryo Barcode System bridges vitrification workflows and digital inventory control with liquid-nitrogen-rated printing and instant scan verification.",
        "proof": "Liquid-nitrogen-resistant label durability • Rapid optical barcode recognition • Audit-ready cryo-tank mapping • Request full technical specification sheet.",
    },
    "ZEUS BiopSafe (Embryo Biopsy Workflow Support)": {
        "category": "PGT-A / PGT-M Biopsy Standardization",
        "problem": "Trophectoderm biopsy for PGT-A/M demands steady precision; inconsistent setup and handling add unnecessary time outside optimal incubator conditions.",
        "agitation": "Prolonged dish exposure and inconsistent biopsy handling increase workflow stress for embryologists and complicate coordination with genetics laboratories.",
        "promise": "A streamlined, reproducible biopsy support workflow built to protect embryo stability and standardize PGT sample preparation.",
        "before": "Fragmented biopsy preparation steps, variable dish handling times, and manual sample handoff tracking to the genetics lab.",
        "after": "Standardized, rapid biopsy workflow with controlled handling and seamless sample handoff into NGS genetics pipelines.",
        "solution": "ZEUS BiopSafe bridges embryology micromanipulation and reproductive genetics workflows with purpose-built clinical ergonomics.",
        "proof": "Engineered specifically for PGT-A/M/SR biopsy teams • Compatible with standard IVF lab setups • Detailed technical specifications and demo protocol available upon request.",
    },
}

AUDIENCE_PROFILES: Dict[str, Dict[str, str]] = {
    "Distributor": {
        "hook_prefix": "IVF MedTech Distributors",
        "commercial_angle": "high-margin, differentiated embryology hardware with strong clinic retention and recurring lab workflow demand",
        "cta": "Request Territory Distribution Dossier & Commercial Pricing",
    },
    "Embryologist": {
        "hook_prefix": "Senior Embryologists",
        "commercial_angle": "reproducible micromanipulation precision, reduced operator fatigue, and smoother peak-hour lab ergonomics",
        "cta": "Book a 15-Minute Technical Walkthrough with Our Lab Specialists",
    },
    "Gynecologist": {
        "hook_prefix": "IVF Specialists & Reproductive Gynecologists",
        "commercial_angle": "consistent laboratory execution that supports clinical predictability and complex case management",
        "cta": "Download the Clinical Technical Brief & Schedule a Specialist Demo",
    },
    "Laboratory Director": {
        "hook_prefix": "IVF Laboratory Directors",
        "commercial_angle": "standardized inter-operator KPIs, audit-ready traceability, and lower operational risk across every cycle",
        "cta": "Request the Technical Validation Pack & Lab Integration Demo",
    },
    "Clinic CEO": {
        "hook_prefix": "IVF Clinic CEOs & Medical Directors",
        "commercial_angle": "measurable lab efficiency, risk mitigation, and differentiated technology positioning in competitive fertility markets",
        "cta": "Schedule an Executive ROI & Equipment Briefing",
    },
}


def generate_integrated_ad_pack(
    product: str,
    audience: str,
    market: str,
    platform: str,
) -> Dict[str, object]:
    dev = ZEUS_DEVICES[product]
    aud = AUDIENCE_PROFILES[audience]
    geo = market.strip() or "Europe & MENA"

    steps = [
        {
            "Step": "1. Attention (AIDA)",
            "Framework": "AIDA",
            "Copy": f"{aud['hook_prefix']} in {geo}: Are legacy lab workflows quietly capping your IVF consistency and commercial scalability?",
        },
        {
            "Step": "2. Problem (PAS)",
            "Framework": "PAS",
            "Copy": dev["problem"],
        },
        {
            "Step": "3. Agitation (PAS)",
            "Framework": "PAS",
            "Copy": dev["agitation"],
        },
        {
            "Step": "4. Promise (4Ps)",
            "Framework": "4Ps",
            "Copy": f"{dev['promise']} Built to deliver {aud['commercial_angle']}.",
        },
        {
            "Step": "5. Transformation (BAB + 4Ps Picture)",
            "Framework": "BAB + 4Ps",
            "Copy": f"BEFORE: {dev['before']}  |  AFTER: {dev['after']}",
        },
        {
            "Step": "6. Solution (PAS + BAB Bridge)",
            "Framework": "PAS + BAB",
            "Copy": dev["solution"],
        },
        {
            "Step": "7. Proof (4Ps)",
            "Framework": "4Ps",
            "Copy": dev["proof"],
        },
        {
            "Step": "8. Action (AIDA + 4Ps Push)",
            "Framework": "AIDA + 4Ps",
            "Copy": aud["cta"],
        },
    ]

    headlines = [
        f"{aud['hook_prefix']} ({geo}): Upgrade IVF Lab Precision with {product}",
        f"Before vs. After {product}: Standardizing {dev['category']} in {geo}",
        f"Why Leading IVF Labs in {geo} Are Evaluating {product} for 2027",
    ]

    short_copy = (
        f"{aud['hook_prefix']} in {geo} — {dev['problem']} "
        f"{product} bridges daily embryology reality and precision engineering: {dev['promise']} "
        f"Move from manual variability to an auditable, standardized workflow. "
        f"👉 {aud['cta']}."
    )

    long_copy = (
        f"Attention {aud['hook_prefix']} in {geo},\n\n"
        f"{dev['problem']} {dev['agitation']}\n\n"
        f"What changes when your laboratory upgrades its workflow?\n"
        f"• Before: {dev['before']}\n"
        f"• After: {dev['after']}\n\n"
        f"The Bridge — {product} by ZEUS Bioscience:\n"
        f"{dev['solution']} It is engineered specifically to support {aud['commercial_angle']}.\n\n"
        f"Technical & Verification Highlights:\n"
        f"{dev['proof']}\n\n"
        f"Next Step ({platform} B2B Inquiry):\n"
        f"👉 {aud['cta']}."
    )

    video_script = [
        {"Time": "00:00–00:04", "Stage": "1. Attention (AIDA)", "Visual": f"Macro close-up of IVF workstation + clean lower-third: '{aud['hook_prefix']} • {geo}'", "Voiceover": f"{aud['hook_prefix']} in {geo}: how much variability is still hidden inside your daily IVF workflow?"},
        {"Time": "00:04–00:10", "Stage": "2–3. Problem + Agitation (PAS)", "Visual": "Split graphic showing manual workflow friction vs. peak-hour lab pressure", "Voiceover": f"{dev['problem']} Over hundreds of cycles, small inefficiencies compound into measurable operational risk."},
        {"Time": "00:10–00:17", "Stage": "4–5. Promise + Transformation (BAB/4Ps)", "Visual": "Clean Before -> After workflow animation transitioning to crisp ZEUS hardware UI", "Voiceover": f"Picture shifting from manual variability to standardized, repeatable control at every workstation."},
        {"Time": "00:17–00:25", "Stage": "6–7. Solution + Proof (Bridge/4Ps)", "Visual": f"Product hero shot of {product} touchscreen/interface + verified spec callouts", "Voiceover": f"Meet {product} by ZEUS Bioscience — precision-engineered for {dev['category'].lower()} with full technical documentation."},
        {"Time": "00:25–00:30", "Stage": "8. Action (Push)", "Visual": "ZEUS Bioscience logo + B2B CTA banner (no clutter)", "Voiceover": f"{aud['cta']} — tap the link below."},
    ]

    visual_concept = (
        f"**{platform} Creative Direction (Scientific Premium MedTech):**\n"
        f"- **Hero Visual:** Clean macro photography of **{product}** on a dark slate/clinical steel laboratory surface with subtle teal/blue rim lighting (no stock-photo clichés, no patient/baby imagery).\n"
        f"- **Carousel / Split Graphic:** Left panel = *Before* (muted desaturated lab bottleneck); Right panel = *After* (crisp illuminated ZEUS interface & structured workflow).\n"
        f"- **Typography:** Clean geometric sans-serif, high-contrast white + clinical cyan accent, single clear B2B CTA badge in the lower third."
    )

    ab_variations = [
        {
            "Variation": "Variant A — Clinical Precision Angle (PAS-Led)",
            "Primary Metric": "Qualified B2B Lead Rate (MQL %)",
            "Hypothesis": f"Leading with the exact technical bottleneck ({dev['category']}) will outperform generic brand positioning among {audience}s in {geo} on {platform}.",
            "Hook / Headline": headlines[0],
        },
        {
            "Variation": "Variant B — Before/After Workflow Angle (BAB-Led)",
            "Primary Metric": "CTR % & Technical Dossier Downloads",
            "Hypothesis": f"A concrete Before-vs-After workflow comparison will lift click-through rate vs. feature-only copy for {audience} decision-makers.",
            "Hook / Headline": headlines[1],
        },
        {
            "Variation": "Variant C — Commercial / ROI & Market Edge (4Ps-Led)",
            "Primary Metric": "Cost per Qualified Demo / Distributor Inquiry",
            "Hypothesis": f"Framing {product} around measurable operational efficiency and differentiation in {geo} will lower CPL for {audience} targets.",
            "Hook / Headline": headlines[2],
        },
    ]

    return {
        "steps_df": pd.DataFrame(steps),
        "headlines": headlines,
        "short_copy": short_copy,
        "long_copy": long_copy,
        "video_df": pd.DataFrame(video_script),
        "visual_concept": visual_concept,
        "cta": aud["cta"],
        "ab_df": pd.DataFrame(ab_variations),
    }


def render_b2b_copy_framework_studio() -> None:
    st.markdown("""
    <div class="section-card">
        <div class="section-header">
            <span>🏆 Integrated AIDA + PAS + BAB + 4Ps — B2B MedTech &amp; IVF Ad Studio</span>
            <span class="tag">ZEUS Bioscience • Scientific Copywriting</span>
        </div>
        <div style="font-size: 13px; color: #CBD5E1; line-height: 1.6;">
            Connects <b>AIDA</b> (Attention, Interest, Desire, Action), <b>PAS</b> (Problem, Agitate, Solution), <b>BAB</b> (Before, After, Bridge), and <b>4Ps</b> (Promise, Picture, Proof, Push) into one 8-step B2B MedTech advertising generator — zero unverified clinical claims, 100% scientific credibility.
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    sel_product = c1.selectbox("Product (ZEUS Device)", list(ZEUS_DEVICES.keys()), key="zb_prod")
    sel_audience = c2.selectbox("Target Audience", list(AUDIENCE_PROFILES.keys()), key="zb_aud")
    sel_market = c3.text_input("Geographic Market (Country)", value="Germany", key="zb_geo")
    sel_platform = c4.selectbox("Platform", ["LinkedIn", "Meta (Instagram / Facebook)"], key="zb_plat")

    pack = generate_integrated_ad_pack(sel_product, sel_audience, sel_market, sel_platform)

    st.markdown("#### 1. Integrated 8-Step Framework Blueprint (AIDA + PAS + BAB + 4Ps)")
    st.dataframe(pack["steps_df"], use_container_width=True, hide_index=True)

    col_h, col_s = st.columns(2)
    with col_h:
        st.markdown("#### 2. Three Attention-Grabbing Headlines")
        for i, h in enumerate(pack["headlines"], start=1):
            st.code(f"H{i}: {h}", language=None)
        st.markdown("#### 3. Short Advertisement Copy")
        st.text_area("Short Ad Copy", value=pack["short_copy"], height=130, key="zb_short_out")

    with col_s:
        st.markdown("#### 4. Long Advertisement Copy")
        st.text_area("Long Ad Copy", value=pack["long_copy"], height=260, key="zb_long_out")

    st.markdown("#### 5. 30-Second B2B Video Script")
    st.dataframe(pack["video_df"], use_container_width=True, hide_index=True)

    v1, v2 = st.columns([1.2, 1.0])
    with v1:
        st.markdown("#### 6. Visual Concept")
        st.info(pack["visual_concept"])
    with v2:
        st.markdown("#### 7. Commercial Call to Action (CTA)")
        st.success(f"**Primary B2B CTA:** {pack['cta']}")

    st.markdown("#### 8. Three A/B Testing Variations")
    st.dataframe(pack["ab_df"], use_container_width=True, hide_index=True)

    full_export = (
        f"ZEUS BIOSCIENCE B2B AD PACK\n"
        f"Product: {sel_product} | Audience: {sel_audience} | Market: {sel_market} | Platform: {sel_platform}\n\n"
        f"HEADLINES:\n" + "\n".join(f"- {h}" for h in pack["headlines"]) + "\n\n"
        f"SHORT COPY:\n{pack['short_copy']}\n\n"
        f"LONG COPY:\n{pack['long_copy']}\n\n"
        f"CTA:\n{pack['cta']}\n"
    )
    st.download_button(
        "📥 Download Full B2B Ad Pack (.txt)",
        data=full_export.encode("utf-8"),
        file_name=f"zeus_b2b_ad_pack_{sel_audience.lower().replace(' ', '_')}.txt",
        mime="text/plain",
        key="zb_dl_btn",
    )
