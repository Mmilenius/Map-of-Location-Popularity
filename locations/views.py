from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Category, Location
from .serializers import CategorySerializer, LocationSerializer
from .permissions import IsAuthorOrReadOnly
from django.core.cache import cache
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend
from .filters import LocationFilter

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class LocationViewSet(viewsets.ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]

    filterset_class = LocationFilter

    search_fields = ['title', 'description']

    ordering_fields = ['created_at', 'avg_rating', 'popularity']
    ordering = ['-popularity']

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_destroy(self, instance):
        instance.soft_delete()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        
        if request.user.is_authenticated:
            user_id = f"user_{request.user.id}"
        else:
            user_id = f"ip_{request.META.get('REMOTE_ADDR')}"
            
        redis_key = f"location_view_{instance.id}_{user_id}"
        
        if not cache.get(redis_key):
            from .models import LocationViewCount
            LocationViewCount.objects.create(
                location=instance,
                user=request.user if request.user.is_authenticated else None
            )
            cache.set(redis_key, True, timeout=3600)

        return super().retrieve(request, *args, **kwargs)