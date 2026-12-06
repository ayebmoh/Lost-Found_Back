# lostandfoundapp/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from lostandfoundapp.controllers.user_controller import UserViewSet
from lostandfoundapp.controllers.post_controller import PostViewSet
from lostandfoundapp.controllers.upload_controller import ImageUploadView

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='users')
router.register(r'posts', PostViewSet, basename='posts')


urlpatterns = [
    path('', include(router.urls)),
    path('uploads/image/', ImageUploadView.as_view(), name='image-upload'),
]