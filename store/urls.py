from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('club/subscribe/', views.subscribe_club, name='subscribe_club'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:product_id>/<str:action>/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
]