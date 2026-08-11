from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from .models import Category, Location, LocationSubscription
from .serializers import CategorySerializer, LocationSerializer
from .permissions import IsAuthorOrReadOnly
from django.core.cache import cache
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend
from .filters import LocationFilter
from django.http import HttpResponse
from rest_framework.decorators import action
import pandas as pd
import hashlib
from rest_framework.response import Response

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

    def list(self, request, *args, **kwargs):
        query_string = request.META.get('QUERY_STRING', '')
        cache_key = f"locations_list_{hashlib.md5(query_string.encode('utf-8')).hexdigest()}"
        
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)
            
        response = super().list(request, *args, **kwargs)
        
        cache.set(cache_key, response.data, timeout=60*15)
        
        return response

    @action(detail=False, methods=['get'])
    def export(self, request):
        queryset = self.filter_queryset(self.get_queryset())

        data = []
        for location in queryset:
            data.append({
                'ID': location.id,
                'Назва': location.title,
                'Категорія': location.category.name if location.category else '',
                'Автор': location.author.username if location.author else '',
                'Рейтинг': location.avg_rating,
                'К-сть відгуків': location.reviews_count,
                'Популярність': location.popularity,
                'Створено': location.created_at.strftime('%Y-%m-%d %H:%M')
            })

        export_format = request.query_params.get('format', 'json').lower()

        if export_format == 'csv':
            df = pd.DataFrame(data)

            response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
            response['Content-Disposition'] = 'attachment; filename="locations.csv"'

            df.to_csv(path_or_buf=response, index=False, encoding='utf-8-sig')
            return response

        else:
            from rest_framework.response import Response
            return Response(data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def subscribe(self, request, pk=None):
        location = self.get_object()

        subscription = LocationSubscription.objects.filter(user=request.user, location=location).first()

        if subscription:
            subscription.delete()
            return Response({"detail": "Ви відписалися від оновлень цієї локації."}, status=status.HTTP_200_OK)
        else:
            LocationSubscription.objects.create(user=request.user, location=location)
            return Response({"detail": "Ви успішно підписалися на оновлення!"}, status=status.HTTP_201_CREATED)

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