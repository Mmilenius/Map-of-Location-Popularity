from django.db import models
from django.contrib.auth.models import User
from locations.models import Location
from django.core.validators import MinValueValidator, MaxValueValidator

class Review(models.Model):
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='reviews', verbose_name="Локація")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', verbose_name="Автор відгуку")
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Рейтинг (1-5)"
    )
    text = models.TextField(verbose_name="Коментар")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата створення")

    class Meta:
        unique_together = ('location', 'author')

    def __str__(self):
        return f"Відгук {self.author.username} на {self.location.title} (Оцінка: {self.rating})"


class ReviewReaction(models.Model):
    class ReactionType(models.TextChoices):
        LIKE = 'LIKE', 'Like'
        DISLIKE = 'DISLIKE', 'Dislike'

    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='reactions', verbose_name="Відгук")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reactions', verbose_name="Користувач")
    reaction_type = models.CharField(
        max_length=7,
        choices=ReactionType.choices,
        verbose_name="Тип реакції"
    )

    class Meta:
        unique_together = ('review', 'user')

    def __str__(self):
        return f"{self.user.username} поставив {self.reaction_type} на відгук {self.review.id}"