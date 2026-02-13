from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib import messages
from django.conf import settings
from django.utils.crypto import get_random_string

# Social login signals
from allauth.socialaccount.signals import pre_social_login
from allauth.socialaccount.models import SocialAccount
from allauth.exceptions import ImmediateHttpResponse
from django.dispatch import receiver
from django.core.mail import send_mail
from django.utils.crypto import get_random_string
from .models import PasswordResetOTP
from django.contrib.auth.hashers import make_password
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404

from admin_panel.models import UserImage, UserDetails
 
User = get_user_model()


def is_admin(user):
    return user.is_staff or user.is_superuser


# ==========================
# LOGIN VIEW
# ==========================
def login_view(request):
    # Logout any user first to avoid session reuse
    if request.user.is_authenticated:
        logout(request)
        request.session.flush()  # clear session completely

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        remember = request.POST.get("remember")  # checkbox value

        user = authenticate(request, username=username, password=password)

        if user and user.is_superuser:

            # Flush any previous session before login
            request.session.flush()

            login(request, user)

            if remember:
                # "Remember me" checked → stay 30 days
                request.session.set_expiry(60 * 60 * 24 * 30)  # 30 days in seconds
            else:
                # Not checked → session lasts 1 day
                request.session.set_expiry(60 * 60 * 24)  # 1 day in seconds

            return redirect("admin_panel:admin_dashboard")

        messages.error(request, "Invalid admin credentials")

    return render(request, "auth/login.html")


def forgot_password_view(request):
    if request.method == "POST":
        email = request.POST.get("email")

        try:
            user = User.objects.get(email=email, is_superuser=True)
        except User.DoesNotExist:
            messages.error(request, "Admin email not found")
            return redirect("forgot_password")

        otp = get_random_string(6, allowed_chars="0123456789")

        PasswordResetOTP.objects.create(user=user, otp=otp)

        send_mail(
            "Admin Password Reset OTP",
            f"Your OTP code is: {otp}\nValid for 5 minutes.",
            settings.EMAIL_HOST_USER,
            [email],
        )

        request.session["reset_user_id"] = user.id
        messages.success(request, "OTP sent to your email")
        return redirect("verify_otp")

    return render(request, "auth/forgot_password.html")


def verify_otp_view(request):
    if request.method == "POST":
        otp_input = request.POST.get("otp")
        user_id = request.session.get("reset_user_id")

        try:
            record = PasswordResetOTP.objects.filter(
                user_id=user_id, otp=otp_input
            ).latest("created_at")
        except PasswordResetOTP.DoesNotExist:
            messages.error(request, "Invalid OTP")
            return redirect("verify_otp")

        if not record.is_valid():
            messages.error(request, "OTP expired")
            return redirect("forgot_password")

        request.session["otp_verified"] = True
        return redirect("reset_password")

    return render(request, "auth/verify_otp.html")


def reset_password_view(request):
    if not request.session.get("otp_verified"):
        return redirect("login")

    if request.method == "POST":
        password = request.POST.get("password")
        user_id = request.session.get("reset_user_id")

        user = User.objects.get(id=user_id)
        user.set_password(password)
        user.save()

        # cleanup
        PasswordResetOTP.objects.filter(user=user).delete()
        request.session.flush()

        messages.success(request, "Password reset successful")
        return redirect("login")

    return render(request, "auth/reset_password.html")




# ==========================
# LOGOUT VIEW
# ==========================
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully")
    return redirect("login")


# ==========================
# GOOGLE ADMIN AUTO-CREATE
# ==========================
@receiver(pre_social_login)
def google_admin_auto_create(sender, request, sociallogin, **kwargs):
    """
    Google login for admin:
    - If Google user exists -> only allow superuser
    - If Google user does NOT exist -> create superuser automatically
    """
    # Only apply to Google provider
    if sociallogin.account.provider != "google":
        return

    email = sociallogin.user.email
    if not email:
        messages.error(request, "Google account has no email")
        raise ImmediateHttpResponse(redirect("login"))

    try:
        # Check if user exists
        user = User.objects.get(email__iexact=email)
        if not user.is_superuser:
            # Existing user is not admin -> block login
            messages.error(request, "Only admin users can login via Google")
            logout(request)
            raise ImmediateHttpResponse(redirect("login"))
    except User.DoesNotExist:
        # Create new admin user
        base_username = email.split("@")[0]
        username = base_username
        suffix = 1
        while User.objects.filter(username=username).exists():
            suffix += 1
            username = f"{base_username}{suffix}"
        random_password = get_random_string(12)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=random_password,
            is_staff=True,
            is_superuser=True,
        )
        user.save()
        messages.success(request, f"Admin account created for {username}")

    # Connect the social account to the user if not already linked
    if not SocialAccount.objects.filter(user=user, provider="google").exists():
        sociallogin.connect(request, user)


@login_required
@user_passes_test(is_admin)
def admin_change_password(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user_image = UserImage.objects.filter(user=user).first()

    if request.method == "POST":
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        if not new_password or not confirm_password:
            messages.error(request, "All fields are required.")
            return redirect("admin_change_password", user_id=user.id)

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("admin_change_password", user_id=user.id)

        user.password = make_password(new_password)
        user.save()

        messages.success(request, f"Password updated successfully for {user.username}.")
        return redirect("logout")  # adjust if needed

    return render(request, "auth/admin_change_password.html", {"target_user": user, "user_image": user_image,})




# Teacher

@login_required
@user_passes_test(lambda u: u.is_superuser)
def reset_teacher_password(request):
    if request.method == "POST":
        user_id = request.POST.get("user_id")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect(request.META.get("HTTP_REFERER"))

        user = User.objects.get(id=user_id)

        # 🔐 Only allow NON-STAFF users
        if user.is_staff:
            messages.error(request, "You cannot reset staff password.")
            return redirect(request.META.get("HTTP_REFERER"))

        user.set_password(new_password)
        user.save()

        messages.success(request, "Password updated successfully.")
        return redirect(request.META.get("HTTP_REFERER"))
    
    
@login_required
@user_passes_test(lambda u: u.is_superuser)
def activate_teacher_status(request):
    if request.method == "POST":
        user_id = request.POST.get("user_id")

        if not user_id:  # prevent empty id
            messages.error(request, "No user selected.")
            return redirect(request.META.get("HTTP_REFERER"))

        user = get_object_or_404(User, id=user_id)

        # Protect staff & admins
        if user.is_staff or user.is_superuser:
            messages.error(request, "You cannot modify staff or admin accounts.")
            return redirect(request.META.get("HTTP_REFERER"))

        # Toggle is_active
        user.is_active = not user.is_active
        user.save()

        # Sync UserDetails table
        user_details, created = UserDetails.objects.get_or_create(user=user)
        user_details.status = "active" if user.is_active else "inactive"
        user_details.save()

        status_text = "activated" if user.is_active else "deactivated"
        messages.success(request, f"User login {status_text} successfully.")

        return redirect(request.META.get("HTTP_REFERER"))


    
    



# def teacher_register(request):

#     if request.method == "POST":
#         username = request.POST.get("username")
#         email = request.POST.get("email")
#         password = request.POST.get("password")
#         confirm_password = request.POST.get("confirm_password")

#         # 🔐 Validation
#         if password != confirm_password:
#             messages.error(request, "Passwords do not match.")
#             return redirect("teacher_register")

#         if User.objects.filter(username=username).exists():
#             messages.error(request, "Username already exists.")
#             return redirect("teacher_register")

#         if User.objects.filter(email=email).exists():
#             messages.error(request, "Email already exists.")
#             return redirect("teacher_register")

#         # ✅ Create teacher (auth_user)
#         user = User.objects.create_user(
#             username=username,
#             email=email,
#             password=password
#         )
#         user.is_staff = False
#         user.is_active = True
#         user.save()

#         messages.success(request, "Teacher registered successfully.")
#         return redirect("teacher_login")

#     return render(request, "auth/teacher_register.html")


def teacher_login_view(request):
    if request.method == "POST":
        identifier = request.POST.get("username")  # username OR email
        password = request.POST.get("password")

        user = None

        # ==============================
        # EMAIL LOGIN
        # ==============================
        if "@" in identifier:
            # ❌ Only allow kensato.edu emails
            if not identifier.lower().endswith("@kensato.edu"):
                messages.error(
                    request,
                    "Only @kensato.edu email addresses are allowed."
                )
                return redirect("teacher_login")

            try:
                user_obj = User.objects.get(email__iexact=identifier)
                user = authenticate(
                    request,
                    username=user_obj.username,
                    password=password
                )
            except User.DoesNotExist:
                user = None

        # ==============================
        # USERNAME LOGIN
        # ==============================
        else:
            user = authenticate(
                request,
                username=identifier,
                password=password
            )

        # ==============================
        # AUTH FAILED
        # ==============================
        if user is None:
            messages.error(request, "Invalid username/email or password.")
            return redirect("teacher_login")

        # ❌ Block superusers
        if user.is_superuser:
            messages.error(request, "Admin accounts cannot log in here.")
            return redirect("teacher_login")

        # ❌ Block inactive users
        if not user.is_active:
            messages.error(
                request,
                "Your account has been deactivated. Contact the administrator."
            )
            return redirect("teacher_login")

        # ✅ Login success
        login(request, user)
        return redirect("teacher_panel:teacher_dashboard")

    return render(request, "auth/teacher_login.html")




def teacher_logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully")
    return redirect("teacher_login")



