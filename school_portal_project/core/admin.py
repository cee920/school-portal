from django.contrib import admin
from .models import Profile, Student, Grade

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role']
    list_filter = ['role']

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'user', 'date_of_birth', 'enrollment_date']
    search_fields = ['student_id', 'user__first_name', 'user__last_name']

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'grade', 'semester', 'created_by']
    list_filter = ['subject', 'semester']
    search_fields = ['student__user__first_name', 'student__user__last_name']
