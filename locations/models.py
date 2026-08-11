from django.db import models
from django.contrib.auth.models import User
from django.db.models import Avg, Count, FloatField, Q, F, ExpressionWrapper
from django.db.models.functions import Coalesce
from django.utils import timezone
from datetime import timedelta


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Назва категорії")

    def __str__(self):
        return self.name


class LocationQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_deleted=False)

    def with_stats(self):
        seven_days_ago = timezone.now() - timedelta(days=7)
        return self.annotate(
            avg_rating=Coalesce(Avg('reviews__rating'), 0.0, output_field=FloatField()),
            reviews_count=Count('reviews', distinct=True),
            recent_views=Count('views', filter=Q(views__created_at__gte=seven_days_ago), distinct=True)
        ).annotate(
            popularity=ExpressionWrapper(
                F('avg_rating') * 10.0 + F('reviews_count') * 5.0 + F('recent_views') * 1.0,
                output_field=FloatField()
            )
        )


class LocationManager(models.Manager):
    def get_queryset(self):
        return LocationQuerySet(self.model, using=self._db).active().with_stats()

    def all_with_deleted(self):
        return LocationQuerySet(self.model, using=self._db).with_stats()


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


class LocationViewCount(models.Model):
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='views')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class LocationSubscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions')
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='subscribers')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'location')
