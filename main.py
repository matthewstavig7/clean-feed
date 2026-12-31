import os
import re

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

    # --- OUTPUT 1: Pure DNS Blocklist for AdGuard Home ---
    dns_lines = [
        "! Title: Custom AdGuard Home Domain Blocklist",
        "! Expires: 12 hours",
        f"! Total Domains: {len(domains)}",
        "",
    ]
    for d in domains:
        dns_lines.append(f"||{d}^")
    write_file("dns_blocklist.txt", dns_lines)

    # --- OUTPUT 2: Layered Universal + Engine-Specific Search Filter ---
    search_engines = "google.com,bing.com,duckduckgo.com,brave.com,yahoo.com,startpage.com,ecosia.org"
    generic_containers = ":is(article, li, figure, aside, div[data-id], div[data-ri], div[data-hveid])"

    browser_lines = [
        "! Title: Layered Universal + Engine-Specific Search Filter",
        "! Expires: 12 hours",
        f"! Domains: {len(domains)} | Searches: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        "! ==========================================",
        "! PART A: GENERIC UNIVERSAL LAYER (ALL ENGINES)",
        "! ==========================================",
        "",
        "! A1. Website Exceptions",
    ]
    for d in exceptions:
        browser_lines.append(f"@@||{d}^$document")
        browser_lines.append(f"@@||{d}^$elemhide")
    browser_lines.append("")

    # A2. Universal Search Query URL Blocks
    if all_search_blocks:
        browser_lines.append("! A2. Universal Search Query URL Blocks")
        for term in all_search_blocks:
            parts = term.split()
            if len(parts) > 1:
                for q in sorted({"+".join(parts), "%20".join(parts), "-".join(parts), "".join(parts)}):
                    browser_lines.append(f"*{q}*$document,subdocument,xmlhttprequest,other")
            elif len(term) >= 5:
                browser_lines.append(f"*{term}*$document,subdocument,xmlhttprequest,other")
        browser_lines.append("")

    # A3. Generic Semantic Container Hiding (Domains & Terms)
    browser_lines.append("! A3. Generic Semantic Container Hiding (Domains & Terms)")
    for d in domains:
        root_name = d.split(".")[0]
        escaped_d = re.escape(d)
        if len(root_name) >= 5:
            browser_lines.append(
                f'{search_engines}##{generic_containers}:has(a[href*="{d}" i], [data-href*="{d}" i], a[aria-label*="{root_name}" i], img[alt*="{root_name}" i])'
            )
        else:
            browser_lines.append(
                f'{search_engines}##{generic_containers}:has(a[href*="{d}" i], [data-href*="{d}" i])'
            )
        browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{escaped_d}/i)")

    for term in all_search_blocks:
        parts = term.split()
        if len(parts) > 1:
            spaced_slug = "-".join(parts)
            under_slug = "_".join(parts)
            joined = "".join(parts)
            escaped_term = re.escape(term)
            browser_lines.append(
                f'{search_engines}##{generic_containers}:has(a[href*="{spaced_slug}" i], a[href*="{under_slug}" i], a[href*="{joined}" i], img[alt*="{term}" i])'
            )
            browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{escaped_term}/i)")
        elif len(term) >= 5:
            escaped_term = re.escape(term)
            browser_lines.append(
                f'{search_engines}##{generic_containers}:has(a[href*="{term}" i], img[alt*="{term}" i])'
            )
            browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{escaped_term}/i)")
    browser_lines.append("")

    # ==========================================
    # PART B: ENGINE-SPECIFIC CUSTOM OVERRIDES
    # ==========================================
    browser_lines.extend([
        "! ==========================================",
        "! PART B: ENGINE-SPECIFIC CUSTOM OVERRIDES",
        "! ==========================================",
        "",
        "! B1. Google (Nested Cards, Short Videos Shelf & Suggestion Chips)",
        "google.com##div.MjjYud:has(.VaiWld)",
    ])
    google_cards = ":is(div.MjjYud:not(:has(div.MjjYud)), div.N54PNb, div.srKXP, div.g, div.tF2Cxc, div.WlydOe, div.PmEWq, div.rIRoKf, div.sATSHe, video-voyager)"
    google_chips = "google.com##:is(div.IUOThf, div.CJ85cc, g-scrolling-carousel)"
    for d in domains:
        root_name = d.split(".")[0]
        escaped_d = re.escape(d)
        if len(root_name) >= 5:
            browser_lines.append(
                f'google.com##{google_cards}:has(a[href*="{d}" i], [data-href*="{d}" i], a[aria-label*="{root_name}" i], img[alt*="{root_name}" i])'
            )
            browser_lines.append(f'{google_chips}:has(a[href*="{root_name}" i])')
        else:
            browser_lines.append(
                f'google.com##{google_cards}:has(a[href*="{d}" i], [data-href*="{d}" i])'
            )
        browser_lines.append(f"google.com##:is(div.tF2Cxc, div.N54PNb, div#rhs):has-text(/{escaped_d}/i)")

    for term in all_search_blocks:
        parts = term.split()
        if len(parts) > 1:
            spaced_slug = "-".join(parts)
            under_slug = "_".join(parts)
            joined = "".join(parts)
            escaped_term = re.escape(term)
            browser_lines.append(
                f'google.com##{google_cards}:has(a[href*="{spaced_slug}" i], a[href*="{under_slug}" i], a[href*="{joined}" i], img[alt*="{term}" i])'
            )
            browser_lines.append(f"google.com##:is(div.tF2Cxc, div.N54PNb, div#rhs):has-text(/{escaped_term}/i)")
            browser_lines.append(f'{google_chips}:has(a[href*="{"+".join(parts)}" i], a[href*="{"%20".join(parts)}" i])')
        elif len(term) >= 5:
            escaped_term = re.escape(term)
            browser_lines.append(
                f'google.com##{google_cards}:has(a[href*="{term}" i], img[alt*="{term}" i])'
            )
            browser_lines.append(f"google.com##:is(div.tF2Cxc, div.N54PNb, div#rhs):has-text(/{escaped_term}/i)")
            browser_lines.append(f'{google_chips}:has(a[href*="{term}" i])')
    browser_lines.append("")

    # B2. Bing (Images, Videos, Shorts & Suggestion Pills)
    browser_lines.append("! B2. Bing (Images, Videos, Shorts & Suggestion Pills)")
    bing_cards = ":is(div.iuscp, div.dg_u, div.dg_v, div.mc_vtvc, div.mc_fgvc_u, div.mc_vtvc_con_rc, div.vr_item, div.vs_item, div.vs_cont, div.sv_item, div.b_rich, div.b_vPanel, div.b_vid)"
    bing_chips = "bing.com##:is(div.b_rs, ul.b_vList, ul.b_hList, div.dg_b, div.irhc, div.b_car, div.vr_rc)"
    for d in domains:
        root_name = d.split(".")[0]
        escaped_d = re.escape(d)
        if len(root_name) >= 5:
            browser_lines.append(f'bing.com##{bing_cards}:has([m*="{d}" i], [m*="{root_name}" i], a[href*="{d}" i], img[alt*="{root_name}" i])')
            browser_lines.append(f'{bing_chips}:has(a[href*="{root_name}" i])')
        else:
            browser_lines.append(f'bing.com##{bing_cards}:has([m*="{d}" i], a[href*="{d}" i])')
        browser_lines.append(f"bing.com##:is({bing_cards}, ol#b_context, div.b_entityTP):has-text(/{escaped_d}/i)")

    for term in all_search_blocks:
        parts = term.split()
        if len(parts) > 1:
            spaced_slug = "-".join(parts)
            joined = "".join(parts)
            escaped_term = re.escape(term)
            browser_lines.append(f'bing.com##{bing_cards}:has([m*="{term}" i], [m*="{spaced_slug}" i], [m*="{joined}" i], img[alt*="{term}" i])')
            browser_lines.append(f"bing.com##:is({bing_cards}, ol#b_context, div.b_entityTP):has-text(/{escaped_term}/i)")
            browser_lines.append(f'{bing_chips}:has(a[href*="{"+".join(parts)}" i], a[href*="{"%20".join(parts)}" i])')
        elif len(term) >= 5:
            escaped_term = re.escape(term)
            browser_lines.append(f'bing.com##{bing_cards}:has([m*="{term}" i], img[alt*="{term}" i])')
            browser_lines.append(f"bing.com##:is({bing_cards}, ol#b_context, div.b_entityTP):has-text(/{escaped_term}/i)")
            browser_lines.append(f'{bing_chips}:has(a[href*="{term}" i])')
    browser_lines.append("")

    # B3. DuckDuckGo (Video & Image Tiles)
    browser_lines.append("! B3. DuckDuckGo (Video & Image Tiles)")
    ddg_cards = ':is(div.tile--vid, div.tile--img, div.tile--img__sub, div.is-media, div[data-testid="zci-images"] div, div.module--about)'
    for d in domains:
        root_name = d.split(".")[0]
        escaped_d = re.escape(d)
        if len(root_name) >= 5:
            browser_lines.append(f'duckduckgo.com##{ddg_cards}:has(a[href*="{d}" i], a[href*="{root_name}" i], img[alt*="{root_name}" i])')
        else:
            browser_lines.append(f'duckduckgo.com##{ddg_cards}:has(a[href*="{d}" i])')
        browser_lines.append(f"duckduckgo.com##{ddg_cards}:has-text(/{escaped_d}/i)")

    for term in all_search_blocks:
        parts = term.split()
        if len(parts) > 1:
            escaped_term = re.escape(term)
            browser_lines.append(f"duckduckgo.com##{ddg_cards}:has-text(/{escaped_term}/i)")
        elif len(term) >= 5:
            escaped_term = re.escape(term)
            browser_lines.append(f"duckduckgo.com##{ddg_cards}:has-text(/{escaped_term}/i)")
    browser_lines.append    # B4. Brave Search (Snippet Cards & Image/Video Tiles)
    browser_lines.append("! B4. Brave Search (Snippet Cards & Image/Video Tiles)")
    brave_cards = ':is(div.snippet, div.image-tile, [data-testid="image-tile"], div.grid-tile)'
    for d in domains:
        root_name = d.split(".")[0]
        escaped_d = re.escape(d)
        if len(root_name) >= 5:
            browser_lines.append(
                f'brave.com##{brave_cards}:has(a[href*="{d}" i], a[href*="{root_name}" i], img[alt*="{root_name}" i])'
            )
        else:
            browser_lines.append(
                f'brave.com##{brave_cards}:has(a[href*="{d}" i])'
            )
        browser_lines.append(f"brave.com##{brave_cards}:has-text(/{escaped_d}/i)")

    for term in all_search_blocks:
        parts = term.split()
        if len(parts) > 1:
            escaped_term = re.escape(term)
            browser_lines.append(f"brave.com##{brave_cards}:has-text(/{escaped_term}/i)")
        elif len(term) >= 5:
            escaped_term = re.escape(term)
            browser_lines.append(f"brave.com##{brave_cards}:has-text(/{escaped_term}/i)")

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
