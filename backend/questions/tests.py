from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils.text import slugify
import json

from questions.models import Category, Question
from accounts.models import UserBookmark

class QuestionScraperTests(TestCase):
    def setUp(self):
        # Create a test client
        self.client = Client()
        
        # Create a test category
        self.category = Category.objects.create(
            name="Python Programming",
            description="All about python programming"
        )
        
        # Create a test question
        self.question = Question.objects.create(
            question_text="What is PEP 8?",
            answer="PEP 8 is the style guide for Python code.",
            difficulty="Easy",
            domain=self.category,
            tags="python,style",
            source_website="Test Source"
        )
        
        # Create a test user
        self.username = "testuser"
        self.password = "testpass123"
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
            email="test@example.com"
        )

    def test_category_detail_view(self):
        """Test that the category detail page renders successfully."""
        url = reverse('category_detail', kwargs={'slug': self.category.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.category.name)
        self.assertContains(response, self.question.question_text)

    def test_question_detail_view_and_view_count(self):
        """Test that question detail page displays contents and increments view counts."""
        url = reverse('question_detail', kwargs={'pk': self.question.id})
        
        # Initially, view count should be 0
        self.assertEqual(self.question.view_count, 0)
        
        # Visit question detail page
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.question.question_text)
        
        # Check that view count was incremented
        self.question.refresh_from_db()
        self.assertEqual(self.question.view_count, 1)

    def test_api_category(self):
        """Test the categories list API endpoint."""
        url = reverse('api_category')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.content)
        self.assertIn('categories', data)
        self.assertEqual(len(data['categories']), 1)
        self.assertEqual(data['categories'][0]['name'], self.category.name)

    def test_api_search(self):
        """Test the live AJAX search API endpoint."""
        url = reverse('api_search')
        
        # Search with matching query
        response = self.client.get(url, {'q': 'PEP'})
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(len(data['results']), 1)
        self.assertEqual(data['results'][0]['id'], self.question.id)

        # Search with non-matching query
        response2 = self.client.get(url, {'q': 'nonexistent'})
        self.assertEqual(response2.status_code, 200)
        data2 = json.loads(response2.content)
        self.assertEqual(len(data2['results']), 0)

    def test_api_bookmarks_unauthenticated(self):
        """Test that unauthenticated users cannot access bookmarks API."""
        url = reverse('api_bookmarks')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 401)
        
        response_post = self.client.post(url, data={'question_id': self.question.id})
        self.assertEqual(response_post.status_code, 401)

    def test_api_bookmarks_authenticated(self):
        """Test bookmarks listing and toggling for authenticated users."""
        url = reverse('api_bookmarks')
        
        # Log in the user
        self.client.login(username=self.username, password=self.password)
        
        # Initially, no bookmarks exist
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(len(data['bookmarks']), 0)
        
        # Post to toggle bookmark (add bookmark)
        response_toggle = self.client.post(
            url, 
            data=json.dumps({'question_id': self.question.id}),
            content_type='application/json'
        )
        self.assertEqual(response_toggle.status_code, 200)
        toggle_data = json.loads(response_toggle.content)
        self.assertTrue(toggle_data['success'])
        self.assertTrue(toggle_data['is_bookmarked'])
        
        # Bookmark should now exist
        self.assertTrue(UserBookmark.objects.filter(user=self.user, question=self.question).exists())
        
        # Get bookmarks again
        response2 = self.client.get(url)
        data2 = json.loads(response2.content)
        self.assertEqual(len(data2['bookmarks']), 1)
        self.assertEqual(data2['bookmarks'][0]['question_id'], self.question.id)
        
        # Post to toggle bookmark again (remove bookmark)
        response_remove = self.client.post(
            url, 
            data=json.dumps({'question_id': self.question.id}),
            content_type='application/json'
        )
        remove_data = json.loads(response_remove.content)
        self.assertTrue(remove_data['success'])
        self.assertFalse(remove_data['is_bookmarked'])
        
        # Bookmark should be deleted
        self.assertFalse(UserBookmark.objects.filter(user=self.user, question=self.question).exists())
