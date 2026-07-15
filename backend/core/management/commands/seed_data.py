from django.core.management.base import BaseCommand
from django.utils.text import slugify
from questions.models import Category, Question

class Command(BaseCommand):
    help = 'Seeds categories and sample questions into the database'

    def handle(self, *args, **kwargs):
        categories_to_seed = [
            ("Machine Learning", "ML concepts, supervised/unsupervised algorithms, evaluation metrics."),
            ("Deep Learning", "Neural networks, architectures like CNN, RNN, Transformers, activation functions."),
            ("Python", "Python basic syntax, mutable/immutable objects, generators, decorators, memory management."),
            ("Java", "Java OOP principles, JDK/JRE/JVM architecture, multithreading, collections framework."),
            ("Data Structures & Algorithms", "Arrays, Linked Lists, Trees, Graphs, Sorting, Dynamic Programming."),
            ("Web Development", "Frontend and Backend web development concepts, HTML, CSS, JavaScript, React."),
            ("Database", "Database models, normalization, transaction isolation levels, indexing, replication."),
            ("SQL", "SQL queries, joins, aggregates, subqueries, optimization, store procedures."),
            ("JavaScript", "ES6+ features, event loop, hoisting, closures, prototypes, promises, async/await."),
            ("React", "Hooks, components lifecycle, state management, virtual DOM reconciliation, performance optimization."),
            ("System Design", "Scalability, load balancing, caching, database sharding, microservices architecture."),
            ("Computer Networks", "OSI model, TCP/IP, DNS, HTTP/HTTPS, SSL/TLS, firewalls, routing protocols."),
            ("Operating System", "Processes vs threads, scheduling algorithms, virtual memory, page replacement, deadlocks."),
            ("DBMS", "Database management systems, ACID properties, indexing methods, query planning."),
            ("OOPs", "Object-Oriented Programming paradigm, classes, objects, abstraction, encapsulation, inheritance, polymorphism."),
            ("Aptitude", "Quantitative aptitude, logical reasoning, verbal ability, and analytical problem-solving."),
            ("Cloud Computing", "AWS, Azure, cloud service models (IaaS, PaaS, SaaS), serverless, containers, Kubernetes."),
            ("DevOps", "CI/CD pipelines, Docker, Kubernetes, Terraform, configuration management, monitoring."),
            ("Cyber Security", "Cryptography, network security, OWASP Top 10 vulnerabilities, authentication, pen testing."),
            ("AI", "Artificial Intelligence fundamentals, search algorithms, game playing, logic, heuristic search."),
            ("NLP", "Natural Language Processing, tokenization, word embeddings, sequence-to-sequence models, BERT, GPT."),
            ("Data Science", "Data analysis pipelines, pandas, numpy, data visualization, exploratory analysis, stats.")
        ]

        self.stdout.write("Seeding categories...")
        cat_objects = {}
        for name, desc in categories_to_seed:
            slug = slugify(name)
            cat, created = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'description': desc}
            )
            cat_objects[slug] = cat
            if created:
                self.stdout.write(f"  Category '{name}' created.")
            else:
                self.stdout.write(f"  Category '{name}' already exists.")

        self.stdout.write("Seeding sample questions...")
        
        sample_questions = [
            {
                'text': "What is the difference between list.append() and list.extend() in Python?",
                'answer': "### Explanation\n\n* `append(object)`: Adds its argument as a single element to the end of the list. The length of the list increases by one.\n* `extend(iterable)`: Iterates over its argument adding each element to the list, extending the list. The length of the list increases by the number of elements in the iterable.\n\n### Code Example\n\n```python\nx = [1, 2]\nx.append([3, 4])\nprint(x) # Output: [1, 2, [3, 4]]\n\ny = [1, 2]\ny.extend([3, 4])\nprint(y) # Output: [1, 2, 3, 4]\n```",
                'diff': 'Easy',
                'cat_slug': 'python',
                'tags': 'python,lists,basics'
            },
            {
                'text': "What are args and kwargs in Python?",
                'answer': "### Explanation\n\n`*args` and `**kwargs` allow you to pass a variable number of arguments to a function:\n\n1. `*args`: Used to send a non-keyworded, variable-length argument list to the function. It packs arguments into a tuple.\n2. `**kwargs`: Used to pass a keyworded, variable-length argument dictionary to the function. It packs arguments into a dict.\n\n### Code Example\n\n```python\ndef my_func(*args, **kwargs):\n    print(args)     # prints a tuple of positional arguments\n    print(kwargs)   # prints a dictionary of keyword arguments\n\nmy_func(1, 2, 3, a=4, b=5)\n# Output:\n# (1, 2, 3)\n# {'a': 4, 'b': 5}\n```",
                'diff': 'Medium',
                'cat_slug': 'python',
                'tags': 'python,functions,args'
            },
            {
                'text': "Explain the bias-variance trade-off in machine learning.",
                'answer': "### Explanation\n\nThe bias-variance trade-off is a central problem in supervised learning. Ideally, one wants to choose a model that accurately captures the patterns in its training data, but also generalizes well to unseen data. Unfortunately, it is typically impossible to do both simultaneously.\n\n* **Bias**: Error introduced by approximating a real-world problem (which may be complex) by a much simpler model (e.g. linear regression). High bias can cause the model to underfit the training data.\n* **Variance**: Error from sensitivity to small fluctuations in the training set. High variance can cause the model to overfit the training data, capturing random noise rather than intended outputs.\n\n### Visual Relationship\n\n* **High Bias, Low Variance**: Underfitted model. Simple but stable.\n* **Low Bias, High Variance**: Overfitted model. Flexible but highly sensitive to data perturbations.\n* **Optimal Model**: Finds the sweet spot minimizing total error.",
                'diff': 'Hard',
                'cat_slug': 'machine-learning',
                'tags': 'ml,bias,variance,overfitting'
            },
            {
                'text': "How do you detect a cycle in a linked list? (Floyd's Cycle-Finding Algorithm)",
                'answer': "### Explanation\n\nThe most efficient way to detect a cycle in a linked list is using **Floyd's Cycle-Finding Algorithm** (also known as the Hare and Tortoise algorithm).\n\nIt works using two pointers:\n1. **Slow pointer (Tortoise)**: Moves one step at a time.\n2. **Fast pointer (Hare)**: Moves two steps at a time.\n\nIf the linked list has a cycle, the fast pointer will eventually loop back and meet the slow pointer. If there is no cycle, the fast pointer will reach the end (`None`).\n\n### Complexity\n* **Time Complexity**: $O(N)$ where $N$ is the number of nodes.\n* **Space Complexity**: $O(1)$ auxiliary space.\n\n### Python Implementation\n\n```python\nclass ListNode:\n    def __init__(self, x):\n        self.val = x\n        self.next = None\n\ndef hasCycle(head: ListNode) -> bool:\n    slow, fast = head, head\n    while fast and fast.next:\n        slow = slow.next\n        fast = fast.next.next\n        if slow == fast:\n            return True\n    return False\n```",
                'diff': 'Medium',
                'cat_slug': 'data-structures-algorithms',
                'tags': 'dsa,linked-list,pointers,cycle-detection'
            }
        ]

        added_count = 0
        for q_data in sample_questions:
            cat = cat_objects.get(q_data['cat_slug'])
            if cat:
                exists = Question.objects.filter(domain=cat, question_text=q_data['text']).exists()
                if not exists:
                    Question.objects.create(
                        question_text=q_data['text'],
                        answer=q_data['answer'],
                        difficulty=q_data['diff'],
                        domain=cat,
                        tags=q_data['tags'],
                        source_website="Seeded Data"
                    )
                    added_count += 1
                    self.stdout.write(f"  Added question: '{q_data['text'][:30]}...'")

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded database! Added {added_count} questions."))
