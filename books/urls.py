from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),

    path('login/', auth_views.LoginView.as_view(
        template_name='books/login.html'
    ), name='login'),

    path('logout/', views.user_logout, name='logout'),

    path('borrow/<int:book_id>/', views.borrow_book, name='borrow'),

    path('borrowed/', views.borrowed_books, name='borrowed'),

    path('return/<int:record_id>/', views.return_book, name='return'),

    path('dashboard/', views.dashboard, name='dashboard'),

path('wishlist/', views.wishlist, name='wishlist'),

path('wishlist/add/<int:book_id>/',
     views.add_wishlist, name='add_wishlist'),

path('wishlist/remove/<int:book_id>/',
     views.remove_wishlist, name='remove_wishlist'),
]