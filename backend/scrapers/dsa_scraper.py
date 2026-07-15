from scrapers.universal_scraper import UniversalScraper

class DSAScraper(UniversalScraper):
    def __init__(self, job_id):
        super().__init__(
            job_id=job_id,
            domain_slug='data-structures-algorithms',
            category_name='Data Structures & Algorithms'
        )
