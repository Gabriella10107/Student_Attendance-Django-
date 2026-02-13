from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
from admin_panel.models import UserImage, UserDetails
from attendance.models import AttendanceRecord, StudentSchedule
from subjects_panel.models import SubjectPivot, CodeDepartment
from teacher_panel.models import TeacherStudent
import os
from django.conf import settings
# Create your views here.


@login_required(login_url="teacher_login")
@user_passes_test(
    lambda u: not u.is_staff and not u.is_superuser, login_url="teacher_login"
)
def teacher_dashboard(request):

    user = request.user
    user_image = UserImage.objects.filter(user=user).first()
    user_details = UserDetails.objects.filter(user=user).first()

    links = TeacherStudent.objects.filter(
        teacher=user,
        is_active=True,
    ).select_related(
        "student",
        "subject_pivot__subject",
        "subject_pivot__code_department",
    )

    total_students = links.values("student_id").distinct().count()
    total_subjects = links.values("subject_pivot_id").distinct().count()

    today = timezone.localdate()
    start_date = today - timedelta(days=6)
    records = AttendanceRecord.objects.filter(
        teacher=user,
        date__range=(start_date, today),
    )

    grouped = records.values("date").annotate(
        total=Count("id"),
        present=Count("id", filter=Q(status=AttendanceRecord.STATUS_ACTIVE)),
    )
    grouped_map = {item["date"]: item for item in grouped}

    labels = []
    rates = []
    for i in range(7):
        day = start_date + timedelta(days=i)
        labels.append(day.strftime("%a"))
        item = grouped_map.get(day)
        if item and item["total"]:
            rate = round((item["present"] / item["total"]) * 100, 1)
        else:
            rate = 0
        rates.append(rate)

    today_stats = grouped_map.get(today)
    today_total = today_stats["total"] if today_stats else 0
    today_present = today_stats["present"] if today_stats else 0
    today_rate = round((today_present / today_total) * 100, 1) if today_total else 0

    absent_today = records.filter(date=today, status=AttendanceRecord.STATUS_ABSENT).count()

    context = {
        "user": user,
        "user_image": user_image,
        "user_details": user_details,
        "teacher_students": links.order_by("student__full_name"),
        "total_students": total_students,
        "total_subjects": total_subjects,
        "today_rate": today_rate,
        "absent_today": absent_today,
        "attendance_chart_labels": labels,
        "attendance_chart_values": rates,
    }

    return render(
        request,
        "teachers/dashboard.html",
        context,
    )





@login_required(login_url="teacher_login")
@user_passes_test(lambda u: not u.is_staff and not u.is_superuser, login_url="teacher_login")
def teacher_profile(request):
    user = request.user

    # Get the first UserImage and UserDetails for this user
    user_image = UserImage.objects.filter(user=user).first()
    user_details = UserDetails.objects.filter(user=user).first()

    if request.method == "POST":
        # Update User
        user.first_name = request.POST.get("first_name", "")
        user.last_name = request.POST.get("last_name", "")
        user.save()

        # Handle image upload
        if "image" in request.FILES:
            # Delete old image file if it exists
            if user_image and user_image.image:
                old_image_path = os.path.join(settings.MEDIA_ROOT, user_image.image.name)
                if os.path.isfile(old_image_path):
                    os.remove(old_image_path)

            # Save new image
            if not user_image:
                user_image = UserImage(user=user)
            user_image.image = request.FILES["image"]
            user_image.save()

        # Update details
        if not user_details:
            user_details = UserDetails(user=user)
        user_details.phone = request.POST.get("phone", "")
        user_details.department = request.POST.get("department", "")
        user_details.subjects = request.POST.get("subjects", "")
        user_details.status = "active"
        user_details.save()

        return redirect("teacher_panel:teacher_profile")

    return render(request, "teachers/profile.html", {
        "user": user,
        "user_image": user_image,
        "user_details": user_details,
    })
    
    
@login_required(login_url="teacher_login")
@user_passes_test(lambda u: not u.is_staff and not u.is_superuser, login_url="teacher_login") 
def attendance_view(request):
    user_image = UserImage.objects.filter(user=request.user).first()
    teacher = request.user
    selected_date = request.GET.get("date") or request.POST.get("date")
    if selected_date:
        try:
            selected_date = timezone.datetime.strptime(selected_date, "%Y-%m-%d").date()
        except ValueError:
            selected_date = timezone.localdate()
    else:
        selected_date = timezone.localdate()

    department_id = request.GET.get("department", "").strip()
    subject_pivot_id = request.GET.get("subject_pivot", "").strip()
    student_q = request.GET.get("student", "").strip()

    links = TeacherStudent.objects.filter(
        teacher=teacher,
        is_active=True,
    ).select_related("student", "subject_pivot__subject", "subject_pivot__code_department")

    if department_id:
        links = links.filter(subject_pivot__code_department_id=department_id)
    if subject_pivot_id:
        links = links.filter(subject_pivot_id=subject_pivot_id)
    if student_q:
        links = links.filter(
            Q(student__full_name__icontains=student_q)
            | Q(student__student_id__icontains=student_q)
        )

    if request.method == "POST":
        student_id = request.POST.get("student_id")
        subject_id = request.POST.get("subject_pivot_id")
        status = request.POST.get("status")
        note = request.POST.get("note", "").strip()
        check_in_time = request.POST.get("check_in_time", "").strip()

        if status in dict(AttendanceRecord.STATUS_CHOICES) and student_id and subject_id:
            link_exists = links.filter(student_id=student_id, subject_pivot_id=subject_id).exists()
            if link_exists:
                record_defaults = {
                    "teacher": teacher,
                    "status": status,
                    "note": note,
                }
                if check_in_time:
                    record_defaults["check_in_time"] = check_in_time
                elif status == AttendanceRecord.STATUS_ACTIVE:
                    record_defaults["check_in_time"] = timezone.localtime().time()

                AttendanceRecord.objects.update_or_create(
                    student_id=student_id,
                    subject_pivot_id=subject_id,
                    date=selected_date,
                    defaults=record_defaults,
                )

        return redirect(
            f"{request.path}?date={selected_date.strftime('%Y-%m-%d')}&department={department_id}&subject_pivot={subject_pivot_id}&student={student_q}"
        )

    attendance_records = AttendanceRecord.objects.filter(
        date=selected_date,
        student__in=links.values_list("student_id", flat=True),
        subject_pivot__in=links.values_list("subject_pivot_id", flat=True),
    ).select_related("student", "subject_pivot")

    record_map = {
        (record.student_id, record.subject_pivot_id): record
        for record in attendance_records
    }

    weekday_codes = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    weekday_code = weekday_codes[selected_date.weekday()]

    schedules = StudentSchedule.objects.filter(
        student_id__in=links.values_list("student_id", flat=True),
        subject_pivot_id__in=links.values_list("subject_pivot_id", flat=True),
        start_date__lte=selected_date,
        end_date__gte=selected_date,
    ).select_related("student", "subject_pivot")

    scheduled_pairs = set()
    for sched in schedules:
        codes = [c.strip() for c in sched.days_of_week.split(",") if c.strip()]
        if weekday_code in codes:
            scheduled_pairs.add((sched.student_id, sched.subject_pivot_id))

    status_class_map = {
        AttendanceRecord.STATUS_ACTIVE: "bg-green-100 text-green-800",
        AttendanceRecord.STATUS_ABSENT: "bg-red-100 text-red-800",
        AttendanceRecord.STATUS_CLOSED: "bg-blue-100 text-blue-800",
    }

    attendance_rows = []
    for link in links:
        is_scheduled = (link.student_id, link.subject_pivot_id) in scheduled_pairs
        record = record_map.get((link.student_id, link.subject_pivot_id))
        if not is_scheduled:
            status = AttendanceRecord.STATUS_CLOSED
        else:
            status = record.status if record else AttendanceRecord.STATUS_ABSENT
        attendance_rows.append(
            {
                "link": link,
                "record": record,
                "status": status,
                "status_label": dict(AttendanceRecord.STATUS_CHOICES).get(status, status),
                "status_class": status_class_map.get(status, "bg-gray-100 text-gray-800"),
                "is_scheduled": is_scheduled,
            }
        )

    departments = CodeDepartment.objects.filter(
        subjectpivot__teacher_student_links__teacher=teacher
    ).distinct().order_by("code")
    subject_pivots = SubjectPivot.objects.filter(
        teacher_student_links__teacher=teacher
    ).select_related("subject", "code_department").distinct()

    context = {
        "user_image": user_image,
        "attendance_rows": attendance_rows,
        "departments": departments,
        "subject_pivots": subject_pivots,
        "selected_date": selected_date,
        "filters": {
            "department": department_id,
            "subject_pivot": subject_pivot_id,
            "student": student_q,
        },
    }

    return render(request, "teachers/attendance.html", context)
