from scrapers import BookScraper

def collect():
    products = []
    for scraper in (BookScraper(pages=5),):
        found = scraper.fetch()
        print(f"[{scraper.name}] зібрано {len(found)}")
        products.extend(found)
    return products
