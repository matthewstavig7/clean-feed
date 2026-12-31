import re

def build_core_filters(terms, exceptions):
    exclude_prefix = ",".join(f"~{d}" for d in exceptions)
    search_engines = "google.com,bing.com,duckduckgo.com"
    social_feeds = "reddit.com,x.com"
    non_search = f"{exclude_prefix},~google.com,~bing.com,~duckduckgo.com,~reddit.com,~x.com"

    lines = [
        "! 1. Website Exceptions",
    ]
    for domain in exceptions:
        lines.append(f"@@||{domain}^$document")
        lines.append(f"@@||{domain}^$elemhide")
    lines.append("")

    if terms:
        escaped_terms = "|".join(re.escape(t) for t in terms)
        lines.append("! 2. Remove Individual Cards on Search & Social Feeds")
        lines.append(
            f"{search_engines}#?#div.g, div.tF2Cxc, div.N54PNb, li.b_algo:has-text(/\\b({escaped_terms})\\b/i)"
        )
        lines.append(
            f"{social_feeds}#?#article, shreddit-post:has-text(/\\b({escaped_terms})\\b/i)"
        )
        lines.append("")
        lines.append("! 3. Blank Matching Webpages")
        lines.append(f"{non_search}#?#body:has-text(/\\b({escaped_terms})\\b/i)")
        lines.append("")

    return lines
