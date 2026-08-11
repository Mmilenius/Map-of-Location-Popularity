from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from locations.models import Category, Location


class LocationAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='author_user', password='password123')
        self.other_user = User.objects.create_user(username='other_user', password='password123')

        self.category = Category.objects.create(name="Музеї")

        self.location = Location.objects.create(
            title="Музей Науки",
            description="Цікавий музей інтерактивної науки",
            category=self.category,
            address="вул. Наукова",
            latitude=49.84,
            longitude=24.02,
            author=self.user
        )

        self.list_url = reverse('location-list')
        self.detail_url = reverse('location-detail', kwargs={'pk': self.location.pk})

    def test_get_locations_list_unauthenticated(self):
        # Анонімний користувач має успішно переглядати список
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_create_location_unauthenticated(self):
        # Анонімний користувач НЕ може створювати локації
        data = {
            "title": "Новий Парк",
            "description": "Великий зелений парк",
            "category": self.category.id,
            "address": "вул. Паркова",
            "latitude": 49.85,
            "longitude": 24.05
        }
        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_location_authenticated(self):
        # Авторизований користувач може успішно створювати локацію
        self.client.login(username='author_user', password='password123')
        data = {
            "title": "Новий Парк",
            "description": "Великий зелений парк",
            "category": self.category.id,
            "address": "вул. Паркова",
            "latitude": 49.85,
            "longitude": 24.05
        }
        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], "Новий Парк")
        self.assertEqual(response.data['author'], "author_user")

    def test_update_location_only_author_allowed(self):
        # Інший користувач не може редагувати локацію
        self.client.login(username='other_user', password='password123')
        data = {"title": "Вкрадена назва"}
        response = self.client.patch(self.detail_url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Автор може успішно редагувати свою локацію
        self.client.login(username='author_user', password='password123')
        response = self.client.patch(self.detail_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Вкрадена назва")

    def test_soft_delete(self):
        # Автор видаляє локацію
        self.client.login(username='author_user', password='password123')
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.location.refresh_from_db()
        self.assertTrue(self.location.is_deleted)

        self.assertFalse(Location.objects.filter(id=self.location.id).exists())