import re
import time
import random
import asyncio
import logging
import os

# Allow database operations in async context for background threads
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"

import requests
import cloudscraper
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class UniversalScraper(BaseScraper):

    def __init__(self, job_id, domain_slug, category_name=None):

        category_name = (
            category_name
            or domain_slug.replace("-", " ").title()
        )

        super().__init__(
            job_id=job_id,
            domain_slug=domain_slug,
            website_name=f"Universal Scraper - {category_name}",
            base_url=""
        )

        self.category_name = category_name
        self.max_questions = 100
        self.saved_questions = set()

        self.scraper = cloudscraper.create_scraper()

        self.sources_map = self.build_sources()

    # ======================================
    # DOMAIN SOURCES
    # ======================================

    def build_sources(self):

        return {

            "python": {
                "github": [
                    "https://raw.githubusercontent.com/learning-zone/python-interview-questions/master/README.md"
                ],
                "geeksforgeeks": [
                    "https://www.geeksforgeeks.org/python-interview-questions/"
                ],
                "interviewbit": [
                    "https://www.interviewbit.com/python-interview-questions/"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Python_(programming_language)"
                ]
            },

            "machine-learning": {
                "github": [
                    "https://raw.githubusercontent.com/khangich/machine-learning-interview/master/README.md"
                ],
                "geeksforgeeks": [
                    "https://www.geeksforgeeks.org/machine-learning-interview-questions/"
                ],
                "interviewbit": [
                    "https://www.interviewbit.com/machine-learning-interview-questions/"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Machine_learning"
                ]
            },

            "deep-learning": {
                "github": [
                    "https://raw.githubusercontent.com/yanshengjia/ml-road/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Deep_learning"
                ]
            },

            "java": {
                "github": [
                    "https://raw.githubusercontent.com/nomemory/java-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Java_(programming_language)"
                ]
            },

            "data-structures-algorithms": {
                "github": [
                    "https://raw.githubusercontent.com/jwasham/coding-interview-university/main/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Data_structure"
                ]
            },

            "web-development": {
                "github": [
                    "https://raw.githubusercontent.com/DopplerHQ/awesome-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Web_development"
                ]
            },

            "database": {
                "github": [
                    "https://raw.githubusercontent.com/DopplerHQ/awesome-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Database"
                ]
            },

            "sql": {
                "github": [
                    "https://raw.githubusercontent.com/learning-zone/sql-interview-questions/master/README.md"
                ],
                "geeksforgeeks": [
                    "https://www.geeksforgeeks.org/sql-interview-questions/"
                ],
                "interviewbit": [
                    "https://www.interviewbit.com/sql-interview-questions/"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/SQL"
                ]
            },

            "javascript": {
                "github": [
                    "https://raw.githubusercontent.com/sudheerj/javascript-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/JavaScript"
                ]
            },

            "react": {
                "github": [
                    "https://raw.githubusercontent.com/sudheerj/reactjs-interview-questions/master/README.md"
                ],
                "geeksforgeeks": [
                    "https://www.geeksforgeeks.org/react-interview-questions/"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/React_(software)"
                ]
            },

            "system-design": {
                "github": [
                    "https://raw.githubusercontent.com/donnemartin/system-design-primer/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Systems_design"
                ]
            },

            "computer-networks": {
                "github": [
                    "https://raw.githubusercontent.com/DopplerHQ/awesome-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Computer_network"
                ]
            },

            "operating-system": {
                "github": [
                    "https://raw.githubusercontent.com/tuhdo/os-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Operating_system"
                ]
            },

            "dbms": {
                "github": [
                    "https://raw.githubusercontent.com/DopplerHQ/awesome-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Database_management_system"
                ]
            },

            "oops": {
                "github": [
                    "https://raw.githubusercontent.com/DopplerHQ/awesome-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Object-oriented_programming"
                ]
            },

            "aptitude": {
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Aptitude"
                ]
            },

            "cloud-computing": {
                "github": [
                    "https://raw.githubusercontent.com/DopplerHQ/awesome-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Cloud_computing"
                ]
            },

            "devops": {
                "github": [
                    "https://raw.githubusercontent.com/bregman-arie/devops-exercises/master/README.md"
                ],
                "geeksforgeeks": [
                    "https://www.geeksforgeeks.org/devops-interview-questions/"
                ],
                "interviewbit": [
                    "https://www.interviewbit.com/devops-interview-questions/"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/DevOps"
                ]
            },

            "cyber-security": {
                "github": [
                    "https://raw.githubusercontent.com/onurakpolat/awesome-cybersecurity-blue-team/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Computer_security"
                ]
            },

            "ai": {
                "github": [
                    "https://raw.githubusercontent.com/DopplerHQ/awesome-interview-questions/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Artificial_intelligence"
                ]
            },

            "nlp": {
                "github": [
                    "https://raw.githubusercontent.com/yanshengjia/ml-road/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Natural_language_processing"
                ]
            },

            "data-science": {
                "github": [
                    "https://raw.githubusercontent.com/khangich/machine-learning-interview/master/README.md"
                ],
                "wikipedia": [
                    "https://en.wikipedia.org/wiki/Data_science"
                ]
            }
        }


    # ======================================
    # USER AGENT
    # ======================================

    def get_headers(self):

        agents = [
            (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            ),
        ]

        return {
            "User-Agent": random.choice(agents),
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://www.google.com/"
        }

    # ======================================
    # FETCH URL
    # ======================================

    async def fetch_playwright(self, url):

        try:

            async with async_playwright() as p:

                # Launch Chromium with anti-bot evasion arguments
                browser = (
                    await p.chromium.launch(
                        headless=True,
                        args=[
                            "--disable-blink-features=AutomationControlled",
                            "--no-sandbox",
                            "--disable-setuid-sandbox"
                        ]
                    )
                )

                # Set custom user agent, window size, and language locale
                context = await browser.new_context(
                    user_agent=random.choice([
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0"
                    ]),
                    locale="en-US",
                    viewport={"width": 1280, "height": 720}
                )

                page = await context.new_page()

                # Bypass navigator.webdriver detection
                await page.add_init_script(
                    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
                )

                await page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                await asyncio.sleep(random.uniform(1, 2))

                await page.mouse.wheel(0, 1000)

                await asyncio.sleep(random.uniform(0.5, 1))

                html = await page.content()

                await browser.close()

                return html

        except Exception as e:

            self.log(
                f"Playwright failed: {str(e)}"
            )

            return None

    def fetch_requests(self, url):

        try:

            time.sleep(
                random.uniform(2, 4)
            )

            response = self.scraper.get(
                url,
                headers=self.get_headers(),
                timeout=20
            )

            if response.status_code == 200:
                return response.text

            self.log(
                f"Blocked ({response.status_code}) "
                f"using Playwright fallback..."
            )

            return None

        except Exception as e:

            self.log(
                f"Request failed: {str(e)}"
            )

            return None

    async def fetch_url(self, url):

        html = self.fetch_requests(url)

        if html:
            return html

        return await self.fetch_playwright(
            url
        )

    # ======================================
    # QUESTION VALIDATION
    # ======================================

    def is_valid_question(self, text):

        if not text:
            return False

        text = text.strip()

        if len(text) < 12:
            return False

        if len(text) > 250:
            return False

        starters = [
            "what",
            "how",
            "why",
            "define",
            "explain",
            "difference",
            "compare"
        ]

        lower = text.lower()

        if text.endswith("?"):
            return True

        return any(
            lower.startswith(s)
            for s in starters
        )

    # ======================================
    # ANSWER EXTRACTION
    # ======================================

    def extract_answer(self, element):

        parts = []

        sibling = element.find_next_sibling()

        count = 0

        while sibling and count < 4:

            if sibling.name in [
                "h1", "h2", "h3", "h4"
            ]:
                break

            text = sibling.get_text(
                " ",
                strip=True
            )

            if len(text) > 30:
                parts.append(text)
                count += 1

            sibling = (
                sibling.find_next_sibling()
            )

        return "\n\n".join(parts)

    # ======================================
    # HTML EXTRACTION
    # ======================================

    def extract_questions(
        self,
        soup,
        source_name
    ):

        count = 0

        elements = soup.find_all([
            "h1",
            "h2",
            "h3",
            "strong",
            "li",
            "p"
        ])

        for element in elements:

            if count >= self.max_questions:
                break

            text = element.get_text(
                " ",
                strip=True
            )

            text = re.sub(
                r"^\d+\.",
                "",
                text
            ).strip()

            if (
                not self.is_valid_question(
                    text
                )
            ):
                continue

            if text in self.saved_questions:
                continue

            answer = self.extract_answer(
                element
            )

            if len(answer) < 20:
                continue

            difficulty = random.choice([
                "Easy",
                "Medium",
                "Hard"
            ])

            tags = (
                self._infer_tags(text)
            )

            success, _ = (
                self.save_question(
                    question_text=text,
                    answer=answer,
                    difficulty=difficulty,
                    tags=tags,
                    category_name=
                    self.category_name
                )
            )

            if success:

                count += 1

                self.saved_questions.add(
                    text
                )

                self.update_job_count(
                    count
                )

                self.log(
                    f"Saved: {text[:60]}"
                )

        return count

    # ======================================
    # PROCESS URL
    # ======================================

    async def process_url(
        self,
        url,
        source_name
    ):

        html = await self.fetch_url(
            url
        )

        if not html:
            return 0

        # GitHub markdown
        if (
            "raw.githubusercontent.com"
            in url
        ):

            return (
                self.parse_markdown_questions(
                    html,
                    self.category_name
                )
            )

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        return self.extract_questions(
            soup,
            source_name
        )

    # ======================================
    # ASYNC WIKIPEDIA OVERRIDE
    # ======================================

    async def scrape_wikipedia_fallback(self, url, category_name):
        html = await self.fetch_url(url)
        if not html:
            return 0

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

            diff = random.choice(difficulty_choices)
            tags = f"{self.domain_slug},concepts"

            success, obj = self.save_question(question_text, answer, diff, tags, category_name)
            if success:
                scraped_count += 1
                self.update_job_count(scraped_count)

            if scraped_count >= 15:
                break

        return scraped_count

    # ======================================
    # LOCAL BACKUP DATASET
    # ======================================

    def get_local_fallback_questions(self, slug):
        questions_map = {
            "python": [
                {
                    "text": "What is the difference between list and tuple in Python?",
                    "answer": "Lists are mutable, meaning their elements can be modified, added, or removed. They are defined using square brackets `[]`.\nTuples are immutable, meaning they cannot be modified after creation. They are defined using parentheses `()` and are generally faster and safer for read-only data.",
                    "diff": "Easy",
                    "tags": "python,basics,data-structures"
                },
                {
                    "text": "Explain Python generators and the yield keyword.",
                    "answer": "Generators are functions that return an iterator using the `yield` keyword. Unlike regular functions that return a value and terminate, generators pause execution and yield values one at a time, preserving state. This makes them highly memory-efficient for processing large datasets.",
                    "diff": "Medium",
                    "tags": "python,generators,memory"
                },
                {
                    "text": "What are decorators in Python and how do they work?",
                    "answer": "Decorators are a design pattern in Python that allows you to modify the behavior of a function or class without changing its source code. They are represented by the `@decorator_name` syntax and are essentially higher-order functions that take a function as an argument and return a modified wrapper function.",
                    "diff": "Medium",
                    "tags": "python,decorators,oop"
                },
                {
                    "text": "How does memory management work in Python?",
                    "answer": "Python uses automatic memory management consisting of a private heap space where all objects are stored. It manages this space using:\n1. Reference Counting: Tracking references to objects; when zero, memory is freed.\n2. Garbage Collection: A cyclic garbage collector to detect and clean up reference cycles.",
                    "diff": "Hard",
                    "tags": "python,memory,garbage-collection"
                },
                {
                    "text": "What is the Global Interpreter Lock (GIL) in Python?",
                    "answer": "The GIL is a mutex that protects access to Python objects, preventing multiple threads from executing Python bytecodes at once. This lock is necessary because CPython's memory management is not thread-safe. As a result, CPython is limited to single-core execution for CPU-bound threads.",
                    "diff": "Hard",
                    "tags": "python,threads,concurrency"
                }
            ],
            "machine-learning": [
                {
                    "text": "What is the difference between supervised and unsupervised learning?",
                    "answer": "Supervised learning uses labeled training data (input-output pairs) to train algorithms to classify data or predict outcomes (e.g., regression, classification).\nUnsupervised learning processes unlabeled data to discover hidden patterns, groupings, or structures inherent in the data (e.g., clustering, dimensionality reduction).",
                    "diff": "Easy",
                    "tags": "ml,supervised,unsupervised"
                },
                {
                    "text": "What is overfitting and how can you prevent it?",
                    "answer": "Overfitting occurs when a machine learning model learns the training data too well, capturing noise and details that do not generalize to unseen data. It can be prevented by:\n1. Regularization (L1/L2 penalties)\n2. Cross-validation\n3. Pruning (for decision trees)\n4. Getting more training data\n5. Dropout (in neural networks)",
                    "diff": "Medium",
                    "tags": "ml,overfitting,regularization"
                },
                {
                    "text": "Explain the difference between L1 (Lasso) and L2 (Ridge) regularization.",
                    "answer": "L1 Regularization (Lasso) adds an absolute value penalty term to the loss function. It can shrink some coefficients to exactly zero, performing feature selection.\nL2 Regularization (Ridge) adds a squared magnitude penalty term. It shrinks coefficients asymptotically towards zero but never makes them exactly zero, retaining all features.",
                    "diff": "Medium",
                    "tags": "ml,regularization,math"
                },
                {
                    "text": "What is the ROC-AUC score and when should it be used?",
                    "answer": "ROC (Receiver Operating Characteristic) is a probability curve plotting True Positive Rate against False Positive Rate. AUC (Area Under the Curve) measures the entire two-dimensional area underneath the ROC curve. It measures how well a model distinguishes between classes. It is useful for evaluating binary classifiers, especially with imbalanced datasets.",
                    "diff": "Hard",
                    "tags": "ml,evaluation,metrics"
                },
                {
                    "text": "Explain the difference between bagging and boosting ensembles.",
                    "answer": "Bagging (Bootstrap Aggregating) trains multiple base models (like decision trees) in parallel on different bootstrap samples of the training data and averages their predictions (e.g., Random Forest). It reduces variance.\nBoosting trains models sequentially, where each new model focuses on correcting the errors made by previous models (e.g., XGBoost, AdaBoost). It reduces bias.",
                    "diff": "Hard",
                    "tags": "ml,ensemble,bagging,boosting"
                }
            ],
            "deep-learning": [
                {
                    "text": "What is a convolutional neural network (CNN) and how does it work?",
                    "answer": "A CNN is a class of deep neural networks most commonly applied to analyzing visual imagery. It uses convolutional layers to apply filters to inputs, extracting spatial hierarchies of features automatically. It also includes pooling layers to reduce spatial dimensions and fully connected layers for final classification.",
                    "diff": "Medium",
                    "tags": "dl,cnn,neural-network"
                },
                {
                    "text": "Explain backpropagation in deep neural networks.",
                    "answer": "Backpropagation is the primary algorithm used to train neural networks. It calculates the gradient of the loss function with respect to the network weights using the chain rule of calculus. These gradients are propagated backward from the output layer to the input layer to update weights via gradient descent.",
                    "diff": "Hard",
                    "tags": "dl,backpropagation,math"
                },
                {
                    "text": "What is the vanishing gradient problem and how can it be solved?",
                    "answer": "The vanishing gradient problem occurs during backpropagation when gradients shrink exponentially as they propagate backward through early layers, preventing weights from updating. Solutions include:\n1. Using activation functions like ReLU instead of Sigmoid/Tanh\n2. Batch normalization\n3. Proper weight initialization (e.g., He or Xavier)\n4. Residual connections (ResNets)",
                    "diff": "Hard",
                    "tags": "dl,gradients,optimization"
                },
                {
                    "text": "What are activation functions and why are they needed?",
                    "answer": "Activation functions determine the output of a neural network node given its inputs. They are critical because they introduce non-linearity into the network, allowing it to learn complex, non-linear relationships. Without activation functions, a multi-layer neural network would behave like a single-layer linear model.",
                    "diff": "Easy",
                    "tags": "dl,activation-functions,basics"
                },
                {
                    "text": "Explain the concept of attention and transformers in deep learning.",
                    "answer": "Attention mechanism allows a model to focus on specific parts of the input sequence when generating output, rather than treating the entire input equally. The Transformer architecture relies entirely on self-attention mechanisms, bypassing recurrence and convolutions, allowing massive parallelization and state-of-the-art results in NLP and vision tasks.",
                    "diff": "Hard",
                    "tags": "dl,transformers,attention"
                }
            ],
            "java": [
                {
                    "text": "Explain the OOP principles in Java.",
                    "answer": "Java implements four core Object-Oriented Programming principles:\n1. Abstraction: Hiding implementation details and showing only essential features (using interfaces/abstract classes).\n2. Encapsulation: Bundling state (variables) and behavior (methods) into a single unit and restricting direct access (using private variables and getters/setters).\n3. Inheritance: Reusing code by allowing a subclass to inherit fields and methods from a superclass.\n4. Polymorphism: Allowing objects to take multiple forms (method overloading and overriding).",
                    "diff": "Easy",
                    "tags": "java,oop,basics"
                },
                {
                    "text": "What is the difference between JDK, JRE, and JVM?",
                    "answer": "JVM (Java Virtual Machine) executes the Java bytecode on a target machine.\nJRE (Java Runtime Environment) contains the JVM and standard libraries required to run Java applications.\nJDK (Java Development Kit) is a full-featured software development kit containing the JRE, compiler (javac), debugger, and other development tools.",
                    "diff": "Easy",
                    "tags": "java,architecture,jvm"
                },
                {
                    "text": "What is the difference between HashMap and ConcurrentHashMap in Java?",
                    "answer": "HashMap is not synchronized and is not thread-safe. It allows one null key and multiple null values.\nConcurrentHashMap is thread-safe and designed for concurrent environments. It achieves thread safety by locking segments of the map (bucket level) instead of the entire map, allowing concurrent reads and writes without blocking.",
                    "diff": "Medium",
                    "tags": "java,collections,concurrency"
                },
                {
                    "text": "Explain Garbage Collection in Java and how it works.",
                    "answer": "Java Garbage Collection (GC) is an automatic memory management process that identifies and deletes unused objects on the heap, freeing up memory. It operates on a generational hypothesis: separating memory into Young Generation (Eden, survivor spaces) and Old/Tenured Generation. GC sweeps and compacts these regions based on object reachability.",
                    "diff": "Hard",
                    "tags": "java,garbage-collection,memory"
                },
                {
                    "text": "What is multithreading and how does Java support it?",
                    "answer": "Multithreading is the capability of executing multiple threads concurrently within a program. Java supports multithreading by:\n1. Extending the `Thread` class.\n2. Implementing the `Runnable` interface.\n3. Using the modern `java.util.concurrent` package (ExecutorService, Callable, Futures) which manages thread pools efficiently.",
                    "diff": "Medium",
                    "tags": "java,multithreading,threads"
                }
            ],
            "data-structures-algorithms": [
                {
                    "text": "What is a Linked List and how does it differ from an Array?",
                    "answer": "An Array is a contiguous block of memory with fixed size, allowing $O(1)$ random access by index, but inserting/deleting elements takes $O(N)$ time.\nA Linked List consists of nodes where each node contains data and a pointer to the next node. It is dynamic in size and allows $O(1)$ insertions and deletions if the pointer is known, but accessing an element requires $O(N)$ sequential traversal.",
                    "diff": "Easy",
                    "tags": "dsa,arrays,linked-lists"
                },
                {
                    "text": "Explain Binary Search and its time complexity.",
                    "answer": "Binary Search is an efficient algorithm for finding an item from a sorted list of items. It works by repeatedly dividing in half the portion of the list that could contain the item, until you've narrowed down the possible locations to just one. The time complexity is $O(\\log N)$, which is significantly faster than linear search ($O(N)$).",
                    "diff": "Easy",
                    "tags": "dsa,algorithms,binary-search"
                },
                {
                    "text": "What is Dynamic Programming and when should it be used?",
                    "answer": "Dynamic Programming (DP) is an algorithmic technique for solving optimization problems by breaking them down into simpler subproblems and utilizing the fact that the optimal solution to the overall problem depends upon the optimal solutions to its subproblems. It uses memoization (top-down) or tabulation (bottom-up) to store results of subproblems, preventing redundant computations.",
                    "diff": "Medium",
                    "tags": "dsa,algorithms,dynamic-programming"
                },
                {
                    "text": "Explain the difference between Breadth-First Search (BFS) and Depth-First Search (DFS) in Graphs.",
                    "answer": "BFS explores the graph level-by-level, visiting all neighbor nodes at the current depth before moving to nodes at the next depth level. It uses a Queue and is ideal for finding the shortest path in unweighted graphs.\nDFS explores as deep as possible along each branch before backtracking. It uses a Stack (or recursion) and is useful for detecting cycles, topological sorting, and pathfinding.",
                    "diff": "Medium",
                    "tags": "dsa,graphs,bfs,dfs"
                },
                {
                    "text": "What is a Hash Map and how are collisions resolved?",
                    "answer": "A Hash Map is a data structure that maps keys to values using a hashing function to compute bucket indices. Collisions occur when two different keys map to the same bucket index. They are resolved using:\n1. Chaining (Linked Lists or Trees inside the bucket)\n2. Open Addressing (finding another open slot using linear probing, quadratic probing, or double hashing).",
                    "diff": "Medium",
                    "tags": "dsa,hashmap,collisions"
                }
            ],
            "web-development": [
                {
                    "text": "Explain the difference between Client-Side Rendering (CSR) and Server-Side Rendering (SSR).",
                    "answer": "CSR downloads a minimal HTML file and lets the browser run JavaScript to fetch data and construct the page. It provides fast page transitions but slow initial load and poorer SEO.\nSSR renders the full HTML on the server for each request, delivering complete pages to the client. It offers fast initial load and excellent SEO, but increases server load and results in full-page refreshes on page navigation.",
                    "diff": "Medium",
                    "tags": "webdev,csr,ssr,architecture"
                },
                {
                    "text": "What is the difference between localStorage, sessionStorage, and cookies?",
                    "answer": "localStorage: Stores data with no expiration date, persisted even when the browser is closed. Capacity is ~5-10MB.\nsessionStorage: Stores data for the duration of the page session (deleted when tab/browser is closed). Capacity is ~5MB.\ncookies: Stores small amounts of data (~4KB) that are sent back to the server with every HTTP request. They can have expiration times and security attributes like HttpOnly.",
                    "diff": "Easy",
                    "tags": "webdev,storage,cookies"
                },
                {
                    "text": "What is CORS (Cross-Origin Resource Sharing) and how does it work?",
                    "answer": "CORS is a browser security mechanism that restricts web pages from making requests to a domain different from the one that served the web page. It works by having the browser send a preflight OPTIONS request to check if the target server permits the origin. The server responds with headers like `Access-Control-Allow-Origin` to allow or deny access.",
                    "diff": "Medium",
                    "tags": "webdev,cors,security"
                },
                {
                    "text": "What are WebSockets and how do they differ from HTTP?",
                    "answer": "HTTP is a unidirectional protocol where the client requests and the server responds. Each interaction requires a new request/connection lifecycle.\nWebSockets provide a persistent, full-duplex, bidirectional communication channel over a single TCP connection, enabling real-time data push/exchange between server and client without request overhead.",
                    "diff": "Medium",
                    "tags": "webdev,websockets,protocols"
                },
                {
                    "text": "Explain the box model in CSS.",
                    "answer": "The CSS box model is a container that wraps every HTML element. It consists of four boundaries:\n1. Content: The actual text or image.\n2. Padding: Transparent area clearing space around the content, inside the border.\n3. Border: The line that goes around the padding and content.\n4. Margin: Transparent area clearing space outside the border, separating the element from neighbors.",
                    "diff": "Easy",
                    "tags": "webdev,css,box-model"
                }
            ],
            "database": [
                {
                    "text": "What is Database Normalization and why is it used?",
                    "answer": "Normalization is the process of structuring a relational database in accordance with a series of normal forms (1NF, 2NF, 3NF, BCNF) to reduce data redundancy and improve data integrity. It splits large tables into smaller related tables and defines relationships between them to prevent insertion, update, and deletion anomalies.",
                    "diff": "Easy",
                    "tags": "database,normalization,sql"
                },
                {
                    "text": "Explain the ACID properties of a database transaction.",
                    "answer": "ACID properties ensure reliable database transactions:\n1. Atomicity: All operations in a transaction succeed or all fail (all-or-nothing).\n2. Consistency: A transaction must transition the database from one valid state to another, maintaining constraints.\n3. Isolation: Transactions execute independently without interfering with each other.\n4. Durability: Once a transaction commits, its changes are permanently recorded in the database, even during a system crash.",
                    "diff": "Medium",
                    "tags": "database,transactions,acid"
                },
                {
                    "text": "What is the difference between SQL (Relational) and NoSQL (Non-Relational) databases?",
                    "answer": "SQL databases are table-based with predefined, rigid schemas and support complex JOINs and ACID transactions. They scale vertically (e.g., PostgreSQL, MySQL).\nNoSQL databases are document-based, key-value, column-family, or graph-based with dynamic schemas. They are optimized for horizontal scaling, high write volumes, and unstructured data (e.g., MongoDB, Cassandra).",
                    "diff": "Easy",
                    "tags": "database,sql,nosql"
                },
                {
                    "text": "What is database indexing and how does it improve query performance?",
                    "answer": "An index is a data structure (typically a B-Tree or B+Tree) that stores pointer references to rows in a table. It allows the database engine to locate records quickly without performing a full table scan. While indexing dramatically speeds up read queries, it slightly slows down write operations (INSERT/UPDATE/DELETE) because the index must also be updated.",
                    "diff": "Medium",
                    "tags": "database,indexing,performance"
                },
                {
                    "text": "Explain the CAP Theorem in distributed databases.",
                    "answer": "The CAP theorem states that a distributed data store can simultaneously provide at most two of the following three guarantees:\n1. Consistency (C): Every read receives the most recent write or an error.\n2. Availability (A): Every request receives a non-error response, without guarantee that it contains the most recent write.\n3. Partition Tolerance (P): The system continues to operate despite arbitrary message loss or system failure. In a real-world network partition, you must choose either Consistency (CP) or Availability (AP).",
                    "diff": "Hard",
                    "tags": "database,distributed,cap"
                }
            ],
            "sql": [
                {
                    "text": "What is the difference between INNER JOIN, LEFT JOIN, RIGHT JOIN, and FULL JOIN?",
                    "answer": "INNER JOIN: Returns records that have matching values in both tables.\nLEFT JOIN: Returns all records from the left table and matched records from the right table; unmatched right records are NULL.\nRIGHT JOIN: Returns all records from the right table and matched records from the left table; unmatched left records are NULL.\nFULL JOIN: Returns all records when there is a match in either left or right table.",
                    "diff": "Easy",
                    "tags": "sql,joins,queries"
                },
                {
                    "text": "Explain the difference between WHERE and HAVING clauses in SQL.",
                    "answer": "WHERE: Filters records before any groupings are applied. It operates on individual row values and cannot be used with aggregate functions (like SUM, COUNT).\nHAVING: Filters groups after the GROUP BY clause is applied. It is used specifically to filter groups based on aggregate conditions (e.g., `HAVING COUNT(*) > 5`).",
                    "diff": "Easy",
                    "tags": "sql,filtering,groups"
                },
                {
                    "text": "What is a subquery and what is the difference between correlated and uncorrelated subqueries?",
                    "answer": "A subquery is a query nested inside another SQL statement. An uncorrelated subquery evaluates independently of the outer query, executes once, and passes its result to the outer query. A correlated subquery references columns from the outer query, executing repeatedly (once for each candidate row processed by the outer query).",
                    "diff": "Medium",
                    "tags": "sql,subquery,performance"
                },
                {
                    "text": "What are window functions in SQL and how do they work?",
                    "answer": "Window functions perform calculations across a set of table rows that are related to the current row, similar to aggregates but without collapsing rows. They use the `OVER` clause followed by `PARTITION BY` and `ORDER BY`. Examples include `ROW_NUMBER()`, `RANK()`, `LEAD()`, and `LAG()`.",
                    "diff": "Medium",
                    "tags": "sql,window-functions,analytics"
                },
                {
                    "text": "How do you optimize a slow-running SQL query?",
                    "answer": "SQL optimization techniques include:\n1. Creating appropriate indexes on columns used in WHERE, JOIN, and ORDER BY clauses.\n2. Avoiding `SELECT *` and retrieving only required columns.\n3. Rewriting subqueries as JOINs where possible.\n4. Analyzing the execution plan (`EXPLAIN`) to spot bottleneck areas (like table scans).\n5. Normalizing or denormalizing tables based on workloads.",
                    "diff": "Hard",
                    "tags": "sql,optimization,indexing"
                }
            ],
            "javascript": [
                {
                    "text": "Explain closures in JavaScript.",
                    "answer": "A closure is the combination of a function bundled together with references to its surrounding state (the lexical environment). In other words, a closure gives an inner function access to the outer function's scope even after the outer function has returned. It is useful for data encapsulation and creating private variables.",
                    "diff": "Medium",
                    "tags": "javascript,closures,scope"
                },
                {
                    "text": "What is the event loop in JavaScript?",
                    "answer": "JavaScript is single-threaded and non-blocking. The Event Loop is the mechanism that manages execution, events, message queue, and sub-tasks. It monitors the Call Stack and the Callback/Microtask Queue. If the Call Stack is empty, it pushes the first task from the queue onto the Call Stack for execution, allowing asynchronous callbacks (like Promises, timers) to run.",
                    "diff": "Hard",
                    "tags": "javascript,event-loop,async"
                },
                {
                    "text": "What is the difference between let, const, and var in JavaScript?",
                    "answer": "var: Function-scoped, can be redeclared and updated, and is hoisted to the top of its scope initialized with `undefined`.\nlet: Block-scoped, cannot be redeclared in the same block, can be updated, and is hoisted to the Temporal Dead Zone (no default value).\nconst: Block-scoped, cannot be redeclared or updated, and must be initialized during declaration.",
                    "diff": "Easy",
                    "tags": "javascript,syntax,variables"
                },
                {
                    "text": "Explain hoisting in JavaScript.",
                    "answer": "Hoisting is JS's default behavior of moving variable and function declarations to the top of their containing scope during compilation. Only declarations are hoisted, not assignments. Functions are fully hoisted and can be called before declaration, while `var` variables are hoisted as `undefined`, and `let`/`const` are placed in the Temporal Dead Zone.",
                    "diff": "Medium",
                    "tags": "javascript,hoisting,compilation"
                },
                {
                    "text": "What is the difference between double equals (==) and triple equals (===)?",
                    "answer": "Double equals (`==`) is a loose equality operator that performs type coercion (conversion) before comparing two values.\nTriple equals (`===`) is a strict equality operator that compares both the value and the type. It returns true only if both values and types are identical without coercion.",
                    "diff": "Easy",
                    "tags": "javascript,comparisons,basics"
                }
            ],
            "react": [
                {
                    "text": "What is the Virtual DOM and how does React use it?",
                    "answer": "The Virtual DOM is a lightweight, in-memory representation of the real DOM. When components render, React constructs a new Virtual DOM tree and compares it with the previous one (a process called 'diffing'). It calculates the minimal set of changes required to update the real DOM and applies them in a batch (reconciliation), optimizing rendering performance.",
                    "diff": "Medium",
                    "tags": "react,virtual-dom,rendering"
                },
                {
                    "text": "Explain React Hooks and lists the rules of Hooks.",
                    "answer": "Hooks are functions that let you use state and other React features (like lifecycle methods) in functional components without writing class components. Rules of Hooks:\n1. Only call Hooks at the top level (never inside loops, conditions, or nested functions).\n2. Only call Hooks from React function components or custom Hooks.",
                    "diff": "Easy",
                    "tags": "react,hooks,lifecycle"
                },
                {
                    "text": "What is the difference between props and state in React?",
                    "answer": "Props (properties) are read-only inputs passed from a parent component down to a child component. They are immutable from the child's perspective.\nState is local, private data managed within the component itself. State changes trigger re-rendering of the component and its children, allowing dynamic interactivity.",
                    "diff": "Easy",
                    "tags": "react,props,state"
                },
                {
                    "text": "Explain the useEffect Hook and its dependency array.",
                    "answer": "The `useEffect` Hook performs side effects (data fetching, subscriptions, manual DOM edits) in functional components. It takes a callback function and a dependency array:\n- No dependency array: runs on every render.\n- Empty array `[]`: runs once after the initial mount.\n- Array with values `[a, b]`: runs on mount and whenever any dependency value changes. Returning a function from the callback serves as a cleanup mechanism.",
                    "diff": "Medium",
                    "tags": "react,useEffect,hooks"
                },
                {
                    "text": "How do you optimize React application performance?",
                    "answer": "React performance optimization strategies include:\n1. Using `React.memo` to skip re-rendering components when props are unchanged.\n2. Utilizing `useMemo` and `useCallback` to cache expensive calculations and function references.\n3. Implementing code splitting and lazy loading (`React.lazy` and `Suspense`).\n4. Using key props correctly in lists so React can reconcile elements efficiently.",
                    "diff": "Hard",
                    "tags": "react,performance,optimization"
                }
            ],
            "system-design": [
                {
                    "text": "What is horizontal vs vertical scaling?",
                    "answer": "Vertical Scaling (Scale-up): Adding more power (CPU, RAM, SSD) to an existing single server. It is simple but has physical limits and introduces a single point of failure.\nHorizontal Scaling (Scale-out): Adding more servers to the resource pool. It requires a load balancer and distributed architectures, but provides higher availability and unlimited scaling capacity.",
                    "diff": "Easy",
                    "tags": "system-design,scaling,architecture"
                },
                {
                    "text": "What is a Load Balancer and what algorithms does it use?",
                    "answer": "A Load Balancer distributes incoming network traffic across a group of backend servers to prevent overload and ensure high availability. Common algorithms include:\n1. Round Robin: Sequential distribution.\n2. Least Connections: Selecting the server with the fewest active sessions.\n3. IP Hash: Computing server index based on client IP (for session persistence).",
                    "diff": "Medium",
                    "tags": "system-design,load-balancing,routing"
                },
                {
                    "text": "Explain database sharding vs replication.",
                    "answer": "Replication copies the same database onto multiple servers (master-slave or multi-master). It increases read throughput, provides backup, and improves availability.\nSharding splits a database horizontally, dividing rows of tables and storing them across multiple servers. It divides the write traffic and data footprint across nodes.",
                    "diff": "Hard",
                    "tags": "system-design,database,sharding,replication"
                },
                {
                    "text": "What is caching and how do you handle cache invalidation?",
                    "answer": "Caching is storing copy of frequently accessed data in temporary fast memory (like Redis) to accelerate read speeds. Cache invalidation strategies include:\n1. Cache-Aside: Application reads from cache; if miss, reads from DB and updates cache.\n2. Write-Through: Data is written to cache and DB simultaneously.\n3. Write-Behind (Write-Back): Data is written to cache immediately, and written to DB asynchronously.\n4. Time-to-Live (TTL): Auto-evicting cache entries after a set time.",
                    "diff": "Medium",
                    "tags": "system-design,caching,redis"
                },
                {
                    "text": "Explain microservices architecture vs monolithic architecture.",
                    "answer": "Monolithic architecture packs all software components, business logic, and database access into a single application codebase and process. It is easy to build but hard to scale and maintain.\nMicroservices architecture decomposes the application into small, independent, specialized services communicating via lightweight APIs (REST/gRPC). It allows modular deployments and scaling, but introduces network complexity and data consistency issues.",
                    "diff": "Medium",
                    "tags": "system-design,microservices,architecture"
                }
            ],
            "computer-networks": [
                {
                    "text": "Explain the 7 layers of the OSI model.",
                    "answer": "The OSI model layers are:\n1. Physical: Transmission of raw bits over physical mediums.\n2. Data Link: Error-free frame transfer (MAC addresses).\n3. Network: Routing data packets across networks (IP addresses).\n4. Transport: End-to-end connection and reliable delivery (TCP/UDP).\n5. Session: Managing communication sessions between applications.\n6. Presentation: Data translation, encryption, and compression.\n7. Application: High-level APIs and user network services (HTTP, DNS).",
                    "diff": "Medium",
                    "tags": "networks,osi-model,basics"
                },
                {
                    "text": "What is the difference between TCP and UDP?",
                    "answer": "TCP (Transmission Control Protocol) is connection-oriented, reliable, guarantees packet ordering, checks for errors, and provides flow control. It is slower due to handshake overhead (used in HTTP, SSH).\nUDP (User Datagram Protocol) is connectionless, unreliable, does not guarantee order or delivery, but is extremely fast and lightweight. It is used in streaming, gaming, and DNS.",
                    "diff": "Easy",
                    "tags": "networks,protocols,tcp,udp"
                },
                {
                    "text": "What happens when you enter a URL in a browser?",
                    "answer": "The process involves:\n1. DNS Lookup: Browser resolves the domain name to an IP address (checking cache, hosts file, and DNS servers).\n2. TCP Handshake: Browser initiates a 3-way handshake (SYN, SYN-ACK, ACK) with the server IP.\n3. TLS Handshake: Negotiating security certificates for HTTPS.\n4. HTTP Request: Browser sends GET request to server.\n5. Server Response: Server processes request and returns HTML/assets.\n6. Rendering: Browser parses HTML, constructs DOM, renders page.",
                    "diff": "Medium",
                    "tags": "networks,dns,http,handshake"
                },
                {
                    "text": "Explain the difference between HTTP and HTTPS.",
                    "answer": "HTTP (HyperText Transfer Protocol) transmits data as clear, unencrypted text over port 80. It is vulnerable to eavesdropping and tampering.\nHTTPS (HTTP Secure) encrypts communication using SSL/TLS protocols over port 443. It guarantees data encryption, data integrity, and server authentication using security certificates.",
                    "diff": "Easy",
                    "tags": "networks,http,https,security"
                },
                {
                    "text": "What is a Firewall and how does it protect networks?",
                    "answer": "A firewall is a network security device that monitors and filters incoming and outgoing network traffic based on an organization's previously established security rules. It acts as a barrier between a trusted internal network and untrusted external networks. Firewalls can be packet filtering (stateless), stateful inspection, or application-level (next-generation).",
                    "diff": "Medium",
                    "tags": "networks,firewall,security"
                }
            ],
            "operating-system": [
                {
                    "text": "What is the difference between a Process and a Thread?",
                    "answer": "A Process is an independent executing instance of a program with its own dedicated memory space (code, data, heap) allocated by the OS.\nA Thread is a lightweight execution unit inside a process. Multiple threads share the process's memory space and resources, but have their own program counter and stack, allowing faster context switching and shared-memory communication.",
                    "diff": "Easy",
                    "tags": "os,process,threads"
                },
                {
                    "text": "What is a Deadlock and what are the conditions for it to occur?",
                    "answer": "A Deadlock is a situation where two or more processes are blocked forever, each waiting for a resource held by the other. Four Coffman conditions must hold simultaneously for a deadlock to occur:\n1. Mutual Exclusion: At least one resource must be held in a non-shareable mode.\n2. Hold and Wait: A process must hold resources while waiting for others.\n3. No Preemption: Resources cannot be forcibly taken from a process.\n4. Circular Wait: A closed loop of processes waiting for each other exists.",
                    "diff": "Medium",
                    "tags": "os,deadlocks,concurrency"
                },
                {
                    "text": "Explain virtual memory and paging.",
                    "answer": "Virtual Memory is an OS memory management technique that makes the application believe it has a contiguous range of physical memory, even if it is fragmented or stored on secondary storage (hard drive). It divides memory into fixed-size blocks called 'pages', which are mapped to physical memory frames. If page is not in RAM, a 'page fault' occurs and OS swaps it in from disk.",
                    "diff": "Medium",
                    "tags": "os,memory,virtual-memory"
                },
                {
                    "text": "What is a context switch in operating systems?",
                    "answer": "Context switching is the process of storing the state (context) of a running process or thread so that it can be paused and another process can be resumed or started. The state includes CPU register values, program counter, and memory maps. Context switching is managed by the OS scheduler to support multitasking but incurs performance overhead.",
                    "diff": "Medium",
                    "tags": "os,scheduling,cpu"
                },
                {
                    "text": "Explain CPU scheduling algorithms.",
                    "answer": "CPU scheduling algorithms determine which process in the ready queue is allocated the CPU. Common algorithms include:\n1. First-Come First-Served (FCFS): Non-preemptive, executes in order of arrival.\n2. Shortest Job First (SJF): Selects process with shortest burst time.\n3. Round Robin (RR): Preemptive, allocates CPU for fixed time slice (quantum) sequentially.\n4. Priority Scheduling: Allocates based on assigned priority rankings.",
                    "diff": "Medium",
                    "tags": "os,cpu,scheduling"
                }
            ],
            "dbms": [
                {
                    "text": "What is the difference between DBMS and RDBMS?",
                    "answer": "DBMS (Database Management System) stores data as files and does not enforce relationships between data tables. It does not support complex joins or integrity constraints.\nRDBMS (Relational DBMS) stores data in tables with columns and rows, enforces primary/foreign key relationships, guarantees data integrity, and supports SQL queries and transactions.",
                    "diff": "Easy",
                    "tags": "dbms,rdbms,relational"
                },
                {
                    "text": "Explain primary keys, foreign keys, and unique keys.",
                    "answer": "Primary Key: Uniquely identifies each row in a table. It cannot contain null values, and there can be only one primary key per table.\nUnique Key: Enforces uniqueness on columns, but allows a single NULL value. There can be multiple unique keys.\nForeign Key: A column referencing the primary key of another table, enforcing referential integrity between tables.",
                    "diff": "Easy",
                    "tags": "dbms,keys,constraints"
                },
                {
                    "text": "What is the difference between a clustered and non-clustered index?",
                    "answer": "Clustered Index: Sorts and stores the physical data rows in the table based on the key values. There can be only one clustered index per table (typically the primary key).\nNon-Clustered Index: Has a structure separate from the data rows. It stores pointers (row addresses) referencing the physical data blocks. A table can have multiple non-clustered indexes.",
                    "diff": "Medium",
                    "tags": "dbms,indexing,performance"
                },
                {
                    "text": "What is a Database View and what are its benefits?",
                    "answer": "A View is a virtual table representing the result of a pre-defined SELECT query. It does not store physical data. Benefits include:\n1. Security: Restricting user access to specific columns/rows.\n2. Simplicity: Hiding complex joins and query logic.\n3. Consistency: Providing a stable interface even if underlying table structures change.",
                    "diff": "Easy",
                    "tags": "dbms,views,queries"
                },
                {
                    "text": "Explain transaction isolation levels.",
                    "answer": "Transaction isolation levels control the visibility of changes made by one transaction to others. SQL standard defines four levels (from low to high safety):\n1. Read Uncommitted: Allows dirty reads (reading uncommitted changes).\n2. Read Committed: Prevents dirty reads; allows non-repeatable reads.\n3. Repeatable Read: Prevents dirty and non-repeatable reads; allows phantom reads.\n4. Serializable: Full isolation, executing transactions sequentially. Prevents all anomalies.",
                    "diff": "Hard",
                    "tags": "dbms,transactions,isolation"
                }
            ],
            "oops": [
                {
                    "text": "Explain encapsulation and how it is achieved in OOP.",
                    "answer": "Encapsulation is the OOP concept of wrapping data (variables) and code (methods) together as a single unit, and hiding internal implementation details. It is achieved by declaring class variables as `private` and exposing public getter and setter methods to access and modify them under controlled validation conditions.",
                    "diff": "Easy",
                    "tags": "oop,encapsulation,basics"
                },
                {
                    "text": "What is the difference between method overloading and method overriding?",
                    "answer": "Method Overloading (Compile-time polymorphism): Defining multiple methods in the same class with the same name but different signatures (different parameters). Determined at compile time.\nMethod Overriding (Runtime polymorphism): Redefining a parent class method in a subclass with the identical signature. Determined at runtime based on the actual object instance.",
                    "diff": "Easy",
                    "tags": "oop,polymorphism,methods"
                },
                {
                    "text": "What is the difference between an Abstract Class and an Interface?",
                    "answer": "Abstract Class: Can contain both abstract (without body) and concrete methods. It supports state (member variables) and single inheritance. Used for closely related classes.\nInterface: Traditionally contains only abstract methods (though Java 8 allows default/static methods). It cannot store state (no instance fields) and supports multiple inheritance. Used to define contracts/capabilities.",
                    "diff": "Medium",
                    "tags": "oop,abstract,interfaces"
                },
                {
                    "text": "What is a constructor and what are its types?",
                    "answer": "A constructor is a special block of code used to initialize a newly created object. It has the same name as the class and no return type. Types of constructors include:\n1. Default Constructor: Parameterless constructor automatically created by compiler if none is defined.\n2. Parameterized Constructor: Defined with arguments to initialize variables with specific values.",
                    "diff": "Easy",
                    "tags": "oop,constructors,basics"
                },
                {
                    "text": "What is the difference between composition and inheritance?",
                    "answer": "Inheritance represents an 'is-a' relationship where a subclass extends a parent class, gaining its properties (tight coupling). E.g., a Dog *is a* Canine.\nComposition represents a 'has-a' relationship where a class contains an instance of another class as a member variable (loose coupling). E.g., a Car *has an* Engine. Composition is generally preferred over inheritance because it is more flexible.",
                    "diff": "Medium",
                    "tags": "oop,inheritance,composition"
                }
            ],
            "aptitude": [
                {
                    "text": "What is the sum of the first 100 positive integers?",
                    "answer": "The sum of the first $n$ positive integers is given by the arithmetic progression formula:\n$$S = \\frac{n(n + 1)}{2}$$\n\nFor $n = 100$:\n$$S = \\frac{100 \\times 101}{2} = 50 \\times 101 = 5050$$",
                    "diff": "Easy",
                    "tags": "aptitude,math,series"
                },
                {
                    "text": "If a train runs at 60 km/h, how much distance does it cover in 15 minutes?",
                    "answer": "First, convert time from minutes to hours:\n$$\\text{Time} = 15 \\text{ minutes} = \\frac{15}{60} \\text{ hours} = 0.25 \\text{ hours}$$\n\nNow, calculate distance using:\n$$\\text{Distance} = \\text{Speed} \\times \\text{Time} = 60 \\text{ km/h} \\times 0.25 \\text{ h} = 15 \\text{ km}$$",
                    "diff": "Easy",
                    "tags": "aptitude,math,speed-distance"
                },
                {
                    "text": "A can do a piece of work in 10 days, and B can do it in 15 days. How long will they take working together?",
                    "answer": "Calculate their rates per day:\n- A's rate = $\\frac{1}{10}$ of the work per day.\n- B's rate = $\\frac{1}{15}$ of the work per day.\n\nCombined rate working together:\n$$\\text{Combined Rate} = \\frac{1}{10} + \\frac{1}{15} = \\frac{3 + 2}{30} = \\frac{5}{30} = \\frac{1}{6}$$\n\nSo they will take the reciprocal of the combined rate, which is 6 days, to finish the work together.",
                    "diff": "Medium",
                    "tags": "aptitude,math,time-work"
                },
                {
                    "text": "In a group of 80 people, 40 speak English and 50 speak Spanish. If 10 speak both, how many speak neither?",
                    "answer": "Using the set theory formula for union of two sets:\n$$N(E \\cup S) = N(E) + N(S) - N(E \\cap S)$$\n$$N(E \\cup S) = 40 + 50 - 10 = 80 \\text{ speak English or Spanish}$$\n\nSince the total group has 80 people, and 80 speak at least one of the two languages, the number of people speaking neither is:\n$$\\text{Neither} = 80 - 80 = 0 \\text{ people}$$",
                    "diff": "Medium",
                    "tags": "aptitude,logical,sets"
                },
                {
                    "text": "What is the probability of getting a sum of 7 when rolling two fair six-sided dice?",
                    "answer": "Rolling two dice yields $6 \\times 6 = 36$ possible outcomes.\nOutcomes that sum to 7 are:\n$(1,6), (2,5), (3,4), (4,3), (5,2), (6,1)$ (total 6 outcomes).\n\nThe probability is:\n$$\\text{Probability} = \\frac{\\text{favorable outcomes}}{\\text{total outcomes}} = \\frac{6}{36} = \\frac{1}{6} \\approx 16.67\\%$$",
                    "diff": "Medium",
                    "tags": "aptitude,math,probability"
                }
            ],
            "cloud-computing": [
                {
                    "text": "Explain IaaS, PaaS, and SaaS in Cloud Computing.",
                    "answer": "IaaS (Infrastructure as a Service): Provides basic computing infrastructure (servers, storage, VMs, networks) that users manage (e.g., AWS EC2, Google Compute Engine).\nPaaS (Platform as a Service): Provides hardware and software tools (runtimes, databases, web servers) so developers can build apps without managing infrastructure (e.g., Heroku, AWS Elastic Beanstalk).\nSaaS (Software as a Service): Delivers end-user software applications over the internet managed entirely by the provider (e.g., Gmail, Salesforce).",
                    "diff": "Easy",
                    "tags": "cloud,models,basics"
                },
                {
                    "text": "What is Serverless Computing (FaaS) and what are its pros and cons?",
                    "answer": "Serverless computing allows developers to build and run applications without provisioning or managing physical servers. Developers upload code execution units (functions) triggered by events. Pros: automatic scaling, no server management, and pay-per-use billing. Cons: cold start latency, vendor lock-in, and debugging complexity (e.g., AWS Lambda).",
                    "diff": "Medium",
                    "tags": "cloud,serverless,lambda"
                },
                {
                    "text": "Explain Containers vs Virtual Machines (VMs).",
                    "answer": "Virtual Machines run a full guest operating system on top of virtualized hardware managed by a hypervisor. They are highly isolated but heavy and slow to boot.\nContainers share the host operating system's kernel and isolate only the application level and its dependencies using namespaces/cgroups. They are extremely lightweight, boot in milliseconds, and utilize hardware resources efficiently (e.g., Docker).",
                    "diff": "Medium",
                    "tags": "cloud,containers,vms"
                },
                {
                    "text": "What is Kubernetes and what is its role in cloud computing?",
                    "answer": "Kubernetes (K8s) is an open-source container orchestration platform that automates the deployment, scaling, management, and networking of containerized applications. It coordinates clusters of nodes, manages container scheduling, performs self-healing (restarts failed containers), and controls rolling updates across servers.",
                    "diff": "Hard",
                    "tags": "cloud,kubernetes,orchestration"
                },
                {
                    "text": "What is the AWS Shared Responsibility Model?",
                    "answer": "The model delineates the division of security responsibilities between AWS and the customer:\n- AWS is responsible for 'Security of the Cloud': securing global infrastructure (hardware, facilities, hypervisors, networking).\n- Customer is responsible for 'Security in the Cloud': securing their guest operating systems, firewalls, network configurations, identity access management, and customer data encryption.",
                    "diff": "Medium",
                    "tags": "cloud,security,aws"
                }
            ],
            "devops": [
                {
                    "text": "What is DevOps and what is a CI/CD Pipeline?",
                    "answer": "DevOps is a set of practices, culture, and tools combining Software Development (Dev) and IT Operations (Ops) to shorten the systems development lifecycle and provide high-quality continuous software delivery.\nCI/CD (Continuous Integration / Continuous Deployment) is a process workflow automated via pipelines to build, test, and package code continuously, then automatically deploy it to staging or production environments upon passing tests (e.g., Jenkins, GitHub Actions).",
                    "diff": "Easy",
                    "tags": "devops,cicd,automation"
                },
                {
                    "text": "What is Infrastructure as Code (IaC) and what are its benefits?",
                    "answer": "IaC is the practice of managing and provisioning computing infrastructure (servers, database instances, network configs) through machine-readable configuration files or scripts rather than physical hardware configuration or interactive configuration tools. Benefits include consistency (preventing configuration drift), version control of infrastructure, and automated replication (e.g., Terraform).",
                    "diff": "Medium",
                    "tags": "devops,iac,terraform"
                },
                {
                    "text": "What is Docker and how does a Docker image differ from a container?",
                    "answer": "Docker is a platform for building, running, and shipping applications using containerization.\nA Docker Image is a read-only blueprint template containing the application code, runtime, libraries, environment variables, and config files.\nA Docker Container is a running, writable, live instance of a Docker image. You can run multiple containers from a single image.",
                    "diff": "Easy",
                    "tags": "devops,docker,containers"
                },
                {
                    "text": "Explain rolling deployment vs blue-green deployment.",
                    "answer": "Rolling Deployment: Slowly replaces instances of the old application version with the new version one-by-one or in small batches across the cluster, preventing downtime but running dual versions simultaneously.\nBlue-Green Deployment: Provisions two identical environments. 'Blue' runs production traffic while 'Green' receives the new release. Once tested, traffic is switched via router/DNS from Blue to Green. Allows instant rollback.",
                    "diff": "Medium",
                    "tags": "devops,deployment,blue-green"
                },
                {
                    "text": "What are Prometheus and Grafana and how are they used in DevOps?",
                    "answer": "Prometheus is an open-source systems monitoring and alerting toolkit. It collects and stores metrics as time-series data using a pull model over HTTP, allowing querying via PromQL.\nGrafana is an open-source visualization and analytics suite. It connects to data sources (like Prometheus) and provides rich, interactive dashboards to monitor server health, app performance, and alert systems.",
                    "diff": "Medium",
                    "tags": "devops,monitoring,metrics"
                }
            ],
            "cyber-security": [
                {
                    "text": "What is SQL Injection (SQLi) and how can it be prevented?",
                    "answer": "SQL Injection is a vulnerability where malicious SQL statements are injected into data fields for execution (e.g., web form inputs), bypassing authentication or leaking database records.\nPrevention: Use parameterized queries/prepared statements, validate and sanitize inputs, and follow the principle of least privilege for database connections.",
                    "diff": "Medium",
                    "tags": "security,sqli,web"
                },
                {
                    "text": "Explain the difference between symmetric and asymmetric encryption.",
                    "answer": "Symmetric Encryption: Uses the same secret key to encrypt and decrypt the data. It is fast but requires securely distributing the key (e.g., AES).\nAsymmetric Encryption: Uses a key pair: a Public Key (used by anyone to encrypt data) and a Private Key (kept secret by the owner to decrypt data). It is slower but solves the key distribution problem (e.g., RSA).",
                    "diff": "Easy",
                    "tags": "security,encryption,rsa,aes"
                },
                {
                    "text": "What is Cross-Site Scripting (XSS) and what are its types?",
                    "answer": "XSS is a vulnerability where malicious scripts are injected into trusted websites, executing in the victim's browser. Types:\n1. Stored XSS: Script is permanently stored on target server (e.g., comments DB).\n2. Reflected XSS: Script is reflected off web server immediately in URL/search parameters.\n3. DOM-based XSS: Vulnerability exists in client-side script processing inputs dynamically.",
                    "diff": "Medium",
                    "tags": "security,xss,web"
                },
                {
                    "text": "What is a DDoS attack and how can it be mitigated?",
                    "answer": "A Distributed Denial of Service (DDoS) attack attempts to crash or disable a target server, service, or network by overwhelming it with flood traffic from thousands of compromised systems (botnets). Mitigation techniques include rate limiting, scrubbing centers to filter traffic, load balancers, and content delivery networks (CDNs like Cloudflare).",
                    "diff": "Medium",
                    "tags": "security,ddos,network"
                },
                {
                    "text": "Explain the concepts of MFA (Multi-Factor Authentication).",
                    "answer": "MFA is an authentication method requiring users to provide two or more verification factors to gain access, falling into three categories:\n1. Something you know: Password, PIN, security questions.\n2. Something you have: Phone authenticator app, hardware key token.\n3. Something you are: Biometrics like fingerprint, facial recognition, or iris scan.",
                    "diff": "Easy",
                    "tags": "security,mfa,auth"
                }
            ],
            "ai": [
                {
                    "text": "What is Artificial Intelligence (AI) vs Machine Learning (ML)?",
                    "answer": "Artificial Intelligence is the broad engineering discipline of creating smart machines capable of performing tasks that typically require human intelligence.\nMachine Learning is a subset of AI that enables computer systems to learn and improve automatically from experience/data without being explicitly programmed.",
                    "diff": "Easy",
                    "tags": "ai,ml,basics"
                },
                {
                    "text": "Explain the Turing Test.",
                    "answer": "The Turing Test, proposed by Alan Turing, evaluates a machine's ability to exhibit intelligent behavior indistinguishable from a human. A human evaluator judges natural language conversations between a human and a machine. If the evaluator cannot reliably tell the machine apart from the human, the machine passes the test.",
                    "diff": "Easy",
                    "tags": "ai,turing-test,history"
                },
                {
                    "text": "What is heuristic search and why is it used in AI?",
                    "answer": "Heuristic search is a search technique that utilizes a practical rule of thumb (heuristic function) to guide search paths toward goals, rather than searching exhaustively. It estimates the cost from current state to target. It is used in complex pathfinding and optimization (like A* search) to reduce computational search space.",
                    "diff": "Medium",
                    "tags": "ai,search,algorithms"
                },
                {
                    "text": "What is reinforcement learning and how does it work?",
                    "answer": "Reinforcement Learning (RL) is an area of machine learning where an agent learns to make decisions by performing actions in an environment to maximize cumulative reward. The agent receives feedback in the form of rewards or penalties and adjusts its policy using trial-and-error algorithms (like Q-learning).",
                    "diff": "Medium",
                    "tags": "ai,reinforcement-learning,agent"
                },
                {
                    "text": "Explain expert systems in AI.",
                    "answer": "An Expert System is a computer program that emulates the decision-making ability of a human expert. It consists of:\n1. Knowledge Base: A collection of rules, facts, and relationships.\n2. Inference Engine: Logic that applies rule sets to facts to deduce new facts or recommend actions, solving complex specialized problems.",
                    "diff": "Medium",
                    "tags": "ai,expert-systems,logic"
                }
            ],
            "nlp": [
                {
                    "text": "What is tokenization in Natural Language Processing?",
                    "answer": "Tokenization is the process of breaking a stream of text down into smaller meaningful units, called tokens (such as words, characters, or subwords). It is the foundational first step in almost all NLP pipelines, preparing raw text inputs for vectorization and embedding models.",
                    "diff": "Easy",
                    "tags": "nlp,tokenization,basics"
                },
                {
                    "text": "Explain Word Embeddings (Word2Vec) in NLP.",
                    "answer": "Word Embeddings are dense vector representations of words in a continuous multi-dimensional space, where words with similar meanings are positioned close to each other. Word2Vec uses shallow neural networks (Skip-gram or CBOW models) to learn semantic relationships from large corpuses of text based on local word contexts.",
                    "diff": "Medium",
                    "tags": "nlp,embeddings,vectors"
                },
                {
                    "text": "What are Recurrent Neural Networks (RNNs) and what are their limitations?",
                    "answer": "RNNs are neural networks designed for sequential data, maintaining an internal hidden state memory to process inputs sequentially. Limitations: they suffer from vanishing gradients over long sequences (making it hard to capture long-range dependencies) and cannot be trained in parallel because each step relies on the previous step's hidden state.",
                    "diff": "Medium",
                    "tags": "nlp,rnn,neural-networks"
                },
                {
                    "text": "Explain Transformers and the Self-Attention mechanism in NLP.",
                    "answer": "The Transformer architecture relies on Self-Attention to process all input tokens simultaneously (non-sequentially), allowing full parallelization of training. Self-attention computes dynamic weights representing how much attention each word should pay to every other word in the sentence, capturing contextual dependencies regardless of distance.",
                    "diff": "Hard",
                    "tags": "nlp,transformers,attention"
                },
                {
                    "text": "What is the difference between BERT and GPT models?",
                    "answer": "BERT (Bidirectional Encoder Representations from Transformers) is pre-trained bidirectionally, learning context from both left and right directions. It is optimized for understanding tasks (e.g., classification, named entity recognition).\nGPT (Generative Pre-trained Transformer) is an autoregressive decoder model pre-trained to predict the next word given left context. It is optimized for text generation and prompt-based tasks.",
                    "diff": "Hard",
                    "tags": "nlp,bert,gpt,transformers"
                }
            ],
            "data-science": [
                {
                    "text": "What is Exploratory Data Analysis (EDA) and why is it important?",
                    "answer": "EDA is the process of analyzing datasets to summarize their main characteristics, often utilizing visual methods (plots, histograms, scatter plots) and summary statistics. It is critical because it helps data scientists understand data distributions, spot anomalies, identify missing values, and form hypotheses for modeling.",
                    "diff": "Easy",
                    "tags": "data-science,eda,analysis"
                },
                {
                    "text": "What is the difference between data imputation and data normalization?",
                    "answer": "Data Imputation: The process of replacing missing data values with statistical estimates (like mean, median, mode, or using ML algorithms like KNN).\nData Normalization: The process of scaling numerical feature values to a standard range (e.g., min-max scaling to [0,1] or z-score standardization to mean=0, std=1) to ensure all features contribute equally to models.",
                    "diff": "Easy",
                    "tags": "data-science,imputation,normalization"
                },
                {
                    "text": "What is the Central Limit Theorem (CLT) and why is it useful?",
                    "answer": "The CLT states that the distribution of the sample means of any independent, identically distributed random variables will approach a normal distribution as the sample size grows large (usually $n \\geq 30$), regardless of the population's distribution. It is the basis for hypothesis testing, confidence intervals, and parametric statistics.",
                    "diff": "Medium",
                    "tags": "data-science,stats,math"
                },
                {
                    "text": "Explain the difference between correlation and causation.",
                    "answer": "Correlation measures the strength and direction of a linear relationship between two variables (e.g., when X goes up, Y goes up).\nCausation indicates that one event is the direct result of the occurrence of the other event (X actually *causes* Y). Correlation does not imply causation, as there could be a third confounding variable causing changes in both.",
                    "diff": "Easy",
                    "tags": "data-science,stats,basics"
                },
                {
                    "text": "How do you handle highly imbalanced datasets in data science?",
                    "answer": "Techniques for handling imbalanced datasets include:\n1. Resampling: Oversampling the minority class (e.g., SMOTE) or undersampling the majority class.\n2. Metric adjustments: Evaluating using Precision, Recall, F1-score, and ROC-AUC instead of standard Accuracy.\n3. Algorithmic level: Using tree-based ensembles (Random Forest, XGBoost) or setting class weights in models (e.g. `class_weight='balanced'`).",
                    "diff": "Medium",
                    "tags": "data-science,imbalanced-data,sampling"
                }
            ]
        }

        # Default fallback for any category slug that doesn't have an exact match in the mapping
        resolved_slug = slug
        if slug == "dbms":
            resolved_slug = "database"
        elif slug == "oops":
            resolved_slug = "java"

        questions = questions_map.get(resolved_slug, [])
        if not questions:
            # Universal basic fallback questions if slug is completely unknown
            questions = [
                {
                    "text": f"What are the core concepts and applications of {self.category_name}?",
                    "answer": f"### Overview\n\n{self.category_name} forms a critical foundation in computer science and software development. It comprises core methodologies, architectural patterns, and theoretical definitions that govern its application.\n\n### Key Concepts\n\n* **Foundational principles**: Core elements that define the domain.\n* **Best practices**: Standard techniques used to build scalable solutions.\n* **Integration**: Interfacing this domain with other parts of the technology stack.",
                    "diff": "Medium",
                    "tags": f"{slug},concepts,overview"
                },
                {
                    "text": f"Explain the key design patterns or strategies in {self.category_name}.",
                    "answer": f"### Design Patterns\n\nDesign patterns provide generalized solutions to commonly occurring problems in {self.category_name}. They establish standards for structuring logic, resources, and modules.\n\n### Benefits\n\n1. **Reusability**: Speeds up development using verified templates.\n2. **Maintainability**: Creates a clear separation of concerns.\n3. **Scalability**: Handles larger workloads cleanly.",
                    "diff": "Medium",
                    "tags": f"{slug},design-patterns,architecture"
                }
            ]

        return questions

    # ======================================
    # MAIN RUNNER
    # ======================================

    async def async_run(self):

        total = 0

        # Get sources or build dynamic fallback for unrecognized categories
        sources = self.sources_map.get(self.domain_slug)
        if not sources:
            self.log(f"No explicit sources configured for category '{self.domain_slug}'. Using dynamic Wikipedia fallback sources...")
            sources = {
                "wikipedia": [f"https://en.wikipedia.org/wiki/{self.category_name.replace(' ', '_')}"],
                "github": []
            }

        # Iterate over configured web sources
        for (
            source_name,
            urls
        ) in sources.items():

            for url in urls:

                try:

                    count = (
                        await self.process_url(
                            url,
                            source_name
                        )
                    )

                    total += count

                    self.log(
                        f"{source_name}: "
                        f"{count} questions"
                    )

                except Exception as e:

                    self.log(
                        f"Failed: {url} "
                        f"{str(e)}"
                    )

        # Wikipedia fallback
        if total < 15:

            wiki_urls = sources.get(
                "wikipedia",
                []
            )
            # If Wikipedia urls is empty, dynamically construct one
            if not wiki_urls:
                wiki_urls = [f"https://en.wikipedia.org/wiki/{self.category_name.replace(' ', '_')}"]

            for wiki in wiki_urls:

                try:
                    # Await overridden async scrape_wikipedia_fallback method
                    count = (
                        await self.scrape_wikipedia_fallback(
                            wiki,
                            self.category_name
                        )
                    )

                    total += count
                    self.log(f"Wikipedia fallback for {wiki}: scraped {count} questions.")

                except Exception as e:
                    self.log(f"Wikipedia fallback failed: {str(e)}")

        # If online scraping retrieved very few questions, seed from our high-quality local fallback dataset
        if total < 10:
            self.log(f"Online scraping retrieved only {total} questions. Loading local backup dataset for {self.category_name}...")
            local_questions = self.get_local_fallback_questions(self.domain_slug)
            local_count = 0
            for q_data in local_questions:
                success, _ = self.save_question(
                    question_text=q_data['text'],
                    answer=q_data['answer'],
                    difficulty=q_data['diff'],
                    tags=q_data['tags'],
                    category_name=self.category_name
                )
                if success:
                    local_count += 1
                    self.saved_questions.add(q_data['text'])
                    self.update_job_count(total + local_count)
                    self.log(f"Saved local fallback: {q_data['text'][:60]}")
            total += local_count
            self.log(f"Successfully loaded {local_count} fallback questions.")

        self.log(
            f"Finished scraping. "
            f"Total: {total}"
        )

        return total

    def run(self):

        return asyncio.run(
            self.async_run()
        )