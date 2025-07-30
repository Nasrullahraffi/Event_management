from django.urls import path
from .views import (
    WhoAmIAPIView, NotificationUpdateAPIView, UserRetrieveAPIView, UserUpdateAPIView,
    RecommendUsers, UserWisdomCreateAPIView, UserWisdomUpdateDestroyAPIView
)

urlpatterns = [

    path(
        'who-am-i/', WhoAmIAPIView.as_view(),
        name='who-am-i'
    ),
    path(
        'recommend-users/', RecommendUsers.as_view(),
        name='recommend-users'
    ),

    path(
        'user/<int:pk>/', UserRetrieveAPIView.as_view(),
        name='user-retrieve'
    ),
    path(
        'user/<int:pk>/update/', UserUpdateAPIView.as_view(),
        name='user-update'
    ),

    path('notification/<int:pk>/', NotificationUpdateAPIView.as_view(), name='notification-update'),

    path('user-wisdom/create/', UserWisdomCreateAPIView.as_view(), name='user-wisdom-create'),
    path('user-wisdom/<int:pk>/delete-destroy/', UserWisdomUpdateDestroyAPIView.as_view(), name='user-wisdom-update-destroy'),

]
