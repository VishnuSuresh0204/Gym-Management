"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from myapp import views
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index),
    path('register_guest/', views.register_guest),
    path('register_trainer/', views.register_trainer),
    path('login/', views.login_view),
    path('logout/', views.logout_view),
    
    # Homes
    path('admin_home/', views.admin_index),
    path('trainer_home/', views.trainer_index),
    path('user_home/', views.user_index),
    path('guest_home/', views.guest_index),
    
    # Admin
    path('admin_view_users/', views.admin_view_users),
    path('admin_block_user/', views.admin_block_user),
    path('admin_unblock_user/', views.admin_unblock_user),
    path('admin_view_trainers/', views.admin_view_trainers),
    path('admin_approve_trainer/', views.admin_approve_trainer),
    path('admin_block_trainer/', views.admin_block_trainer),
    path('admin_unblock_trainer/', views.admin_unblock_trainer),
    path('admin_approve_guest/', views.admin_approve_guest),
    path('admin_view_attendance/', views.admin_view_attendance),
    path('admin_manage_products/', views.admin_manage_products),
    path('admin_add_product/', views.admin_add_product),
    path('admin_edit_product/<int:product_id>/', views.admin_edit_product),
    path('admin_delete_product/', views.admin_delete_product),
    path('admin_view_orders/', views.admin_view_orders),
    path('admin_confirm_order/', views.admin_confirm_order),
    path('admin_cancel_order/', views.admin_cancel_order),
    path('admin_view_feedback/', views.admin_view_feedback),
    path('admin_reply_feedback/', views.admin_reply_feedback),
    path('admin_manage_packages/', views.admin_manage_packages),
    path('admin_add_package/', views.admin_add_package),
    path('admin_edit_package/<int:package_id>/', views.admin_edit_package),
    path('admin_delete_package/', views.admin_delete_package),
    path('admin_fee_management/', views.admin_fee_management),
    path('admin_block_overdue_user/', views.admin_block_overdue_user),
    
    # Trainer
    path('trainer_view_profile/', views.trainer_view_profile),
    path('trainer_add_diet/', views.trainer_add_diet),
    path('trainer_add_video/', views.trainer_add_video),
    path('trainer_view_users/', views.trainer_view_users),
    path('trainer_view_user_details/<int:user_id>/', views.trainer_view_user_details),
    path('trainer_view_all_diets/', views.trainer_view_all_diets),
    path('trainer_edit_diet/<int:diet_id>/', views.trainer_edit_diet),
    path('trainer_delete_diet/<int:diet_id>/', views.trainer_delete_diet),
    path('trainer_view_all_videos/', views.trainer_view_all_videos),
    path('trainer_edit_video/<int:video_id>/', views.trainer_edit_video),
    path('trainer_delete_video/<int:video_id>/', views.trainer_delete_video),
    path('trainer_create_schedule/', views.trainer_create_schedule),
    path('trainer_view_schedules/', views.trainer_view_schedules),
    path('trainer_edit_schedule/', views.trainer_edit_schedule),
    path('trainer_delete_schedule/', views.trainer_delete_schedule),
    path('trainer_user_fees/', views.trainer_view_user_fees),
    
    # User
    path('user_view_profile/', views.user_view_profile),
    path('user_mark_attendance/', views.user_mark_attendance),
    path('user_view_attendance/', views.user_view_attendance),
    path('user_view_products/', views.user_view_products),
    path('user_book_product/', views.user_book_product),
    path('user_card_payment/', views.user_card_payment),
    path('user_process_payment/', views.user_process_payment),
    path('user_order_success/', views.user_order_success),
    path('user_my_orders/', views.user_my_orders),
    path('user_view_my_schedules/', views.user_view_my_schedules),
    path('user_mark_attendance/', views.user_mark_attendance),
    path('user_my_fees/', views.user_view_fees),
    path('user_view_diet/', views.user_view_diet),
    path('user_view_videos/', views.user_view_videos),
    path('user_add_feedback/', views.user_add_feedback),
    
    # Guest
    path('guest_view_trainers/', views.guest_view_trainers),
    path('guest_view_packages/', views.guest_view_packages),
    
    # User Payment
    path('user_payment_page/', views.user_payment_page),
    path('user_pay_proceed/', views.user_pay_proceed),
    
    # Guest Payment
    path('guest_payment_page/', views.guest_payment_page),
    path('guest_pay_proceed/', views.guest_pay_proceed),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
