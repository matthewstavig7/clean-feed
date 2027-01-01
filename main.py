import os
import re
from datetime import datetime, timezone

VERSION = "v1.05b"
CHUNK_SIZE = 30

def load_lines(filepath):
    if not os.path.exists(filepath):
        return set()
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return {
            line.strip().lower()
            for line in f
            if line.strip() and not line.startswith("#") and not line.startswith("!")
        }

def write_file(filepath, lines):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def chunked(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]

def regex_escape(text):
    return re.escape(text).replace("/", r"\/")

def main():
    exceptions = sorted({"github.com"} | load_lines("exceptions.txt"))
    domains = sorted(load_lines("domains.txt") - set(exceptions))
    searches = sorted(load_lines("searches.txt"))
    thirst = sorted(load_lines("thirst_terms.txt"))
    built_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    domain_roots = {d.split(".")[0] for d in domains if len(d.split(".")[0]) >= 5}
    all_search_blocks = sorted(
        term for term in (set(searches) | set(thirst))
        if term not in domain_roots
    )

    # --- OUTPUT 1: Pure DNS Blocklist for AdGuard Home ---
    dns_lines = [
        f"! Title: Custom AdGuard Home Domain Blocklist ({VERSION})",
        f"! Version: {VERSION} (Built: {built_at})",
        "! Expires: 12 hours",
        f"! Total Domains: {len(domains)}",
        "",
        *(f"||{d}^" for d in domains),
    ]
    write_file("dns_blocklist.txt", dns_lines)

    # --- OUTPUT 2: Universal Search Filter ---
    search_engines = "google.com,bing.com,duckduckgo.com,brave.com,yahoo.com,startpage.com,ecosia.org"
    not_search_bar = ':not(header *, nav *, [role="navigation"] *, form *, [role="search"] *, [role="combobox"] *, [role="listbox"] *, [role="option"] *, .acp-wrap *, .acp *, [class*="autocomplete"] *, [id*="dropdown"] *, [data-testid*="autocomplete"] *, [data-testid*="search"] *, [id*="searchbox"] *, [id*="searchform"] *, [class*="pagination" i] *, [id*="pagination" i] *, [aria-label*="pagination" i] *, table.AaVjTc *, #navcnt *, #hdtb *, #top_nav *, #b_header *, #hd *, #horizontal-bar *, #sbq-wrap *, .sbx *, div.L3eUgb *, div.o3j99 *, div.RNNXgb *, div.aajZCb *, #header_wrapper *, #search_wrapper *, div.header-wrap *, #fprs *, .spell_orig *, #ofr *, .gL9Hy *, .card-section *, [data-testid="did-you-mean"] *, #info-banners *, [class*="correction" i] *, [class*="altered" i] *)'
    not_search_wrapper = ':not([role="navigation"], [role="search"], [role="combobox"], [role="listbox"], [role="option"], [class*="autocomplete"], [id*="dropdown"], [data-testid*="autocomplete"], [data-testid*="search"], [data-testid="mainline"], [id*="searchbox"], [id*="searchform"], [class*="pagination" i], [id*="pagination" i], [aria-label*="pagination" i], table.AaVjTc, #navcnt, #hdtb, #top_nav, #b_header, #hd, #ysch, #horizontal-bar, #doc, #bd, #results, #main, #web, #left, #right, #rso, #center_col, #rcnt, #search, #botstuff, #links_wrapper, #links, .mainline, .results, .acp-wrap, div.L3eUgb, div.o3j99, div.RNNXgb, div.aajZCb, #header_wrapper, #search_wrapper, div.header-wrap, div.site-wrapper, div#react-layout)'
    generic_containers = f":is(article, li, figure, aside, div.snippet, div.image-wrapper, div[data-pos], div[role='button'], div[data-id], div[data-ri], div[data-tbnid], div.MjjYud, video-voyager, :is(#search, #rcnt) div[data-hveid]:not(:has(div[data-hveid])), div[data-testid='result'], div[data-testid='image-result'], div[data-testid='video-result']){not_search_wrapper}{not_search_bar}"

    browser_lines = [
        f"! Title: Pure Generic Universal Search Filter ({VERSION})",
        f"! Version: {VERSION} (Built: {built_at})",
        "! Expires: 12 hours",
        f"! Domains: {len(domains)} | Searches: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        "! A1. Website Exceptions",
    ]
    for d in exceptions:
        browser_lines.append(f"@@||{d}^$document")
        browser_lines.append(f"@@||{d}^$elemhide")
    browser_lines.append("")

    attr_selectors = []
    text_patterns = []

    # A2. Blocked Domains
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

    # A3. Blocked Searches & Thirst Terms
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

    attr_selectors = list(dict.fromkeys(attr_selectors))
    text_patterns = list(dict.fromkeys(text_patterns))

    if attr_selectors:
        browser_lines.append("! A2. Batched Native CSS Pre-Paint Rules")
        for group in chunked(attr_selectors, CHUNK_SIZE):
            inner = ", ".join(group)
            browser_lines.append(f"{search_engines}##{generic_containers}:has(:is({inner}){not_search_bar})")
        browser_lines.append("")

    if text_patterns:
        browser_lines.append("! A3. Batched Case-Insensitive Text Matching")
        for group in chunked(text_patterns, CHUNK_SIZE):
            joined_regex = "|".join(group)
            browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/({joined_regex})/i)")

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
