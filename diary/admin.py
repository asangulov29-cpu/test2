from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, School, Class, TeacherProfile, StudentProfile,
    Subject, Schedule, Grade, Homework, ParentStudent
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['username']
    readonly_fields = ['created_at']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Дополнительно', {'fields': ('role', 'created_at')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Дополнительно', {'fields': ('role',)}),
    )


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'created_at']
    search_fields = ['name', 'address']
    readonly_fields = ['created_at']


class StudentProfileInline(admin.TabularInline):
    model = StudentProfile
    extra = 0
    verbose_name = 'Профиль ученика'
    verbose_name_plural = 'Ученики (профили)'
    raw_id_fields = ['user']


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'school', 'class_teacher', 'student_count', 'created_at']
    list_filter = ['school', 'class_teacher']
    search_fields = ['name', 'school__name']
    readonly_fields = ['created_at']
    inlines = [StudentProfileInline]

    def student_count(self, obj):
        return obj.students.count()
    student_count.short_description = 'Кол-во учеников'


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'school']
    list_filter = ['school']
    search_fields = ['user__first_name', 'user__last_name', 'user__username']
    raw_id_fields = ['user', 'school']


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'school_class', 'birth_date']
    list_filter = ['school_class']
    search_fields = ['user__first_name', 'user__last_name', 'user__username']
    raw_id_fields = ['user', 'school_class']


@admin.register(ParentStudent)
class ParentStudentAdmin(admin.ModelAdmin):
    list_display = ['parent', 'student']
    search_fields = ['parent__first_name', 'parent__last_name', 'student__user__first_name', 'student__user__last_name']
    raw_id_fields = ['parent', 'student']


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'teacher', 'school_class', 'created_at']
    list_filter = ['teacher', 'school_class']
    search_fields = ['name', 'teacher__first_name', 'teacher__last_name']
    readonly_fields = ['created_at']
    raw_id_fields = ['teacher', 'school_class']


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['school_class', 'day_of_week', 'lesson_number', 'created_at']
    list_filter = ['school_class', 'day_of_week']
    ordering = ['school_class', 'day_of_week', 'lesson_number']
    readonly_fields = ['created_at']


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'value', 'created_at']
    list_filter = ['subject', 'value', 'created_at']
    search_fields = ['student__user__first_name', 'student__user__last_name', 'subject__name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['student', 'subject']


@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ['student', 'school_class', 'created_at']
    list_filter = ['school_class', 'created_at']
    search_fields = ['text', 'student__user__first_name', 'school_class__name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['student', 'school_class']
