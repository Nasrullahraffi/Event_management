from django.urls import path

from src.services.accounts.api.views import RecommendUsers, WhoAmIAPIView

urlpatterns = [
        path(
            'who-am-i/', WhoAmIAPIView.as_view(),
            name='who-am-i'
        ),
        path(
            'recommend-users/', RecommendUsers.as_view(),
            name='recommend-users'
        ),


]
