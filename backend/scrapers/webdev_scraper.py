from scrapers.universal_scraper import UniversalScraper

class WebDevelopmentScraper(UniversalScraper):
    def __init__(self, job_id):
        super().__init__(
            job_id=job_id,
            domain_slug='web-development',
            category_name='Web Development'
        )
