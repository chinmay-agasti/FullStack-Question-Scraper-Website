from scrapers.universal_scraper import UniversalScraper

class JavaScraper(UniversalScraper):
    def __init__(self, job_id):
        super().__init__(
            job_id=job_id,
            domain_slug='java',
            category_name='Java'
        )