from universal_search import NOT_SEARCH_BAR, NOT_SEARCH_WRAPPER, build_rule_blocks

SPECIFIC_ENGINE_CONTAINERS = {
    "google.com": "div.MjjYud, video-voyager",
    "bing.com": "div.mc_vtvc, div.mmlp",
    "startpage.com": "div.w-gl__result, div.image-container",
}

def generate_specific_search_engines(engines, attr_selectors, text_patterns):
    engine_set = set(engines)
    active = {eng: sel for eng, sel in SPECIFIC_ENGINE_CONTAINERS.items() if eng in engine_set}
    if not active:
        return []

    lines = [
        "! ==========================================",
        "! SPECIFIC SEARCH ENGINES (CUSTOM CONTAINERS)",
        "! ==========================================",
    ]
    for eng, raw_selectors in active.items():
        specific_containers = f":is({raw_selectors}){NOT_SEARCH_WRAPPER}{NOT_SEARCH_BAR}"
        lines.extend(
            build_rule_blocks(eng, specific_containers, attr_selectors, text_patterns, f"Specific ({eng})")
        )
    return lines
