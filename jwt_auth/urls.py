from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from .views import RegisterCreateAPIView, GetMeAPIView, LogoutAPIView

urlpatterns = [
    path('register/', RegisterCreateAPIView.as_view()),
    path('me/', GetMeAPIView.as_view()),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('logout/', LogoutAPIView.as_view(), name='token_blacklist'),
]