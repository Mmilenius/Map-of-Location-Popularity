from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator
from .models import Review, ReviewReaction


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.HiddenField(default=serializers.CurrentUserDefault())
    author_name = serializers.ReadOnlyField(source='author.username')
    location_name = serializers.ReadOnlyField(source='location.title')

    class Meta:
        model = Review
        fields = ['id', 'location', 'location_name', 'author', 'author_name', 'rating', 'text', 'created_at']

        validators = [
            UniqueTogetherValidator(
                queryset=Review.objects.all(),
                fields=['location', 'author'],
                message="Ви вже залишили відгук до цієї локації."
            )
        ]


class ReviewReactionSerializer(serializers.Serializer):
    reaction_type = serializers.ChoiceField(choices=ReviewReaction.ReactionType.choices)