from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('', views.landing,  name='landing'),
    path('categories/', views.category_select,name='category_select'),
    path('feed/', views.feed, name='feed'),
    path('article/<slug:slug>/', views.article_detail, name='article_detail'),
    # AJAX
    path('like/<int:article_id>/',    views.toggle_like,  name='toggle_like'),
    path('comment/<int:article_id>/', views.post_comment, name='post_comment'),
    # Auth
    path('signup/',  views.signup_view,   name='signup'),
    path('login/',   views.login_view,    name='login'),
    path('logout/',  views.logout_view,   name='logout'),
    # Settings
    path('settings/', views.settings_view, name='settings'),
]
