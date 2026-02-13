from django.urls import path
from . import views

urlpatterns = [
    path("auth/admin/login/", views.login_view, name="login"),
    path("auth/admin/logout/", views.logout_view, name="logout"),
    # 🔁 Password reset via OTP (ADMIN ONLY)
    path("auth/admin/forgot-password/", views.forgot_password_view, name="forgot_password"),
    path("auth/admin/verify-otp/", views.verify_otp_view, name="verify_otp"),
    path("auth/admin/reset-password/", views.reset_password_view, name="reset_password"),
    path("auth/admin/change-password/<int:user_id>/", views.admin_change_password, name="admin_change_password"),

    # Teacher 
    path("auth/admin/reset-teacher-password/", views.reset_teacher_password, name="reset_teacher_password"),
    path("auth/admin/toggle-user-teacher-status/", views.activate_teacher_status, name="toggle_user_teacher_status"),   
    
    # path("auth/teacher/register/", views.teacher_register, name="teacher_register"),
    path("auth/teacher/login/", views.teacher_login_view, name="teacher_login"), 
    path("auth/teacher/logout/", views.teacher_logout_view, name="teacher_logout"),
]
