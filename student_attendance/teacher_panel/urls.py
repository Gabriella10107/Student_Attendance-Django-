from django.urls import path
from . import views

app_name = "teacher_panel"

urlpatterns = [
    # path("teacher", views.teacher_dashboard, name="teacher_dashboard"), 
    path("teacher_dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher_profile/", views.teacher_profile, name="teacher_profile"),
    
    path("attendance_view/", views.attendance_view, name="attendance_view"),
    ]
