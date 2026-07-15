from django.db import models

class ScrapeJob(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Running', 'Running'),
        ('Completed', 'Completed'),
        ('Failed', 'Failed'),
    ]

    domain_name = models.CharField(max_length=100)
    website_name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    total_questions_scraped = models.IntegerField(default=0)
    log_messages = models.TextField(blank=True, null=True, help_text="Job execution logs")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Job {self.id}: {self.domain_name} ({self.status})"
