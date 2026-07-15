import threading
from django.utils import timezone
from scraper.models import ScrapeJob
from scrapers.ml_scraper import MLScraper
from scrapers.python_scraper import PythonScraper
from scrapers.java_scraper import JavaScraper
from scrapers.dsa_scraper import DSAScraper
from scrapers.webdev_scraper import WebDevelopmentScraper

# Mapping from domain/category slug to Scraper classes
SCRAPER_MAP = {
    'machine-learning': (MLScraper, 'Wikipedia - Machine Learning'),
    'deep-learning': (MLScraper, 'Wikipedia - Deep Learning'),
    'python': (PythonScraper, 'Wikipedia - Python Programming'),
    'java': (JavaScraper, 'Wikipedia - Java Programming'),
    'data-structures-algorithms': (DSAScraper, 'Wikipedia - Data Structures'),
    'web-development': (WebDevelopmentScraper, 'Wikipedia - Web Development'),
}

def run_scraper_thread(job_id, domain_slug):
    try:
        job = ScrapeJob.objects.get(id=job_id)
        job.status = 'Running'
        job.save()

        scraper_info = SCRAPER_MAP.get(domain_slug)
        if not scraper_info:
            from scrapers.universal_scraper import UniversalScraper
            cat_name = job.domain_name or (domain_slug.replace('-', ' ').upper() if len(domain_slug) <= 4 else domain_slug.replace('-', ' ').title())
            scraper = UniversalScraper(
                job_id=job.id,
                domain_slug=domain_slug,
                category_name=cat_name
            )
        else:
            scraper_class, web_name = scraper_info
            scraper = scraper_class(job_id=job_id)

        scraper.run()
        
        job.refresh_from_db()
        job.status = 'Completed'
        job.save()

    except Exception as e:
        import traceback
        err_msg = traceback.format_exc()
        try:
            job = ScrapeJob.objects.get(id=job_id)
            job.status = 'Failed'
            if job.log_messages:
                job.log_messages += f"\n\n[FATAL ERROR] {err_msg}"
            else:
                job.log_messages = f"[FATAL ERROR] {err_msg}"
            job.save()
        except:
            pass

def trigger_scraping_job(domain_slug, category_name):
    website_name = SCRAPER_MAP.get(domain_slug, (None, f"Wikipedia - {category_name}"))[1]
    
    job = ScrapeJob.objects.create(
        domain_name=category_name,
        website_name=website_name,
        status='Pending'
    )
    
    thread = threading.Thread(target=run_scraper_thread, args=(job.id, domain_slug))
    thread.daemon = True
    thread.start()
    
    return job
