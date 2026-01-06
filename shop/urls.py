from django.urls import path
from . import views


urlpatterns = [
    # Define your shop app URL patterns here
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login_view'),
    path('logout/', views.logout_view, name='logout_view'),
    path('collection/', views.collection, name='collection'),
    path('collection/<str:name>/', views.collections, name='collections'),
    path('collection/<str:cname>/<str:pname>', views.product_detail, name='product_detail'),
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('remove-from-cart/<int:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),
]