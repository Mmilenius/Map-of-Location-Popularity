from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from locations.models import Category, Location
from reviews.models import Review, ReviewReaction

class ReviewAPITests(APITestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='author', password='password123')
        self.reviewer = User.objects.create_user(username='reviewer', password='password123')

        self.category = Category.objects.create(name="Парки")
        self.location = Location.objects.create(
            title="Стрийський парк",
            description="Гарний парк",
            category=self.category,
            address="Стрийська",
            latitude=49.82,
            longitude=24.02,
            author=self.author
        )

        self.reviews_url = reverse('review-list')

    def test_create_review_unauthenticated(self):
        # Аноніми не можуть залишати відгуки
        data = {
            "location": self.location.id,
            "rating": 5,
            "text": "Супер місце!"
        }
        response = self.client.post(self.reviews_url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_review_authenticated(self):
        # Авторизований користувач успішно створює відгук
        self.client.login(username='reviewer', password='password123')
        data = {
            "location": self.location.id,
            "rating": 4,
            "text": "Дуже гарно"
        }
        response = self.client.post(self.reviews_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['author_name'], 'reviewer')
        self.assertEqual(response.data['rating'], 4)

    def test_prevent_multiple_reviews_from_same_user(self):
        # Користувач не може залишити 2 відгуки на одну локацію
        Review.objects.create(
            location=self.location,
            author=self.reviewer,
            rating=5,
            text="Перший відгук"
        )
        
        self.client.login(username='reviewer', password='password123')
        data = {
            "location": self.location.id,
            "rating": 2,
            "text": "Спроба другого відгуку"
        }
        response = self.client.post(self.reviews_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_add_and_update_reaction(self):
        # Тестування лайків/дизлайків
        review = Review.objects.create(
            location=self.location,
            author=self.author,
            rating=5,
            text="Відгук"
        )

        react_url = reverse('review-react', kwargs={'pk': review.pk})
        
        # 1. Анонім не може лайкати
        response = self.client.post(react_url, {"reaction_type": "LIKE"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # 2. Користувач ставить LIKE
        self.client.login(username='reviewer', password='password123')
        response = self.client.post(react_url, {"reaction_type": "LIKE"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(ReviewReaction.objects.filter(review=review, user=self.reviewer, reaction_type="LIKE").exists())
        
        # 3. Користувач міняє думку і ставить DISLIKE
        response = self.client.post(react_url, {"reaction_type": "DISLIKE"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(ReviewReaction.objects.filter(review=review, user=self.reviewer).count(), 1)
        self.assertTrue(ReviewReaction.objects.filter(review=review, user=self.reviewer, reaction_type="DISLIKE").exists())
