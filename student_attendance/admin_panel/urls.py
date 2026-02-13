from django.urls import path
from . import views

app_name = "admin_panel"

urlpatterns = [
    path("", views.dashboard_view, name="admin_dashboard"),
    # path("dashboard/", views.dashboard_view, name="admin_dashboard"),
    path("admin_profile/", views.admin_profile, name="admin_profile"),
    
       
    path("create-teacher/", views.create_teacher, name="create_teacher"),
    path("teachers/", views.view_teacher, name="teachers"),
    path("teacher_details/<int:user_id>/", views.view_detail_teacher, name="teacher_details"),


    
    path("students/", views.students_view, name="students"),
    path("create_student/", views.create_student, name="create_student"),
    path('student_details/<int:id>/', views.student_details, name='student_details'),

    
    path("classes/", views.classes_view, name="classes"),
    
    path("code-department/add/", views.add_code_department, name="add_code_department"),
    path("subjects/", views.subjects_view, name="subjects"),
    path("subjects/add/", views.add_subject, name="add_subject"),
    
    path("attendance/", views.attendance_view, name="attendance"),
    
        
]
