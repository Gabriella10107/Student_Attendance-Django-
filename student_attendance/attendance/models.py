# schedules_panel/models.py
from django.db import models
from django.contrib.auth.models import User
from student_panel.models import Student
from subjects_panel.models import SubjectPivot


class StudentSchedule(models.Model):

    WEEKDAY_CHOICES = [
        ("MON", "Mon"),
        ("TUE", "Tue"),
        ("WED", "Wed"),
        ("THU", "Thu"),
        ("FRI", "Fri"),
        ("SAT", "Sat"),
        ("SUN", "Sun"),
    ]

    student = models.ForeignKey(
        Student,  # use the imported model from student_panel
        on_delete=models.CASCADE,
        related_name="schedules",
    )

    subject_pivot = models.ForeignKey(
        SubjectPivot, on_delete=models.CASCADE, related_name="student_schedules"
    )

    start_date = models.DateField()
    end_date = models.DateField()

    days_of_week = models.CharField(
        max_length=27,
        blank=True,
        default="",
        help_text="Comma-separated list of weekday codes (e.g., MON,TUE,THU).",
    )

    duration_days = models.PositiveIntegerField(editable=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "subject_pivot")
        ordering = ["start_date"]

    def save(self, *args, **kwargs):
        self.duration_days = (self.end_date - self.start_date).days + 1
        super().save(*args, **kwargs)

    @property
    def days_of_week_display(self):
        choice_map = dict(self.WEEKDAY_CHOICES)
        codes = [c.strip() for c in self.days_of_week.split(",") if c.strip()]
        labels = [choice_map.get(code, code) for code in codes]
        return ", ".join(labels)

    def __str__(self):
        return f"{self.student.full_name} - {self.subject_pivot}"


class AttendanceRecord(models.Model):
    STATUS_ACTIVE = "ACTIVE"
    STATUS_ABSENT = "ABSENT"
    STATUS_CLOSED = "CLOSED"

    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_ABSENT, "Absent"),
        (STATUS_CLOSED, "Closed"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="attendances",
    )
    subject_pivot = models.ForeignKey(
        SubjectPivot,
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    teacher = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attendance_records",
    )
    date = models.DateField()
    check_in_time = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    note = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "subject_pivot", "date")
        ordering = ["-date", "student__full_name"]

    def __str__(self):
        return f"{self.student.full_name} - {self.subject_pivot} - {self.date}"

