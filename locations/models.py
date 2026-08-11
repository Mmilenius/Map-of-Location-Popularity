from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Назва категорії")

    def __str__(self):
        return self.name


class LocationQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_deleted=False)


class LocationManager(models.Manager):
    def get_queryset(self):
        return LocationQuerySet(self.model, using=self._db).active()

    def all_with_deleted(self):
        return LocationQuerySet(self.model, using=self._db)


class Location(models.Model):
    title = models.CharField(max_length=255, verbose_name="Назва")
    description = models.TextField(verbose_name="Опис")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='locations', verbose_name="Категорія")
    address = models.CharField(max_length=255, verbose_name="Адреса")
    latitude = models.FloatField(verbose_name="Широта")
    longitude = models.FloatField(verbose_name="Довгота")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата створення")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата оновлення")

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='locations', verbose_name="Автор")

    is_deleted = models.BooleanField(default=False)

    objects = LocationManager()

    def __str__(self):
        return self.title

    def soft_delete(self):
        self.is_deleted = True
        self.save()