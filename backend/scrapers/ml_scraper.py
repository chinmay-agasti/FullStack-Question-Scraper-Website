from scrapers.universal_scraper import UniversalScraper

class MLScraper(UniversalScraper):
    def __init__(self, job_id):
        super().__init__(
            job_id=job_id,
            domain_slug='machine-learning',
            category_name='Machine Learning'
        )
