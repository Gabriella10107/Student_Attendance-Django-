from django.db import models

from django.contrib.auth.models import User
from student_panel.models import Student
from subjects_panel.models import SubjectPivot


class TeacherSubjectPivot(models.Model):
    teacher = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="teacher_subjects"
    )
    subject_pivot = models.ForeignKey(SubjectPivot, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("teacher", "subject_pivot")

    def __str__(self):
        return f"{self.teacher.username} → {self.subject_pivot}"

class TeacherStudent(models.Model):
    teacher = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="teacher_students"
    )
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="student_teachers"
    )
    subject_pivot = models.ForeignKey(
        SubjectPivot, on_delete=models.CASCADE, related_name="teacher_student_links"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="created_teacher_students"
    )
    description_date = models.DateField(null=True, blank=True)  # Add this if missing

    class Meta:
        unique_together = ("teacher", "student", "subject_pivot")

    def __str__(self):
        return f"{self.teacher.username} → {self.student.full_name} ({self.subject_pivot})"
