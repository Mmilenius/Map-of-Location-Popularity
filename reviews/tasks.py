from celery import shared_task
from django.core.mail import send_mail
from .models import Review
from locations.models import LocationSubscription


@shared_task
def send_new_review_email_task(review_id):
    try:
        review = Review.objects.select_related('location', 'author', 'location__author').get(id=review_id)
        location = review.location

        author_email = location.author.email
        if author_email:
            send_mail(
                subject=f'Новий відгук на вашу локацію: {location.title}',
                message=f'Користувач {review.author.username} залишив відгук: "{review.text}". Оцінка: {review.rating}/5',
                from_email='noreply@location-map.com',
                recipient_list=[author_email],
                fail_silently=True,
            )

        subscribers = LocationSubscription.objects.filter(location=location).select_related('user')
        subscriber_emails = [sub.user.email for sub in subscribers if sub.user.email]

        if subscriber_emails:
            send_mail(
                subject=f'Новий відгук на локацію {location.title}, на яку ви підписані',
                message=f'Користувач {review.author.username} залишив відгук: "{review.text}". Оцінка: {review.rating}/5',
                from_email='noreply@location-map.com',
                recipient_list=subscriber_emails,
                fail_silently=True,
            )

        return f"Відправлено {len(subscriber_emails) + (1 if author_email else 0)} листів."

    except Review.DoesNotExist:
        return "Відгук не знайдено."