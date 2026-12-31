import re
from utils import write_file

def build_core_filters(terms, exceptions, output_path="filters.txt"):
    exclude_prefix = ",".join(f"~{d}" for d in exceptions)
    search_engines = "google.com,bing.com,duckduckgo.com"
    social_feeds = "reddit.com,x.com"
    non_search = f"{exclude_prefix},~google.com,~bing.com,~duckduckgo.com,~reddit.com,~x.com"

    lines = [
        "! Title: High-Precision Explicit Terminology Filter",
        "! Expires: 12 hours",
        f"! Active Terms: {len(terms)} | Exempt Sites: {len(exceptions)}",
        "",
        "! 1. Website Exceptions",
    ]
    for domain in exceptions:
        lines.append(f"@@||{domain}^$document")
        lines.append(f"@@||{domain}^$elemhide")
    lines.append("")

    if terms:
        escaped_terms = "|".join(re.escape(t) for t in terms)
        lines.append("! 2. Remove Matching Cards on Search & Social Feeds")
        lines.append(
            f"{search_engines}#?#div.g, div.MjjYud, li.b_algo:has-text(/\\b({escaped_terms})\\b/i)"
        )
        lines.append(
            f"{social_feeds}#?#article, shreddit-post:has-text(/\\b({escaped_terms})\\b/i)"
        )
        lines.append("")
        lines.append("! 3. Blank Matching Webpages")
        lines.append(f"{non_search}#?#body:has-text(/\\b({escaped_terms})\\b/i)")

    write_file(output_path, lines)
