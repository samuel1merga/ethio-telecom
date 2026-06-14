from django.urls import path
from . import views

urlpatterns = [
        
    #this is for login and logout
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),

    #this is home page
    path('', views.home, name='home'),

    #this is for technical team veiws
        path('get-bts-code/', views.get_bts_code, name='get_bts_code'),

    path('technical/add-address-bts/', views.add_address_bts, name='add_address_bts'),
    path('review/', views.review_requests, name='review_requests'),
    path('approve/<int:request_id>/', views.approve_request, name='approve_request'),
    path('decline/<int:request_id>/', views.decline_request, name='decline_request'),
    path('login/', views.login, name='login'),


    #this is for admin user
    path('setup-admin/', views.setup_admin_user, name='setup_admin'),
    path('admin-dashboard/', views.custom_admin_dashboard, name='custom_admin_dashboard'),
    path('create_salesman',views.create_salesman, name='create_salesman'),
    path('create_technical',views.create_technical, name='create_technical'),
    path('admin/create-bandWidthPlan/', views.create_bandwidth_plan, name='create_bandwidth_plan'),


    #this is for salesman user
    path('register/', views.register_customer, name='register_customer'),
    path('salesman/payment/<int:request_id>/', views.payment_confirmation, name='payment_confirmation'),
    path('salesman/dashboard/', views.salesman_dashboard, name='salesman_dashboard'),
    path('payment/<int:request_id>/', views.payment_confirmation, name='payment_confirmation'),
    path('customers', views.customers, name='customers'),

    path('get-bts-code/<int:address_id>/', views.get_bts_code, name='get_bts_code'),

]
