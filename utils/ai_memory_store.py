"""
Persistent AI Memory & Market Notes Store (JSON-backed on disk)
Stores brand messages, clinical proofs, market-specific notes, and user comments/questions
separately from chat session state so AI recommendations remember them across sessions.
"""

import os
import json
import re
from datetime import datetime

MEMORY_FILE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "ai_memory_bank.json"
)


def load_ai_memories() -> list:
    """Loads all persistently saved AI market memories & notes from disk."""
    if not os.path.exists(MEMORY_FILE_PATH):
        return []
    try:
        with open(MEMORY_FILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_ai_memories(memories: list) -> None:
    os.makedirs(os.path.dirname(MEMORY_FILE_PATH), exist_ok=True)
    with open(MEMORY_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(memories, f, ensure_ascii=False, indent=2)


def _extract_keywords(text: str, market: str) -> list:
    low = (text + " " + market).lower()
    seed_terms = [
        "almanya", "germany", "ırak", "irak", "iraq", "azerbaycan", "azerbaijan",
        "körfez", "bae", "dubai", "ingiltere", "abd", "fransa", "hollanda",
        "pgt-a", "pgt-m", "pgt-hla", "express", "ngs", "24 saat", "17 gün",
        "down sendrom", "mikroskop", "kromozom", "mikrogen", "embriyo",
        "spermiogram", "karyotip", "uzaktan takip", "onkoloji", "slogan",
        "bahçeci", "memorial", "acıbadem", "anatolia", "gürgan", "kıbrıs"
    ]
    found = [t for t in seed_terms if t in low]
    # Also add top long words from text
    words = re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9\-]{5,}", text.lower())
    for w in words[:10]:
        if w not in found:
            found.append(w)
    return found[:18]


def detect_market_from_text(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ["almanya", "germany", "deutsch", "berlin", "münih", "frankfurt"]):
        return "🇩🇪 Almanya (Germany)"
    if any(k in low for k in ["ırak", "irak", "iraq", "erbil", "bağdat", "körfez", "arap"]):
        return "🇮🇶 Irak & Körfez (MENA)"
    if any(k in low for k in ["azerbaycan", "bakü", "baku", "azeri", "cis", "özbekistan", "kazakistan"]):
        return "🇦🇿 Azerbaycan & CIS"
    if any(k in low for k in ["ingiltere", "abd", "amerika", "avrupa", "fransa", "hollanda"]):
        return "🇬🇧🇺🇸 Avrupa & ABD"
    if any(k in low for k in ["türkiye", "ankara", "istanbul"]):
        return "🇹🇷 Türkiye"
    return "🌍 Genel Marka & Tüm Pazarlar"


def add_ai_memory(content: str, market: str = None, category: str = "Soru & Yorum / Marka Notu", title: str = None) -> dict:
    """Appends a new memory item permanently to data/ai_memory_bank.json."""
    memories = load_ai_memories()
    clean_content = content.strip()
    resolved_market = market if market and market != "Otomatik Algıla" else detect_market_from_text(clean_content)
    if not title:
        first_line = clean_content.splitlines()[0].strip()
        title = (first_line[:75] + "...") if len(first_line) > 75 else first_line

    next_num = len(memories) + 1
    existing_ids = {m.get("id") for m in memories}
    while f"MEM-{next_num:03d}" in existing_ids:
        next_num += 1

    entry = {
        "id": f"MEM-{next_num:03d}",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "market": resolved_market,
        "category": category,
        "title": title,
        "content": clean_content,
        "keywords": _extract_keywords(clean_content, resolved_market)
    }
    memories.insert(0, entry)
    save_ai_memories(memories)
    return entry


def delete_ai_memory(mem_id: str) -> bool:
    memories = load_ai_memories()
    new_list = [m for m in memories if m.get("id") != mem_id]
    if len(new_list) != len(memories):
        save_ai_memories(new_list)
        return True
    return False


def find_relevant_memories(query: str, max_items: int = 3) -> list:
    """Finds persistently stored memories matching the query's market or keywords."""
    memories = load_ai_memories()
    if not memories:
        return []
    q_low = query.lower()
    scored = []
    for m in memories:
        score = 0
        m_market = m.get("market", "").lower()
        m_content = m.get("content", "").lower()
        for kw in m.get("keywords", []):
            if kw and kw in q_low:
                score += 3
        for token in re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9\-]{4,}", q_low):
            if token in m_market:
                score += 4
            elif token in m_content:
                score += 1
        if score > 0:
            scored.append((score, m))
    scored.sort(key=lambda x: -x[0])
    return [m for _, m in scored[:max_items]]
