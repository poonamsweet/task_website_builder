from django.urls import path
from .views import *

urlpatterns = [
    #path('generate/', GenerateWebsiteAPIView.as_view()),
   # path('websites/', WebsiteListCreateAPIView.as_view()),
   # path('websites/<str:pk>/', WebsiteDetailAPIView.as_view()),
    #path('preview/<str:id>/', preview_website, name='preview'),
    path('create/', WebsiteCreateView.as_view(), name='website_create'),
    path('list/', WebsiteListView.as_view(), name='website_list'),
    path('websites/<str:pk>/', WebsiteDetailView.as_view(), name='website_detail'),
    path('websites/<str:pk>/delete/', WebsiteDeleteView.as_view(), name='website_delete'),

    path('preview/<str:id>/', preview_website, name='preview')



]
