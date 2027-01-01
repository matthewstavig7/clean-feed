from universal_search import CHUNK_SIZE, build_rule_blocks, chunked

SPECIFIC_ENGINE_CONTAINERS = {
    "google.com": "div.MjjYud, video-voyager, div.isv-r, div.SoaBEf, div.kp-wholepage, div.kp-wholepage-osrp, div.osrp-blk, div.I6TXqe, div[data-attrid], div.wx62f, div.YzCcne, div.M8OgIe, div.hdzaWe, div.AJLUJb, div.s75CSd, div.oIk2Cb",
    "bing.com": "div.mc_vtvc, div.mmlp, div.na_cnt, div.b_rs",
    "duckduckgo.com": "div.tile--vid",
    "startpage.com": "div.result, div.w-gl__result, div.image-container",
    "brave.com": "button.image-result",
}

def generate_specific_search_engines(engines, attr_selectors, text_patterns):
    engine_set = set(engines)
    active = {eng: sel for eng, sel in SPECIFIC_ENGINE_CONTAINERS.items() if eng in engine_set}
    chip_engines = [eng for eng in ("ecosia.org", "bing.com") if eng in engine_set]

    lines = []
    if active or chip_engines or "ecosia.org" in engine_set:
        lines.extend([
            "! ==========================================",
            "! SPECIFIC SEARCH ENGINES (CUSTOM CONTAINERS)",
            "! ==========================================",
        ])

    for eng, raw_selectors in active.items():
        lines.extend(
            build_rule_blocks(eng, f":is({raw_selectors})", attr_selectors, text_patterns, f"Specific ({eng})")
        )

    if chip_engines and text_patterns:
        chip_prefix = ",".join(chip_engines)
        lines.append(f"! Specific ({chip_prefix}) — Query Expansion Pill Chips")
        for group in chunked(text_patterns, CHUNK_SIZE):
            lines.append(f"{chip_prefix}##li.chip:has-text(/({'|'.join(group)})/i)")
        lines.append("")

    if "google.com" in engine_set:
        lines.append("! Specific (google.com) — Short Videos (#rso + #botstuff), Right Sidebar (#rhs) & Infinite Scroll")
        for group in chunked(attr_selectors, CHUNK_SIZE):
            lines.append(f"google.com###rcnt :is({', '.join(group)}):upward(div.MjjYud)")
            lines.append(f"google.com###rcnt :is({', '.join(group)}):upward(div[data-hveid])")
            lines.append(f"google.com###rhs:has(:is({', '.join(group)}))")
        for group in chunked(text_patterns, CHUNK_SIZE):
            lines.append(f"google.com###rcnt div.MjjYud:has-text(/({'|'.join(group)})/i):not(:has(#rso, #botstuff))")
            lines.append(f"google.com###rhs:has-text(/({'|'.join(group)})/i)")

        lines.append("! Specific (google.com) — Top Query Refinement Pills")
        google_pill_target = ':is(#hdtb, #top_nav, #extabar, #appbar) a[href*="/search?q="]:not([role="tab"])'
        for group in chunked(attr_selectors, CHUNK_SIZE):
            lines.append(f"google.com##{google_pill_target}:is({', '.join(group)})")
        for group in chunked(text_patterns, CHUNK_SIZE):
            lines.append(f"google.com##{google_pill_target}:has-text(/({'|'.join(group)})/i)")

        lines.extend([
            "! Specific (google.com) — Collapse empty masonry slots on Short Videos",
            'google.com##html:has(a[aria-current="page"][href*="udm=39"]) #rcnt div.MjjYud:style(grid-row: auto !important; margin-top: 0 !important;)',
            "",
        ])

    if "ecosia.org" in engine_set:
        lines.extend([
            "! Specific (ecosia.org) — Prevent surviving flex image tiles from stretching giant",
            "ecosia.org##article.image-feed__item:style(flex-grow: 0 !important; max-width: 280px !important;)",
            "",
        ])

    return lines
