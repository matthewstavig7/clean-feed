import os
import re
from datetime import datetime, timezone

VERSION = "v1.04e"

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

def main():
    domains = sorted(load_lines("domains.txt"))
    searches = sorted(load_lines("searches.txt"))
    thirst = sorted(load_lines("thirst_terms.txt"))
    exceptions = sorted({"github.com"} | load_lines("exceptions.txt"))
    all_search_blocks = sorted(set(searches) | set(thirst))
    built_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # --- OUTPUT 1: Pure DNS Blocklist for AdGuard Home ---
    dns_lines = [
        f"! Title: Custom AdGuard Home Domain Blocklist ({VERSION})",
        f"! Version: {VERSION} (Built: {built_at})",
        "! Expires: 12 hours",
        f"! Total Domains: {len(domains)}",
        "",
    ]
    for d in domains:
        dns_lines.append(f"||{d}^")
    write_file("dns_blocklist.txt", dns_lines)

    # --- OUTPUT 2: Pure Generic Universal Search Filter (Part A Only) ---
    search_engines = "google.com,bing.com,duckduckgo.com,brave.com,yahoo.com,startpage.com,ecosia.org"
    not_search_bar = ':not(header *, nav *, [role="navigation"] *, form *, [role="search"] *, [role="combobox"] *, [role="listbox"] *, [role="option"] *, .acp-wrap *, .acp *, [class*="autocomplete"] *, [id*="dropdown"] *, [data-testid*="autocomplete"] *, [data-testid*="search"] *, [id*="searchbox"] *, [id*="searchform"] *, #hdtb *, #top_nav *, #b_header *, #hd *, #horizontal-bar *, #sbq-wrap *, .sbx *, div.L3eUgb *, div.o3j99 *, div.RNNXgb *, div.aajZCb *, #header_wrapper *, #search_wrapper *, div.header-wrap *)'
    not_search_wrapper = ':not([role="navigation"], [role="search"], [role="combobox"], [role="listbox"], [role="option"], [class*="autocomplete"], [id*="dropdown"], [data-testid*="autocomplete"], [data-testid*="search"], [id*="searchbox"], [id*="searchform"], #hdtb, #top_nav, #b_header, #hd, #ysch, #horizontal-bar, #doc, #bd, #results, #main, #web, #left, #right, .acp-wrap, div.L3eUgb, div.o3j99, div.RNNXgb, div.aajZCb, #header_wrapper, #search_wrapper, div.header-wrap, div.site-wrapper, div#react-layout)'
    generic_containers = f":is(article, li, figure, aside, div[role='button'], div[data-id], div[data-ri], :is(#search, #rcnt) div[data-hveid], div[data-testid]){not_search_wrapper}{not_search_bar}"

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

    # A2. Generic Semantic Container Hiding (Native CSS :has first for zero-flash pre-paint, plus :upward & :has-text fallback)
    if domains:
        browser_lines.append("! A2. Generic Domain Hiding (Native CSS Pre-Paint + Procedural Fallback)")
        for d in domains:
            root_name = d.split(".")[0]
            escaped_d = re.escape(d)
            if len(root_name) >= 5:
                attr_match = f':is(a[href*="{d}" i], [data-href*="{d}" i], [data-url*="{d}" i], a[title*="{root_name}" i], [aria-label*="{root_name}" i], img[alt*="{root_name}" i], img[src*="{root_name}" i], img[data-src*="{root_name}" i]){not_search_bar}'
            else:
                attr_match = f':is(a[href*="{d}" i], [data-href*="{d}" i], [data-url*="{d}" i], a[title*="{d}" i], img[src*="{d}" i], img[data-src*="{d}" i]){not_search_bar}'
            # Native CSS :has() runs at document-start (prevents split-second flash)
            browser_lines.append(f"{search_engines}##{generic_containers}:has({attr_match})")
            # Procedural fallbacks for non-semantic wrappers or plain-text domain mentions
            browser_lines.append(f"{search_engines}##{attr_match}:upward(3)")
            browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{escaped_d}/i)")
        browser_lines.append("")

    # A3. Generic Semantic Container Hiding (Blocked Searches & Thirst Terms)
    if all_search_blocks:
        browser_lines.append("! A3. Generic Search & Thirst Hiding (Native CSS Pre-Paint + Procedural Fallback)")
        for term in all_search_blocks:
            parts = term.split()
            if len(parts) > 1:
                spaced_slug = "-".join(parts)
                under_slug = "_".join(parts)
                plus_slug = "+".join(parts)
                pct_slug = "%20".join(parts)
                joined = "".join(parts)
                escaped_term = re.escape(term)
                attr_match = f':is(a[href*="{spaced_slug}" i], a[href*="{under_slug}" i], a[href*="{plus_slug}" i], a[href*="{pct_slug}" i], a[href*="{joined}" i], [data-url*="{spaced_slug}" i], [data-url*="{joined}" i], a[title*="{term}" i], [aria-label*="{term}" i], [aria-label*="{joined}" i], img[alt*="{term}" i], img[alt*="{joined}" i], img[src*="{spaced_slug}" i], img[src*="{plus_slug}" i], img[src*="{pct_slug}" i], img[src*="{joined}" i], img[data-src*="{spaced_slug}" i], img[data-src*="{joined}" i]){not_search_bar}'
                browser_lines.append(f"{search_engines}##{generic_containers}:has({attr_match})")
                browser_lines.append(f"{search_engines}##{attr_match}:upward(3)")
                browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{escaped_term}/i)")
                browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{re.escape(joined)}/i)")
            elif len(term) >= 5:
                escaped_term = re.escape(term)
                attr_match = f':is(a[href*="{term}" i], [data-url*="{term}" i], a[title*="{term}" i], [aria-label*="{term}" i], img[alt*="{term}" i], img[src*="{term}" i], img[data-src*="{term}" i]){not_search_bar}'
                browser_lines.append(f"{search_engines}##{generic_containers}:has({attr_match})")
                browser_lines.append(f"{search_engines}##{attr_match}:upward(3)")
                browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/\\b{escaped_term}\\b/i)")

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
