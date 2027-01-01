import re

CHUNK_SIZE = 30

NOT_SEARCH_BAR = ':not(header *, nav *, [role="navigation"] *, form *, [role="search"] *, [role="combobox"] *, [role="listbox"] *, [role="option"] *, .acp-wrap *, .acp *, [class*="autocomplete"] *, [id*="dropdown"] *, [data-testid*="autocomplete"] *, [data-testid*="search"] *, [id*="searchbox"] *, [id*="searchform"] *, [class*="pagination" i] *, [id*="pagination" i] *, [aria-label*="pagination" i] *, table.AaVjTc *, #navcnt *, #hdtb *, #top_nav *, #b_header *, #hd *, #horizontal-bar *, #sbq-wrap *, .sbx *, div.L3eUgb *, div.o3j99 *, div.RNNXgb *, div.aajZCb *, #header_wrapper *, #search_wrapper *, div.header-wrap *, #fprs *, .spell_orig *, #ofr *, .gL9Hy *, .card-section *, [data-testid="did-you-mean"] *, #info-banners *, [class*="correction" i] *, [class*="altered" i] *)'

NOT_SEARCH_WRAPPER = ':not([role="navigation"], [role="search"], [role="combobox"], [role="listbox"], [role="option"], [class*="autocomplete"], [id*="dropdown"], [data-testid*="autocomplete"], [data-testid*="search"], [data-testid="mainline"], [id*="searchbox"], [id*="searchform"], [class*="pagination" i], [id*="pagination" i], [aria-label*="pagination" i], table.AaVjTc, #navcnt, #hdtb, #top_nav, #b_header, #hd, #ysch, #horizontal-bar, #doc, #bd, #results, #main, #web, #left, #right, #rso, #center_col, #rcnt, #search, #botstuff, #links_wrapper, #links, .mainline, .results, .acp-wrap, div.L3eUgb, div.o3j99, div.RNNXgb, div.aajZCb, #header_wrapper, #search_wrapper, div.header-wrap, div.site-wrapper, div#react-layout)'

UNIVERSAL_CONTAINERS = ":is(article, li, figure, aside, div.snippet, div.image-wrapper, button.image-result, div.news-card, div[data-pos], div[role='button'], div[data-id], div[data-ri], div[data-tbnid], :is(#search, #rcnt) div[data-hveid]:not(:has(div[data-hveid])), div[data-testid='result'], div[data-testid='image-result'], div[data-testid='video-result'])"

def chunked(items, size=CHUNK_SIZE):
    for i in range(0, len(items), size):
        yield items[i : i + size]

def regex_escape(text):
    return re.escape(text).replace("/", r"\/")

def add_token_attrs(attr_list, token, include_labels=True):
    attr_list.extend([
        f'a[href*="{token}" i]',
        f'[data-url*="{token}" i]',
        f'img[src*="{token}" i]',
    ])
    if include_labels:
        attr_list.extend([
            f'[aria-label*="{token}" i]',
            f'img[alt*="{token}" i]',
        ])

def build_patterns(domains, all_search_blocks):
    attr_selectors = []
    text_patterns = []

    for d in domains:
        root_name = d.split(".")[0]
        text_patterns.append(regex_escape(d))
        add_token_attrs(attr_selectors, d, include_labels=False)
        if len(root_name) >= 5:
            add_token_attrs(attr_selectors, root_name, include_labels=True)

    for term in all_search_blocks:
        parts = term.split()
        if len(parts) > 1:
            joined = "".join(parts)
            dot_slug = ".".join(parts)
            text_patterns.append(r".?".join(regex_escape(p) for p in parts))

            for sep in ("-", "_", ".", "+", "%20"):
                add_token_attrs(attr_selectors, sep.join(parts), include_labels=False)
            add_token_attrs(attr_selectors, joined, include_labels=True)

            for label in (term, dot_slug):
                attr_selectors.extend([
                    f'[aria-label*="{label}" i]',
                    f'img[alt*="{label}" i]',
                ])
        elif len(term) >= 5:
            text_patterns.append(f"\\b{regex_escape(term)}\\b")
            add_token_attrs(attr_selectors, term, include_labels=True)

    return list(dict.fromkeys(attr_selectors)), list(dict.fromkeys(text_patterns))

def build_rule_blocks(domains_prefix, raw_containers, attr_selectors, text_patterns, label):
    lines = []
    guard = f"{NOT_SEARCH_WRAPPER}{NOT_SEARCH_BAR}"
    if attr_selectors:
        lines.append(f"! {label} — Batched Native CSS Pre-Paint Rules")
        for group in chunked(attr_selectors, CHUNK_SIZE):
            lines.append(f"{domains_prefix}##{raw_containers}:has(:is({', '.join(group)})){guard}")
        lines.append("")
    if text_patterns:
        lines.append(f"! {label} — Batched Case-Insensitive Text Matching")
        for group in chunked(text_patterns, CHUNK_SIZE):
            lines.append(f"{domains_prefix}##{raw_containers}:has-text(/({'|'.join(group)})/i){guard}")
        lines.append("")
    return lines

def generate_universal_search(engines, exceptions, attr_selectors, text_patterns):
    lines = [
        "! ==========================================",
        "! UNIVERSAL SEARCH (GENERIC CORE)",
        "! ==========================================",
        "! 1. Website Exceptions",
    ]
    for d in exceptions:
        lines.append(f"@@||{d}^$document")
        lines.append(f"@@||{d}^$elemhide")
    lines.append("")
    lines.extend(
        build_rule_blocks(",".join(engines), UNIVERSAL_CONTAINERS, attr_selectors, text_patterns, "Universal Search")
    )
    return lines
