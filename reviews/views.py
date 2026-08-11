from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from .models import Review, ReviewReaction
from .serializers import ReviewSerializer, ReviewReactionSerializer
from locations.permissions import IsAuthorOrReadOnly


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def perform_create(self, serializer):
        review = serializer.save(author=self.request.user)

        from .tasks import send_new_review_email_task
        send_new_review_email_task.delay(review.id)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated],
            serializer_class=ReviewReactionSerializer)
    def react(self, request, pk=None):
        review = self.get_object()
        serializer = ReviewReactionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reaction_type = serializer.validated_data['reaction_type']

        reaction, created = ReviewReaction.objects.update_or_create(
            review=review,
            user=request.user,
            defaults={'reaction_type': reaction_type}
        )

        msg = "Реакцію додано" if created else "Реакцію змінено"
        return Response({"detail": msg}, status=status.HTTP_200_OK)