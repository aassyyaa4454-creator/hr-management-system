from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # تسجيل الدخول والخروج
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # لوحة التحكم الرئيسية (تحوّل المستخدم حسب نوعه)
    path('dashboard/', views.dashboard, name='dashboard'),

    # لوحات المستخدمين الخاصة
    path('dashboard/employee/', views.dashboard_employee, name='dashboard_employee'),
    path('dashboard/hr/', views.dashboard_hr, name='dashboard_hr'),
    path('dashboard/finance/', views.dashboard_finance, name='dashboard_finance'),

    # الحضور والإجازات
    path('attendance/', views.attendance, name='attendance'),
    path('request-leave/', views.request_leave, name='request_leave'),

    # الملف الشخصي
    path('profile/update/', views.update_profile, name='update_profile'),

    # الإشعارات
    path('notifications/', views.notifications, name='notifications'),
]
