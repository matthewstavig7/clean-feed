import re

CHUNK_SIZE = 30

NOT_SEARCH_BAR = ':not(header *, nav *, [role="navigation"] *, form *, [role="search"] *, [role="combobox"] *, [role="listbox"] *, [role="option"] *, .acp-wrap *, .acp *, [class*="autocomplete"] *, [id*="dropdown"] *, [data-testid*="autocomplete"] *, [data-testid*="search"] *, [id*="searchbox"] *, [id*="searchform"] *, [class*="pagination" i] *, [id*="pagination" i] *, [aria-label*="pagination" i] *, table.AaVjTc *, #navcnt *, #hdtb *, #top_nav *, #b_header *, #hd *, #horizontal-bar *, #sbq-wrap *, .sbx *, div.L3eUgb *, div.o3j99 *, div.RNNXgb *, div.aajZCb *, #header_wrapper *, #search_wrapper *, div.header-wrap *, #fprs *, .spell_orig *, #ofr *, .gL9Hy *, .card-section *, [data-testid="did-you-mean"] *, #info-banners *, [class*="correction" i] *, [class*="altered" i] *)'

NOT_SEARCH_WRAPPER = ':not([role="navigation"], [role="search"], [role="combobox"], [role="listbox"], [role="option"], [class*="autocomplete"], [id*="dropdown"], [data-testid*="autocomplete"], [data-testid*="search"], [data-testid="mainline"], [id*="searchbox"], [id*="searchform"], [class*="pagination" i], [id*="pagination" i], [aria-label*="pagination" i], table.AaVjTc, #navcnt, #hdtb, #top_nav, #b_header, #hd, #ysch, #horizontal-bar, #doc, #bd, #results, #main, #web, #left, #right, #rso, #center_col, #rcnt, #search, #botstuff, #links_wrapper, #links, .mainline, .results, .acp-wrap, div.L3eUgb, div.o3j99, div.RNNXgb, div.aajZCb, #header_wrapper, #search_wrapper, div.header-wrap, div.site-wrapper, div#react-layout)'

def chunked(items, size=CHUNK_SIZE):
    for i in range(0, len(items), size):
        yield items[i : i + size]

def regex_escape(text):
    return re.escape(text).replace("/", r"\/")

def build_patterns(domains, all_search_blocks):
    attr_selectors = []
    text_patterns = []

    for d in domains:
        root_name = d.split(".")[0]
        text_patterns.append(regex_escape(d))
        attr_selectors.extend([
            f'a[href*="{d}" i]',
            f'[data-href*="{d}" i]',
            f'[data-url*="{d}" i]',
            f'a[title*="{d}" i]',
            f'img[src*="{d}" i]',
            f'img[data-src*="{d}" i]',
        ])
        if len(root_name) >= 5:
            attr_selectors.extend([
                f'a[title*="{root_name}" i]',
                f'[aria-label*="{root_name}" i]',
                f'img[alt*="{root_name}" i]',
                f'img[src*="{root_name}" i]',
                f'img[data-src*="{root_name}" i]',
            ])

    for term in all_search_blocks:
        parts = term.split()
        if len(parts) > 1:
            spaced_slug = "-".join(parts)
            under_slug = "_".join(parts)
            dot_slug = ".".join(parts)
            x_slug = "x".join(parts)
            plus_slug = "+".join(parts)
            pct_slug = "%20".join(parts)
            joined = "".join(parts)
            text_patterns.extend([
                regex_escape(term),
                regex_escape(joined),
                regex_escape(under_slug),
                regex_escape(dot_slug),
                regex_escape(x_slug),
            ])
            attr_selectors.extend([
                f'a[href*="{spaced_slug}" i]',
                f'a[href*="{under_slug}" i]',
                f'a[href*="{dot_slug}" i]',
                f'a[href*="{x_slug}" i]',
                f'a[href*="{plus_slug}" i]',
                f'a[href*="{pct_slug}" i]',
                f'a[href*="{joined}" i]',
                f'[data-url*="{spaced_slug}" i]',
                f'[data-url*="{dot_slug}" i]',
                f'[data-url*="{x_slug}" i]',
                f'[data-url*="{joined}" i]',
                f'a[title*="{term}" i]',
                f'a[title*="{dot_slug}" i]',
                f'[aria-label*="{term}" i]',
                f'[aria-label*="{dot_slug}" i]',
                f'[aria-label*="{joined}" i]',
                f'img[alt*="{term}" i]',
                f'img[alt*="{dot_slug}" i]',
                f'img[alt*="{joined}" i]',
                f'img[src*="{spaced_slug}" i]',
                f'img[src*="{dot_slug}" i]',
                f'img[src*="{plus_slug}" i]',
                f'img[src*="{pct_slug}" i]',
                f'img[src*="{joined}" i]',
                f'img[data-src*="{spaced_slug}" i]',
                f'img[data-src*="{joined}" i]',
            ])
        elif len(term) >= 5:
            escaped_term = regex_escape(term)
            text_patterns.append(f"\\b{escaped_term}\\b")
            attr_selectors.extend([
                f'a[href*="{term}" i]',
                f'[data-url*="{term}" i]',
                f'a[title*="{term}" i]',
                f'[aria-label*="{term}" i]',
                f'img[alt*="{term}" i]',
                f'img[src*="{term}" i]',
                f'img[data-src*="{term}" i]',
            ])

    return list(dict.fromkeys(attr_selectors)), list(dict.fromkeys(text_patterns))

def build_rule_blocks(domains_prefix, containers, attr_selectors, text_patterns, label):
    lines = []
    if attr_selectors:
        lines.append(f"! {label} — Batched Native CSS Pre-Paint Rules")
        for group in chunked(attr_selectors, CHUNK_SIZE):
            inner = ", ".join(group)
            lines.append(f"{domains_prefix}##{containers}:has(:is({inner}){NOT_SEARCH_BAR})")
        lines.append("")
    if text_patterns:
        lines.append(f"! {label} — Batched Case-Insensitive Text Matching")
        for group in chunked(text_patterns, CHUNK_SIZE):
            joined_regex = "|".join(group)
            lines.append(f"{domains_prefix}##{containers}:has-text(/({joined_regex})/i)")
        lines.append("")
    return lines

def generate_universal_search(engines, exceptions, attr_selectors, text_patterns):
    search_engines = ",".join(engines)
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

    universal_containers = f":is(article, li, figure, aside, div.snippet, div.image-wrapper, div.image-result, button.image-result, div.news-card, div[data-pos], div[role='button'], div[data-id], div[data-ri], div[data-tbnid], :is(#search, #rcnt) div[data-hveid]:not(:has(div[data-hveid])), div[data-testid='result'], div[data-testid='image-result'], div[data-testid='video-result']){NOT_SEARCH_WRAPPER}{NOT_SEARCH_BAR}"
    lines.extend(
        build_rule_blocks(search_engines, universal_containers, attr_selectors, text_patterns, "Universal Search")
    )
    return lines
