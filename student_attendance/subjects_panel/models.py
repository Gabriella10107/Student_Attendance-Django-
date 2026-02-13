from django.db import models

class CodeDepartment(models.Model):
    code = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)

    class Meta:
        unique_together = ("code", "department")

    def __str__(self):
        return f"{self.code} - {self.department}"




class SubjectList(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name



class SubjectPivot(models.Model):
    subject = models.ForeignKey(
        SubjectList,
        on_delete=models.CASCADE
    )
    code_department = models.ForeignKey(
        CodeDepartment,
        on_delete=models.CASCADE
    )

    class Meta:
        unique_together = ("subject", "code_department")

    def __str__(self):
        return f"{self.subject} | {self.code_department}"
