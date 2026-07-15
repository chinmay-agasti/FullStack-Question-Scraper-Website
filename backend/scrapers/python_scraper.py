from scrapers.universal_scraper import UniversalScraper

class PythonScraper(UniversalScraper):
    def __init__(self, job_id):
        super().__init__(
            job_id=job_id,
            domain_slug='python',
            category_name='Python'
        )
