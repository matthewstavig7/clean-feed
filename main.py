from utils import load_lines, write_file
from core_builder import build_core_filters
from media_builder import build_media_filters

def main():
    terms = sorted(load_lines("terms.txt"))
    exceptions = sorted({"github.com"} | load_lines("exceptions.txt"))

    header = [
        "! Title: High-Precision Explicit & Media Filter",
        "! Expires: 12 hours",
        f"! Active Terms: {len(terms)} | Exempt Sites: {len(exceptions)}",
        ""
    ]

    core_rules = build_core_filters(terms, exceptions)
    media_rules = build_media_filters(terms, exceptions)

    # Single combined file for your devices
    write_file("filters.txt", header + core_rules + media_rules)

    # Standalone copy if you ever want to paste media rules elsewhere
    write_file("media_filters.txt", header + media_rules)

if __name__ == "__main__":
    main()
