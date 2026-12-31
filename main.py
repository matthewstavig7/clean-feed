from utils import load_lines
from core_builder import build_core_filters
from media_builder import build_media_filters

def main():
    terms = sorted(load_lines("terms.txt"))
    exceptions = sorted({"github.com"} | load_lines("exceptions.txt"))

    build_core_filters(terms, exceptions, "filters.txt")
    build_media_filters(terms, exceptions, "media_filters.txt")

if __name__ == "__main__":
    main()
