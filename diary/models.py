from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    """Custom user model with roles (ERD: User)"""
    ROLE_CHOICES = [
        ('STUDENT', 'Ученик'),
        ('PARENT', 'Родитель'),
        ('TEACHER', 'Учитель'),
        ('ADMIN', 'Админ'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STUDENT', verbose_name='Роль')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"


class School(models.Model):
    """School (ERD: School)"""
    name = models.CharField(max_length=255, verbose_name='Название школы')
    address = models.TextField(verbose_name='Адрес')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Школа'
        verbose_name_plural = 'Школы'

    def __str__(self):
        return self.name


class Class(models.Model):
    """School class (ERD: Class)"""
    name = models.CharField(max_length=50, verbose_name='Название класса')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='classes', verbose_name='Школа')
    class_teacher = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='managed_classes',
        limit_choices_to={'role': 'TEACHER'},
        verbose_name='Классный руководитель'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Класс'
        verbose_name_plural = 'Классы'
        unique_together = ['name', 'school']

    def __str__(self):
        return f"{self.name} - {self.school.name}"


class TeacherProfile(models.Model):
    """Teacher profile (ERD: TeacherProfile)"""
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='teacher_profile',
        limit_choices_to={'role': 'TEACHER'},
        verbose_name='Пользователь'
    )
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='teachers', verbose_name='Школа')

    class Meta:
        verbose_name = 'Профиль учителя'
        verbose_name_plural = 'Профили учителей'

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.school.name})"


class StudentProfile(models.Model):
    """Student profile (ERD: StudentProfile)"""
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='student_profile',
        limit_choices_to={'role': 'STUDENT'},
        verbose_name='Пользователь'
    )
    school_class = models.ForeignKey(
        Class, on_delete=models.CASCADE, related_name='students',
        verbose_name='Класс'
    )
    birth_date = models.DateField(null=True, blank=True, verbose_name='Дата рождения')

    class Meta:
        verbose_name = 'Профиль ученика'
        verbose_name_plural = 'Профили учеников'

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.school_class.name})"


class ParentStudent(models.Model):
    """Parent-Student link (ERD: ParentStudent)"""
    parent = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='children_links',
        limit_choices_to={'role': 'PARENT'},
        verbose_name='Родитель'
    )
    student = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name='parent_links',
        verbose_name='Ученик'
    )

    class Meta:
        verbose_name = 'Связь родитель-ученик'
        verbose_name_plural = 'Связи родитель-ученик'
        unique_together = ['parent', 'student']

    def __str__(self):
        return f"{self.parent.get_full_name()} -> {self.student.user.get_full_name()}"


class Subject(models.Model):
    """Subject (ERD: Subject) — teacher_id, class_id"""
    name = models.CharField(max_length=100, verbose_name='Название предмета')
    teacher = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='subjects', limit_choices_to={'role': 'TEACHER'},
        verbose_name='Учитель'
    )
    school_class = models.ForeignKey(
        Class, on_delete=models.CASCADE, related_name='subjects',
        verbose_name='Класс'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Предмет'
        verbose_name_plural = 'Предметы'
        unique_together = ['name', 'school_class']

    def __str__(self):
        return f"{self.name} ({self.school_class.name})"


class Grade(models.Model):
    """Grade (ERD: Grade) — student_id -> StudentProfile, subject_id, value 1-5, created_at"""
    student = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name='grades',
        verbose_name='Ученик'
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='grades', verbose_name='Предмет')
    value = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Оценка'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Оценка'
        verbose_name_plural = 'Оценки'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.subject.name}: {self.value}"


class Homework(models.Model):
    """Homework (ERD: Homework) — student_id -> StudentProfile, class_id, text, created_at"""
    student = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name='homework',
        verbose_name='Ученик'
    )
    school_class = models.ForeignKey(
        Class, on_delete=models.CASCADE, related_name='homework',
        verbose_name='Класс'
    )
    text = models.TextField(verbose_name='Текст задания')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Домашнее задание'
        verbose_name_plural = 'Домашние задания'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.school_class.name}"


class Schedule(models.Model):
    """Schedule (ERD: Schedule) — class_id, day_of_week, lesson_number, created_at"""
    WEEKDAY_CHOICES = [
        (0, 'Понедельник'),
        (1, 'Вторник'),
        (2, 'Среда'),
        (3, 'Четверг'),
        (4, 'Пятница'),
        (5, 'Суббота'),
    ]

    school_class = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='schedule', verbose_name='Класс')
    day_of_week = models.IntegerField(choices=WEEKDAY_CHOICES, verbose_name='День недели')
    lesson_number = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        verbose_name='Номер урока'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Расписание'
        verbose_name_plural = 'Расписание'
        ordering = ['day_of_week', 'lesson_number']
        unique_together = ['school_class', 'day_of_week', 'lesson_number']

    def __str__(self):
        return f"{self.school_class.name} - {self.get_day_of_week_display()} - урок {self.lesson_number}"
