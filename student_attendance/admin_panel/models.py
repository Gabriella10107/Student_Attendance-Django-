from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

phone_validator = RegexValidator(
    regex=r'^\d{9,}$',
    message="Phone number must contain at least 9 digits"
)

def validate_office_email(value):
    try:
        validate_email(value)
    except ValidationError:
        raise ValidationError("Invalid email address")
    
class UserImage(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="upload/")

    def __str__(self):
        return self.user.username

# | Expression               | What it gives                           |
# | ------------------------ | --------------------------------------- |
# | `user_image.image`       | FieldFile object                        |
# | `user_image.image.name`  | `upload/profile1.jpg`                   |
# | `user_image.image.path`  | `/full/server/path/upload/profile1.jpg` |
# | ✅ `user_image.image.url` | `/media/upload/profile1.jpg`           |



# | Relationship type                           | Reverse name    |
# | ------------------------------------------- | --------------- |
# | `OneToOneField` without `related_name`      | `userimage`     |
# | `OneToOneField` with `related_name="image"` | `image`         |
# | `ForeignKey` without `related_name`         | `userimage_set` |
# | `ForeignKey` with `related_name="photos"`   | `photos`        |

class UserDetails(models.Model):
    STATUS_CHOICES = (
        ("active", "Active"),
        ("inactive", "Inactive"),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, validators=[phone_validator])
    department = models.CharField(max_length=100)
    subjects = models.CharField(max_length=255)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="active")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username
