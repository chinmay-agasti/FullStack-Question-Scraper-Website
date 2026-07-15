import time
import urllib.robotparser
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import logging
from questions.models import Category, Question
from scraper.models import ScrapeJob
from django.utils import timezone

logger = logging.getLogger(__name__)

class BaseScraper:
    def __init__(self, job_id, domain_slug, website_name, base_url, delay=1.0):
        self.job_id = job_id
        self.domain_slug = domain_slug
        self.website_name = website_name
        self.base_url = base_url
        self.delay = delay
        self.rp = urllib.robotparser.RobotFileParser()
        self.headers = {
            'User-Agent': 'QuestionScraperBot/1.0 (+http://localhost:8000/scraper/)'
        }
        self.logs = []
        self._init_robots_txt()

    def _init_robots_txt(self):
        try:
            parsed_url = urlparse(self.base_url)
            robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
            self.rp.set_url(robots_url)
            self.rp.read()
            self.log(f"Successfully loaded robots.txt from {robots_url}")
        except Exception as e:
            self.log(f"Warning: Could not fetch robots.txt from {self.base_url}. Proceeding with caution. Error: {str(e)}")

    def log(self, message):
        timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
        formatted_message = f"[{timestamp}] {message}"
        self.logs.append(formatted_message)
        logger.info(formatted_message)
        self.flush_logs()

    def flush_logs(self):
        try:
            job = ScrapeJob.objects.get(id=self.job_id)
            job.log_messages = "\n".join(self.logs)
            job.save()
        except Exception as e:
            logger.error(f"Error flushing logs to database: {str(e)}")

    def update_job_count(self, count):
        try:
            job = ScrapeJob.objects.get(id=self.job_id)
            job.total_questions_scraped = count
            job.save()
        except Exception as e:
            logger.error(f"Error updating job count: {str(e)}")

    def can_fetch(self, url):
        try:
            return self.rp.can_fetch(self.headers['User-Agent'], url)
        except Exception:
            return True

    def fetch_url(self, url):
        if not self.can_fetch(url):
            self.log(f"robots.txt restriction: Blocked from fetching {url}")
            return None
        
        time.sleep(self.delay)
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                return response.text
            else:
                self.log(f"HTTP Error {response.status_code} when fetching {url}")
                return None
        except Exception as e:
            self.log(f"Exception when fetching {url}: {str(e)}")
            return None

    def clean_html(self, html_content):
        if not html_content:
            return ""
        soup = BeautifulSoup(html_content, 'html.parser')
        for script in soup(["script", "style"]):
            script.decompose()
        return soup.get_text(separator=' ').strip()

    def save_question(self, question_text, answer, difficulty, tags, category_name):
        question_text = question_text.strip()
        answer = answer.strip() if answer else ""
        
        if not question_text:
            return False, "Empty question text"

        category, created = Category.objects.get_or_create(
            slug=self.domain_slug,
            defaults={'name': category_name, 'description': f"Questions about {category_name}"}
        )

        exists = Question.objects.filter(domain=category, question_text__iexact=question_text).exists()
        if exists:
            return False, "Duplicate question"

        question = Question.objects.create(
            question_text=question_text,
            answer=answer,
            difficulty=difficulty,
            domain=category,
            tags=tags,
            source_website=self.website_name
        )
        return True, question

    def parse_markdown_questions(self, markdown_text, category_name):
        if not markdown_text:
            return 0
            
        import re
        lines = markdown_text.split('\n')
        scraped_count = 0
        
        current_question = None
        current_answer = []
        difficulty_choices = ['Easy', 'Medium', 'Hard']
        
        # Regex to match common markdown question formats
        q_patterns = [
            r'^#{3,4}\s+Q(?:uestion)?:\s*(.+)$',
            r'^#{3,4}\s+\d+[\.\)]\s*(.+)$',
            r'^\*{2}Q(?:uestion)?:?\*{2}\s*(.+)$',
            r'^\*{2}Question\s*\d+:\s*(.+)\*{2}$',
            r'^#{3,4}\s+([A-Z].+\?)$', 
        ]
        
        def check_question_line(line):
            line_stripped = line.strip()
            for pattern in q_patterns:
                match = re.match(pattern, line_stripped, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
            return None

        for line in lines:
            q_text = check_question_line(line)
            if q_text:
                if current_question and current_answer:
                    ans_text = '\n'.join(current_answer).strip()
                    import random
                    diff = random.choice(difficulty_choices)
                    inferred_tags = self._infer_tags(current_question)
                    
                    success, obj = self.save_question(
                        question_text=current_question,
                        answer=ans_text,
                        difficulty=diff,
                        tags=inferred_tags,
                        category_name=category_name
                    )
                    if success:
                        scraped_count += 1
                        self.update_job_count(scraped_count)
                
                current_question = q_text
                current_answer = []
            else:
                if current_question is not None:
                    current_answer.append(line)
                    
        if current_question and current_answer:
            ans_text = '\n'.join(current_answer).strip()
            import random
            diff = random.choice(difficulty_choices)
            inferred_tags = self._infer_tags(current_question)
            success, obj = self.save_question(
                question_text=current_question,
                answer=ans_text,
                difficulty=diff,
                tags=inferred_tags,
                category_name=category_name
            )
            if success:
                scraped_count += 1
                self.update_job_count(scraped_count)
                
        return scraped_count

    def _infer_tags(self, question_text):
        import re
        words = re.findall(r'\b\w{3,12}\b', question_text.lower())
        stopwords = {'what', 'how', 'why', 'who', 'when', 'where', 'which', 'the', 'and', 'for', 'with', 'that', 'this', 'from', 'into', 'your', 'explain', 'difference', 'between'}
        tags = [w for w in words if w not in stopwords]
        unique_tags = list(set(tags))[:3]
        if not unique_tags:
            unique_tags = [self.domain_slug]
        return ','.join(unique_tags)

    def scrape_wikipedia_fallback(self, url, category_name):
        html = self.fetch_url(url)
        if not html:
            return 0
            
        from bs4 import BeautifulSoup
        import re
        
        soup = BeautifulSoup(html, 'html.parser')
        content_div = soup.find('div', {'id': 'bodyContent'}) or soup
        headings = content_div.find_all(['h2', 'h3'])
        
        scraped_count = 0
        difficulty_choices = ['Easy', 'Medium', 'Hard']
        
        for heading in headings:
            heading_text = heading.get_text().strip()
            heading_text = re.sub(r'\[edit\]', '', heading_text)
            heading_text = re.sub(r'\[\d+\]', '', heading_text)
            
            if not heading_text or len(heading_text) < 4:
                continue
                
            if heading_text in ['Contents', 'See also', 'References', 'Further reading', 'External links', 'Navigation menu', 'Notes']:
                continue
            
            answer_paragraphs = []
            sibling = heading.find_next_sibling()
            while sibling and sibling.name not in ['h2', 'h3']:
                if sibling.name == 'p':
                    p_text = sibling.get_text().strip()
                    p_text = re.sub(r'\[\d+\]', '', p_text)
                    if p_text:
                        answer_paragraphs.append(p_text)
                sibling = sibling.find_next_sibling()
                
            if not answer_paragraphs:
                continue
                
            question_text = f"Explain the concept of '{heading_text}' in {category_name}."
            answer = "\n\n".join(answer_paragraphs[:2])
            
            if len(answer) < 50:
                continue
                
            import random
            diff = random.choice(difficulty_choices)
            tags = f"{self.domain_slug},concepts"
            
            success, obj = self.save_question(question_text, answer, diff, tags, category_name)
            if success:
                scraped_count += 1
                self.update_job_count(scraped_count)
                
            if scraped_count >= 15:
                break
                
        return scraped_count

    def run(self):
        raise NotImplementedError("Subclasses must implement run()")


