# student_panel/models.py
from django.db import models
from subjects_panel.models import SubjectPivot

class Student(models.Model):
    student_id = models.CharField(
        max_length=20,
        unique=True
    )

    full_name = models.CharField(
        max_length=150
    )

    email = models.EmailField(
        unique=True
    )

    image = models.ImageField(
        upload_to="upload/students/",
        blank=True,
        null=True
    )
    
    description_date = models.TextField(
        blank=True,
        null=True
    )

    subject_pivot = models.ForeignKey(
        SubjectPivot,
        on_delete=models.CASCADE,
        related_name="students"
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"

    class Meta:
        ordering = ['-created_at']  # Add ordering for consistency