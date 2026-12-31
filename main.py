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

    # --- OUTPUT 2: Zero-Lag Browser Companion Filter ---
    google_cards = ":is(div.MjjYud:not(:has(div.MjjYud)), div.N54PNb, div.srKXP, div.g, div.tF2Cxc, div.WlydOe, div.PmEWq, div.rIRoKf, div.sATSHe, video-voyager)"
    bing_cards = ":is(li.b_algo, li.b_ans, div.iuscp, div.dg_u, div.mc_vtvc, div.mc_fgvc_u, div.mc_vtvc_con_rc, div.vr_item)"
    ddg_cards = ':is(article[data-testid="result"], li[data-layout="organic"], div.tile--img, div.tile--vid, div[data-ri], div[data-id])'
    all_cards = f":is({google_cards}, {bing_cards}, {ddg_cards})"
    search_engines = "google.com,bing.com,duckduckgo.com"

    browser_lines = [
        "! Title: Zero-Lag AdGuard Home Companion Filter",
        "! Expires: 12 hours",
        f"! Domains Hidden: {len(domains)} | Search Blocks: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        "! 1. Website Exceptions",
    ]
    for d in exceptions:
        browser_lines.append(f"@@||{d}^$document")
        browser_lines.append(f"@@||{d}^$elemhide")
    browser_lines.append("")

    # 2. Hide individual search, image & video cards for blocked domains (Google + Bing + DDG)
    if domains:
        browser_lines.append(
            "! 2. Hide Individual Search, Image & Video Cards for Blocked Domains"
        )
        for d in domains:
            root_name = d.split(".")[0]
            if len(root_name) >= 5:
                browser_lines.append(
                    f'{search_engines}##{all_cards}:has(a[href*="{d}" i], [data-href*="{d}" i], [m*="{d}" i], a[aria-label*="{root_name}" i], img[alt*="{root_name}" i])'
                )
            else:
                browser_lines.append(
                    f'{search_engines}##{all_cards}:has(a[href*="{d}" i], [data-href*="{d}" i], [m*="{d}" i])'
                )
        browser_lines.append("")

    # 3. Block search URLs AND hide matching individual image/video tiles
    all_search_blocks = sorted(set(searches) | set(thirst))
    if all_search_blocks:
        browser_lines.append(
            "! 3. Search Query Blocks & Individual Image/Video Tile Hiding"
        )
        for term in all_search_blocks:
            parts = term.split()
            if len(parts) > 1:
                spaced_slug = "-".join(parts)
                under_slug = "_".join(parts)
                plus_slug = "+".join(parts)
                pct_slug = "%20".join(parts)
                joined = "".join(parts)
                browser_lines.append(f"*{'*'.join(parts)}*$document,xmlhttprequest")
                browser_lines.append(f"*{plus_slug}*$document,xmlhttprequest")
                browser_lines.append(f"*{pct_slug}*$document,xmlhttprequest")
                browser_lines.append(f"*{joined}*$document,xmlhttprequest")
                browser_lines.append(
                    f'{search_engines}##{all_cards}:has(a[href*="{spaced_slug}" i], a[href*="{under_slug}" i], a[href*="{joined}" i], img[alt*="{term}" i])'
                )
            elif len(term) >= 5:
                browser_lines.append(f"*{term}*$document,xmlhttprequest")
                browser_lines.append(
                    f'{search_engines}##{all_cards}:has(a[href*="{term}" i], img[alt*="{term}" i])'
                )
        browser_lines.append("")

    # 4. Remove Google Short Videos shelf
    browser_lines.append("! 4. Remove Entire Short Videos Shelf")
    browser_lines.append("google.com##div.MjjYud:has(.VaiWld)")
    browser_lines.append("")

    # 5. All-Tab & Video Text Matching on Result Cards & Knowledge/Profile Sidebars (Google + Bing + DDG)
    browser_lines.append("! 5. Hide All-Tab Cards, Video Cards & Knowledge Sidebars Matching Blocked Domains or Terms")
    text_cards = ':is(div.tF2Cxc, div.N54PNb, div#rhs, li.b_algo, li.b_ans, ol#b_context, div.b_entityTP, div.mc_vtvc, div.mc_fgvc_u, div.vr_item, article[data-testid="result"], section[data-testid="about"], div.module--about)'
    for d in domains:
        escaped_d = re.escape(d)
        browser_lines.append(
            f"{search_engines}##{text_cards}:has-text(/{escaped_d}/i)"
        )
    for term in all_search_blocks:
        if len(term) >= 5:
            escaped_term = re.escape(term)
            browser_lines.append(
                f"{search_engines}##{text_cards}:has-text(/{escaped_term}/i)"
            )
    browser_lines.append("")

    # 6. Hide Related-Search Suggestion Chips (Google + Bing + DDG)
    browser_lines.append("! 6. Hide Suggestion Chips for Blocked Domains & Terms")
    chip_bars = f'{search_engines}##:is(div.IUOThf, div.CJ85cc, g-scrolling-carousel, div.b_rs, ul.b_vList, ul.b_hList, div.dg_b, div.irhc, div.b_car, div.vr_rc, div.related-searches)'
    for d in domains:
        root_name = d.split(".")[0]
        if len(root_name) >= 5:
            browser_lines.append(f'{chip_bars}:has(a[href*="{root_name}" i])')
    for term in all_search_blocks:
        parts = term.split()
        if len(parts) > 1:
            browser_lines.append(
                f'{chip_bars}:has(a[href*="{"+".join(parts)}" i], a[href*="{"%20".join(parts)}" i])'
            )
        elif len(term) >= 5:
            browser_lines.append(f'{chip_bars}:has(a[href*="{term}" i])')

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
