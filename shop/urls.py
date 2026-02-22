from django.urls import path
from . import views


urlpatterns=[
    path('',views.home,name='home'),
    path('register/',views.register,name='register'),
    path('login/',views.login_page,name='login'),
    path('logout/',views.logout_page,name='logout'),
    path('cart/',views.cart_page,name='cart'),
   
    path('remove-from-cart/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('collections',views.collections,name='collections'),
    path('collections/<str:name>',views.collectionview,name='collectionview'),
    path('collections/<str:cname>/<str:pname>', views.product_detail, name='product_detail'),
    path('addtocart/', views.add_to_cart, name='addtocart'),
    path('fav/', views.fav_page, name='fav'),
    path('buy-now/', views.buy_now, name='buy_now'),
    path('submit-feedback/', views.submit_feedback, name='submit_feedback'),
]
