from universal_search import CHUNK_SIZE, build_rule_blocks, chunked

SPECIFIC_ENGINE_CONTAINERS = {
    "google.com": "div.g",
    "bing.com": "div.mc_vtvc, div.mmlp, div.na_cnt, div.b_rs",
    "duckduckgo.com": "div.tile--vid",
    "startpage.com": "div.result, div.w-gl__result, div.image-container",
}

def generate_specific_search_engines(engines, attr_selectors, text_patterns):
    engine_set = set(engines)
    active = {eng: sel for eng, sel in SPECIFIC_ENGINE_CONTAINERS.items() if eng in engine_set}
    chip_engines = [eng for eng in ("ecosia.org", "bing.com") if eng in engine_set]

    lines = []
    if active or chip_engines or any(e in engine_set for e in ("google.com", "brave.com", "ecosia.org")):
        lines.extend([
            "! ==========================================",
            "! SPECIFIC SEARCH ENGINES (CUSTOM CONTAINERS)",
            "! ==========================================",
        ])

    for eng, raw_selectors in active.items():
        lines.extend(
            build_rule_blocks(eng, f":is({raw_selectors})", attr_selectors, text_patterns, f"Specific ({eng})")
        )

    if "brave.com" in engine_set:
        lines.append("! Specific (brave.com) — Image Cards (checks inner attributes + visible metadata)")
        for group in chunked(attr_selectors, CHUNK_SIZE):
            lines.append(f"brave.com##button.image-result:has({', '.join(group)})")
        for group in chunked(text_patterns, CHUNK_SIZE):
            lines.append(f"brave.com##button.image-result:has-text(/({'|'.join(group)})/i)")
        lines.append("")

    if chip_engines and text_patterns:
        chip_prefix = ",".join(chip_engines)
        lines.append(f"! Specific ({chip_prefix}) — Query Expansion Pill Chips")
        for group in chunked(text_patterns, CHUNK_SIZE):
            lines.append(f"{chip_prefix}##li.chip:has-text(/({'|'.join(group)})/i)")
        lines.append("")

    if "google.com" in engine_set:
        lines.append("! Specific (google.com) — All Tab Result Blocks (Excludes AI Overview)")
        lines.extend(
            build_rule_blocks(
                "google.com",
                'div.MjjYud:not(:has(#eFM0qc, [data-attrid*="ai_overview"], [jsname="N760b"]))',
                attr_selectors,
                text_patterns,
                "Specific (google.com All Blocks)",
            )
        )

    if "ecosia.org" in engine_set:
        lines.extend([
            "! Specific (ecosia.org) — Prevent surviving flex image tiles from stretching giant",
            "ecosia.org##article.image-feed__item:style(flex-grow: 0 !important; max-width: 280px !important;)",
            "",
        ])

    return lines
