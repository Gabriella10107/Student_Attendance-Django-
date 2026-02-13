import os
from django.conf import settings
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import UserImage, UserDetails
from django.contrib.auth.models import User
from django.db import transaction
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import IntegrityError
from django.db.models import Q, Count
from datetime import datetime, timedelta
from django.utils import timezone
from student_panel.models import Student
from teacher_panel.models import TeacherSubjectPivot, TeacherStudent
from subjects_panel.models import SubjectList, CodeDepartment, SubjectPivot
from attendance.models import StudentSchedule, AttendanceRecord

# Admin
def is_admin(user):
    return user.is_staff or user.is_superuser


@login_required
def admin_profile(request):
    user = request.user

    # Get the first UserImage and UserDetails for this admin
    user_image = UserImage.objects.filter(user=user).first()
    user_details = UserDetails.objects.filter(user=user).first()

    if request.method == "POST":
        # Update User model
        user.first_name = request.POST.get("first_name", "")
        user.last_name = request.POST.get("last_name", "")
        user.save()

        # Handle image upload
        if "image" in request.FILES:
            # Delete old image file if it exists
            if user_image and user_image.image:
                old_image_path = os.path.join(
                    settings.MEDIA_ROOT, user_image.image.name
                )
                if os.path.isfile(old_image_path):
                    os.remove(old_image_path)

            # Save new image
            if not user_image:
                user_image = UserImage(user=user)
            user_image.image = request.FILES["image"]
            user_image.save()

        # Update admin details
        if not user_details:
            user_details = UserDetails(user=user)

        user_details.phone = request.POST.get("phone", "")
        user_details.department = request.POST.get("department", "")
        user_details.subjects = request.POST.get("subjects", "")
        user_details.status = "active"
        user_details.save()

        return redirect("admin_panel:admin_profile")

    return render(
        request,
        "admin/admin_profile.html",
        {
            "user": user,
            "user_image": user_image,
            "user_details": user_details,
        },
    )


# Teachers
from django.db import transaction

@login_required
def create_teacher(request):
    # FOR CHECKBOX RENDERING
    subject_pivots = SubjectPivot.objects.select_related(
        "subject",
        "code_department"
    )

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        image = request.FILES.get("image")

        phone = request.POST.get("phone")

        # ❗ department & subjects now come from checkboxes
        subject_pivot_ids = request.POST.getlist("subject_pivots")

        status = request.POST.get("status")  # "active" or "inactive"

        # REQUIRED FIELDS CHECK
        if not all(
            [username, email, password, image, phone, status]
        ) or not subject_pivot_ids:
            messages.error(request, "All fields are required")
            return redirect("admin_panel:create_teacher")

        # EMAIL DOMAIN CHECK
        if not email.endswith("@kensato.edu"):
            messages.error(request, "Email must end with @kensato.edu")
            return redirect("admin_panel:create_teacher")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("admin_panel:create_teacher")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect("admin_panel:create_teacher")

        try:
            with transaction.atomic():
                # CREATE USER
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )
                user.is_staff = False
                user.is_superuser = False
                user.is_active = True if status == "active" else False
                user.save()

                # IMAGE
                UserImage.objects.create(
                    user=user,
                    image=image
                )

                # BASIC DETAILS (keep your table unchanged)
                UserDetails.objects.create(
                    user=user,
                    phone=phone,
                    status=status,
                )

                # ✅ SAVE DEPARTMENT + SUBJECT (CHECKBOXES)
                for sp_id in subject_pivot_ids:
                    TeacherSubjectPivot.objects.create(
                        teacher=user,
                        subject_pivot_id=sp_id
                    )

        except Exception as e:
            messages.error(request, f"Error: {e}")
            return redirect("admin_panel:create_teacher")

        messages.success(request, "Teacher created successfully")
        return redirect("admin_panel:teachers")

    return render(
        request,
        "admin/teachers/teachers.html",
        {
            "subject_pivots": subject_pivots
        }
    )

@login_required
def view_teacher(request):
    search_query = request.GET.get("search", "").strip()
    status = request.GET.get("status", "")
    page_number = request.GET.get("page", 1)

    teachers_qs = User.objects.filter(is_staff=False)
    user_image = UserImage.objects.filter(user=request.user).first()

    # 🔍 search
    if search_query:
        teachers_qs = teachers_qs.filter(
            Q(username__icontains=search_query) | Q(email__icontains=search_query)
        )

    # 🔽 filter by auth_user.is_active
    if status == "active":
        teachers_qs = teachers_qs.filter(is_active=True)
    elif status == "inactive":
        teachers_qs = teachers_qs.filter(is_active=False)

    teachers_qs = teachers_qs.order_by("id")

    # Use select_related for OneToOneField relationships
    teachers_qs = teachers_qs.select_related('userimage', 'userdetails')

    paginator = Paginator(teachers_qs, 10)
    teachers = paginator.get_page(page_number)

    # Pass subject_pivots for modal rendering
    subject_pivots = SubjectPivot.objects.select_related("subject", "code_department")

    return render(
        request,
        "admin/teachers/teachers.html",
        {
            "teachers": teachers,
            "search_query": search_query,
            "status": status,
            "user_image": user_image,
            "subject_pivots": subject_pivots,
        },
    )

@login_required
def view_detail_teacher(request, user_id):
    teacher = get_object_or_404(User, id=user_id)
    teacher_image = UserImage.objects.filter(user=teacher).first()
    teacher_details = UserDetails.objects.filter(user=teacher).first()
    user_image = UserImage.objects.filter(user=request.user).first()

    # Get all subject pivots assigned to this teacher
    teacher_subject_pivots = TeacherSubjectPivot.objects.filter(
        teacher=teacher
    ).select_related('subject_pivot__subject', 'subject_pivot__code_department')

    # Get all students related to this teacher via TeacherStudent table
    teacher_students = TeacherStudent.objects.filter(
        teacher=teacher,
        is_active=True
    ).select_related(
        'student', 'subject_pivot', 'subject_pivot__code_department'
    ).order_by('student__full_name')

    # Get all available students (not already assigned to this teacher in ANY subject)
    assigned_student_ids = TeacherStudent.objects.filter(
        teacher=teacher
    ).values_list('student_id', flat=True)
    all_students = Student.objects.exclude(id__in=assigned_student_ids).select_related(
        'subject_pivot__code_department'
    ).order_by('full_name')

    # Handle POST request to add students
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_students':
            try:
                student_ids = request.POST.getlist('students')
                subject_pivot_id = request.POST.get('subject_pivot')
                description_date = request.POST.get('description_date')
                if not student_ids:
                    messages.error(request, "Please select at least one student.")
                elif not subject_pivot_id:
                    messages.error(request, "Please select a subject.")
                else:
                    subject_pivot_obj = TeacherSubjectPivot.objects.get(id=subject_pivot_id)
                    added_count = 0
                    for student_id in student_ids:
                        student = Student.objects.get(id=student_id)
                        obj, created = TeacherStudent.objects.get_or_create(
                            teacher=teacher,
                            student=student,
                            subject_pivot=subject_pivot_obj.subject_pivot,
                            defaults={
                                'description_date': description_date if description_date else None,
                                'is_active': True,
                                'created_by': request.user
                            }
                        )
                        if created:
                            added_count += 1
                        else:
                            obj.is_active = True
                            obj.description_date = description_date if description_date else obj.description_date
                            obj.save()
                    if added_count > 0:
                        messages.success(request, f"Successfully added {added_count} student(s) to the teacher.")
                    else:
                        messages.info(request, "No new students were added (they may already be assigned).")
                    return redirect('admin_panel:teacher_details', user_id=user_id)
            except TeacherSubjectPivot.DoesNotExist:
                messages.error(request, "Selected subject does not exist.")
            except Student.DoesNotExist:
                messages.error(request, "One or more selected students do not exist.")
            except Exception as e:
                messages.error(request, f"Error adding students: {str(e)}")

    context = {
        "teacher": teacher,
        "teacher_image": teacher_image,
        "teacher_details": teacher_details,
        "user_image": user_image,
        "teacher_subject_pivots": teacher_subject_pivots,
        "teacher_students": teacher_students,
        "all_students": all_students,
    }

    return render(request, "admin/teachers/teacher_details.html", context)


@login_required
def dashboard_view(request):
    user_image = UserImage.objects.filter(user=request.user).first()

    total_teachers = User.objects.filter(is_staff=False, is_superuser=False).count()
    total_students = Student.objects.count()
    active_classes = SubjectPivot.objects.count()
    total_subjects = SubjectList.objects.count()

    today = timezone.localdate()
    start_date = today - timedelta(days=6)

    records = AttendanceRecord.objects.filter(date__range=(start_date, today))
    grouped = records.values('date').annotate(
        total=Count('id'),
        present=Count('id', filter=Q(status=AttendanceRecord.STATUS_ACTIVE))
    )
    grouped_map = {item['date']: item for item in grouped}

    labels = []
    rates = []
    for i in range(7):
        day = start_date + timedelta(days=i)
        labels.append(day.strftime('%a'))
        item = grouped_map.get(day)
        if item and item['total']:
            rate = round((item['present'] / item['total']) * 100, 1)
        else:
            rate = 0
        rates.append(rate)

    today_stats = grouped_map.get(today)
    today_total = today_stats['total'] if today_stats else 0
    today_present = today_stats['present'] if today_stats else 0
    today_rate = round((today_present / today_total) * 100, 1) if today_total else 0

    recent_records = AttendanceRecord.objects.select_related(
        'student',
        'subject_pivot__subject',
        'teacher'
    ).order_by('-created_at')[:6]

    status_class_map = {
        AttendanceRecord.STATUS_ACTIVE: 'bg-green-100 text-green-800',
        AttendanceRecord.STATUS_ABSENT: 'bg-red-100 text-red-800',
        AttendanceRecord.STATUS_CLOSED: 'bg-blue-100 text-blue-800',
    }

    recent_activities = []
    for rec in recent_records:
        recent_activities.append({
            'student_name': rec.student.full_name,
            'subject_name': rec.subject_pivot.subject.name,
            'teacher_name': rec.teacher.username if rec.teacher else 'System',
            'status_label': rec.get_status_display(),
            'status_class': status_class_map.get(rec.status, 'bg-gray-100 text-gray-700'),
            'time': rec.created_at,
        })

    context = {
        'user_image': user_image,
        'current_date': today.strftime('%B %d, %Y'),
        'total_teachers': total_teachers,
        'total_students': total_students,
        'active_classes': active_classes,
        'total_subjects': total_subjects,
        'attendance_chart_labels': labels,
        'attendance_chart_values': rates,
        'today_rate': today_rate,
        'today_present': today_present,
        'today_total': today_total,
        'pending_teachers': User.objects.filter(is_active=False, is_staff=False, is_superuser=False).count(),
        'recent_activities': recent_activities,
    }

    return render(
        request,
        "admin/dashboard.html",
        context,
    )


@login_required
def add_code_department(request):
    if request.method == "POST":
        code = request.POST.get("code")
        department = request.POST.get("department")
        if code and department:
            CodeDepartment.objects.create(code=code, department=department)
        return redirect("admin_panel:subjects")


@login_required
def add_subject(request):
    """
    Handle adding new subject
    """
    if request.method == "POST":
        # Get form data
        subject_name = request.POST.get("name")
        description = request.POST.get("description")
        code_department_id = request.POST.get("code_department")

        if not code_department_id:
            return redirect("admin_panel:subjects")

        # Create subject
        subject = SubjectList.objects.create(
            name=subject_name.strip(),
            description=description.strip() if description else ""
        )

        # Get the selected CodeDepartment
        try:
            code_dept = CodeDepartment.objects.get(id=code_department_id)
            
            # Create pivot entry
            SubjectPivot.objects.create(
                subject=subject,
                code_department=code_dept
            )
        except CodeDepartment.DoesNotExist:
            # Handle error if code department doesn't exist
            pass

        return redirect("admin_panel:subjects")



@login_required
def subjects_view(request):
    """
    Main view that displays both code departments and subjects
    """
    user = request.user
    user_image = UserImage.objects.filter(user=user).first()

    # Fetch all pivot records with related info
    pivots = SubjectPivot.objects.select_related("subject", "code_department")
    
    # Fetch all code departments
    code_departments = CodeDepartment.objects.all()

    context = {
        "user": user,
        "user_image": user_image,
        "pivots": pivots,
        "code_departments": code_departments,
        "departments_code": code_departments,  # optional, for template
    }

    return render(request, "admin/subjects/dashboard.html", context)

# -----------------------------
# Optional: Add new CodeDepartment
# -----------------------------
@login_required
def create_student(request):
    subject_pivots = SubjectPivot.objects.all()
    students = Student.objects.prefetch_related("schedules").all()

    if request.method == "POST":
        student_id = request.POST.get("student_id", "").strip()
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        subject_pivot_id = request.POST.get("subject_pivot")
        image = request.FILES.get("image")
        description_date = request.POST.get("description_date", "").strip()
        is_active = request.POST.get("is_active") == "on"

        start_date_str = request.POST.get("start_date")
        end_date_str = request.POST.get("end_date")
        days_of_week_list = request.POST.getlist("days_of_week")

        # Validation
        if not all([student_id, full_name, email, subject_pivot_id, start_date_str, end_date_str]) or not days_of_week_list:
            messages.error(request, "All required fields must be filled.")
            return render(request, "admin/students/dashboard.html",
                          {"subject_pivots": subject_pivots, "students": students})

        if Student.objects.filter(student_id=student_id).exists():
            messages.error(request, "Student ID already exists.")
            return render(request, "admin/students/dashboard.html",
                          {"subject_pivots": subject_pivots, "students": students})

        if Student.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, "admin/students/dashboard.html",
                          {"subject_pivots": subject_pivots, "students": students})

        try:
            # Convert start and end dates to datetime.date objects
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()

            # Create Student
            student = Student.objects.create(
                student_id=student_id,
                full_name=full_name,
                email=email,
                image=image,
                description_date=description_date,
                subject_pivot_id=subject_pivot_id,
                is_active=is_active
            )

            # Create Student Schedule
            schedule = StudentSchedule.objects.create(
                student=student,
                subject_pivot_id=subject_pivot_id,
                start_date=start_date,
                end_date=end_date,
                days_of_week=",".join(days_of_week_list)
            )

            messages.success(request, f"Student '{student.full_name}' and schedule created successfully ✅")
            return redirect("admin_panel:students")

        except Exception as e:
            messages.error(request, f"Error saving data: {e}")
            import traceback
            traceback.print_exc()
            return render(request, "admin/students/dashboard.html",
                          {"subject_pivots": subject_pivots, "students": students})

    # GET request
    return render(request, "admin/students/dashboard.html",
                  {"subject_pivots": subject_pivots, "students": students})

@login_required
def students_view(request):
    user_image = UserImage.objects.filter(user=request.user).first()
    students = Student.objects.select_related(
        "subject_pivot__subject",
        "subject_pivot__code_department"
    )

    subject_pivots = SubjectPivot.objects.select_related(
        "subject",
        "code_department"
    )

    return render(request, "admin/students/dashboard.html", {
        "user_image": user_image,
        "students": students,
        "subject_pivots": subject_pivots
    })


# views.py
@login_required
def student_details(request, id):
    user_image = UserImage.objects.filter(user=request.user).first()
    try:
        # Get student with related data
        student = Student.objects.prefetch_related(
            "schedules",
            "schedules__subject_pivot"
        ).get(id=id)
        
        # Get attendance records (if you have an Attendance model)
        attendance_records = None
        if hasattr(student, 'attendances'):
            attendance_records = student.attendances.all().order_by('-date')[:10]
        
        # Get grades/performance records (if available)
        grades = None
        if hasattr(student, 'grades'):
            grades = student.grades.all().order_by('-date')
        
        context = {
            'student': student,
            'attendance_records': attendance_records,
            'grades': grades,  
            'user_image': user_image,      
        }
        
        return render(request, "admin/students/student_details.html", context)
        
    except Student.DoesNotExist:
        messages.error(request, f"Student with ID {id} not found.")
        return redirect("admin_panel:students")




def attendance_view(request):
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()
    time_from = request.GET.get("time_from", "").strip()
    time_to = request.GET.get("time_to", "").strip()
    department_id = request.GET.get("department", "").strip()
    subject_pivot_id = request.GET.get("subject_pivot", "").strip()
    teacher_id = request.GET.get("teacher", "").strip()
    status = request.GET.get("status", "").strip()
    name_q = request.GET.get("name", "").strip()

    records = AttendanceRecord.objects.select_related(
        "student",
        "subject_pivot__subject",
        "subject_pivot__code_department",
        "teacher",
    )

    if date_from:
        records = records.filter(date__gte=date_from)
    if date_to:
        records = records.filter(date__lte=date_to)
    if time_from:
        records = records.filter(check_in_time__gte=time_from)
    if time_to:
        records = records.filter(check_in_time__lte=time_to)
    if department_id:
        records = records.filter(subject_pivot__code_department_id=department_id)
    if subject_pivot_id:
        records = records.filter(subject_pivot_id=subject_pivot_id)
    if teacher_id:
        records = records.filter(teacher_id=teacher_id)
    if status:
        records = records.filter(status=status)
    if name_q:
        records = records.filter(
            Q(student__full_name__icontains=name_q)
            | Q(student__student_id__icontains=name_q)
            | Q(teacher__username__icontains=name_q)
            | Q(teacher__first_name__icontains=name_q)
            | Q(teacher__last_name__icontains=name_q)
        )

    departments = CodeDepartment.objects.all().order_by("code")
    subject_pivots = SubjectPivot.objects.select_related("subject", "code_department").all()
    teachers = User.objects.filter(teacher_subjects__isnull=False).distinct().order_by("username")
    user_image = UserImage.objects.filter(user=request.user).first()
    context = {
        "user_image": user_image,
        "records": records,
        "departments": departments,
        "subject_pivots": subject_pivots,
        "teachers": teachers,
        "status_choices": AttendanceRecord.STATUS_CHOICES,
        "filters": {
            "date_from": date_from,
            "date_to": date_to,
            "time_from": time_from,
            "time_to": time_to,
            "department": department_id,
            "subject_pivot": subject_pivot_id,
            "teacher": teacher_id,
            "status": status,
            "name": name_q,   
        },
    }

    return render(request, "admin/attendance/dashboard.html", context)

def grades_view(request):
    return ("Hello")
@login_required
def classes_view(request):
    return render(request, "admin/classes.html")
