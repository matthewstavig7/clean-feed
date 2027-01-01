from universal_search import NOT_SEARCH_BAR, NOT_SEARCH_WRAPPER, build_rule_blocks

SPECIFIC_ENGINE_CONTAINERS = {
    "google.com": "div.MjjYud, video-voyager",
    "bing.com": "div.mc_vtvc, div.mmlp",
    "startpage.com": "div.result, div.w-gl__result, div.image-container, div.glider-slide",
}

def generate_specific_search_engines(engines, attr_selectors, text_patterns):
    engine_set = set(engines)
    active = {eng: sel for eng, sel in SPECIFIC_ENGINE_CONTAINERS.items() if eng in engine_set}

    lines = []
    if active or "ecosia.org" in engine_set:
        lines.extend([
            "! ==========================================",
            "! SPECIFIC SEARCH ENGINES (CUSTOM CONTAINERS)",
            "! ==========================================",
        ])

    for eng, raw_selectors in active.items():
        specific_containers = f":is({raw_selectors}){NOT_SEARCH_WRAPPER}{NOT_SEARCH_BAR}"
        lines.extend(
            build_rule_blocks(eng, specific_containers, attr_selectors, text_patterns, f"Specific ({eng})")
        )

    if "ecosia.org" in engine_set:
        lines.extend([
            "! Specific (ecosia.org) — Prevent surviving flex image tiles from stretching giant",
            "ecosia.org##article.image-feed__item:style(flex-grow: 0 !important; max-width: 280px !important;)",
            "",
        ])

    return lines
