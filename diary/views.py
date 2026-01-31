from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone

from .models import (
    User, School, Class, Subject, Schedule,
    Grade, Homework, ParentStudent, StudentProfile
)
from .forms import LoginForm, RegisterForm, ProfileForm, GradeForm, HomeworkForm


class HomeView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return render(request, 'diary/home.html')


class DashboardView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        user = request.user
        context = {'user': user}
        if user.role == 'STUDENT':
            return self._student_dashboard(request, context)
        elif user.role == 'PARENT':
            return self._parent_dashboard(request, context)
        elif user.role == 'TEACHER':
            return self._teacher_dashboard(request, context)
        elif user.role == 'ADMIN':
            return self._admin_dashboard(request, context)
        return render(request, 'diary/dashboard.html', context)

    def _student_dashboard(self, request, context):
        user = request.user
        try:
            profile = user.student_profile
            school_class = profile.school_class
        except StudentProfile.DoesNotExist:
            profile = None
            school_class = None
        context['school_class'] = school_class
        context['recent_grades'] = []
        context['today_schedule'] = []
        context['upcoming_homework'] = []
        if profile:
            context['recent_grades'] = Grade.objects.filter(student=profile).select_related('subject')[:5]
            if school_class:
                today = timezone.now().weekday()
                context['today_schedule'] = Schedule.objects.filter(
                    school_class=school_class, day_of_week=today
                )
                context['upcoming_homework'] = Homework.objects.filter(student=profile)[:5]
        return render(request, 'diary/dashboard_student.html', context)

    def _parent_dashboard(self, request, context):
        links = ParentStudent.objects.filter(parent=request.user).select_related('student', 'student__user')
        context['children'] = []
        for link in links:
            context['children'].append({
                'student': link.student,
                'school_class': link.student.school_class,
                'recent_grades': Grade.objects.filter(student=link.student)[:3],
            })
        return render(request, 'diary/dashboard_parent.html', context)

    def _teacher_dashboard(self, request, context):
        context['subjects'] = Subject.objects.filter(teacher=request.user)
        context['managed_classes'] = Class.objects.filter(class_teacher=request.user)
        class_ids = Subject.objects.filter(teacher=request.user).values_list('school_class_id', flat=True)
        context['teaching_classes'] = Class.objects.filter(id__in=class_ids).distinct()
        context['recent_homework'] = Homework.objects.filter(
            school_class_id__in=class_ids
        )[:5]
        return render(request, 'diary/dashboard_teacher.html', context)

    def _admin_dashboard(self, request, context):
        context['stats'] = {
            'schools': School.objects.count(),
            'classes': Class.objects.count(),
            'students': StudentProfile.objects.count(),
            'teachers': User.objects.filter(role='TEACHER').count(),
            'parents': User.objects.filter(role='PARENT').count(),
        }
        return render(request, 'diary/dashboard_admin.html', context)


class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = LoginForm()
        return render(request, 'registration/login.html', {'form': form})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {user.get_full_name() or user.username}!')
                return redirect('dashboard')
            messages.error(request, 'Неверное имя пользователя или пароль')
        return render(request, 'registration/login.html', {'form': form})


class LogoutView(View):
    def get(self, request):
        logout(request)
        messages.info(request, 'Вы вышли из системы')
        return redirect('home')


class RegisterView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = RegisterForm()
        return render(request, 'registration/register.html', {'form': form})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('dashboard')
        return render(request, 'registration/register.html', {'form': form})


class ProfileView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        form = ProfileForm(instance=request.user)
        return render(request, 'diary/profile.html', {'form': form})

    def post(self, request):
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлен')
        return render(request, 'diary/profile.html', {'form': form})


class ScheduleView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        user = request.user
        schedule = []
        school_class = None
        if user.role == 'STUDENT':
            try:
                school_class = user.student_profile.school_class
                if school_class:
                    schedule = Schedule.objects.filter(school_class=school_class)
            except StudentProfile.DoesNotExist:
                pass
        elif user.role == 'TEACHER':
            class_ids = Subject.objects.filter(teacher=user).values_list('school_class_id', flat=True)
            schedule = Schedule.objects.filter(school_class_id__in=class_ids).select_related('school_class')
        schedule_by_day = {}
        for item in schedule:
            day = item.get_day_of_week_display()
            if day not in schedule_by_day:
                schedule_by_day[day] = []
            schedule_by_day[day].append(item)
        return render(request, 'diary/schedule.html', {
            'schedule_by_day': schedule_by_day,
            'school_class': school_class
        })


class ClassScheduleView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request, class_id):
        school_class = get_object_or_404(Class, pk=class_id)
        schedule = Schedule.objects.filter(school_class=school_class)
        schedule_by_day = {}
        for item in schedule:
            day = item.get_day_of_week_display()
            if day not in schedule_by_day:
                schedule_by_day[day] = []
            schedule_by_day[day].append(item)
        return render(request, 'diary/class_schedule.html', {
            'schedule_by_day': schedule_by_day,
            'school_class': school_class
        })


class GradesView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        user = request.user
        grades = []
        student_profile = None
        if user.role == 'STUDENT':
            try:
                student_profile = user.student_profile
                grades = Grade.objects.filter(student=student_profile).select_related('subject')
            except StudentProfile.DoesNotExist:
                pass
        elif user.role == 'TEACHER':
            subject_ids = Subject.objects.filter(teacher=user).values_list('id', flat=True)
            grades = Grade.objects.filter(subject_id__in=subject_ids).select_related('subject', 'student', 'student__user')
        elif user.role == 'PARENT':
            children_ids = ParentStudent.objects.filter(parent=user).values_list('student_id', flat=True)
            grades = Grade.objects.filter(student_id__in=children_ids).select_related('subject', 'student', 'student__user')
        grades_by_subject = {}
        for grade in grades:
            name = grade.subject.name
            if name not in grades_by_subject:
                grades_by_subject[name] = []
            grades_by_subject[name].append(grade)
        student_user = student_profile.user if student_profile else None
        return render(request, 'diary/grades.html', {
            'grades_by_subject': grades_by_subject,
            'student': student_user,
            'is_teacher': user.role == 'TEACHER'
        })


class AddGradeView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        if request.user.role != 'TEACHER':
            messages.error(request, 'Доступ запрещен')
            return redirect('dashboard')
        form = GradeForm(teacher=request.user)
        return render(request, 'diary/add_grade.html', {'form': form})

    def post(self, request):
        if request.user.role != 'TEACHER':
            messages.error(request, 'Доступ запрещен')
            return redirect('dashboard')
        form = GradeForm(request.POST, teacher=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Оценка добавлена')
            return redirect('grades')
        return render(request, 'diary/add_grade.html', {'form': form})


class HomeworkListView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        user = request.user
        homework = []
        if user.role == 'STUDENT':
            try:
                profile = user.student_profile
                homework = Homework.objects.filter(student=profile).select_related('school_class')
            except StudentProfile.DoesNotExist:
                pass
        elif user.role == 'TEACHER':
            class_ids = Subject.objects.filter(teacher=user).values_list('school_class_id', flat=True)
            homework = Homework.objects.filter(school_class_id__in=class_ids).select_related('school_class', 'student', 'student__user')
        elif user.role == 'PARENT':
            children_ids = ParentStudent.objects.filter(parent=user).values_list('student_id', flat=True)
            homework = Homework.objects.filter(student_id__in=children_ids).select_related('school_class', 'student', 'student__user')
        return render(request, 'diary/homework.html', {
            'homework_list': homework,
            'is_teacher': user.role == 'TEACHER'
        })


class AddHomeworkView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        if request.user.role != 'TEACHER':
            messages.error(request, 'Доступ запрещен')
            return redirect('dashboard')
        form = HomeworkForm(teacher=request.user)
        return render(request, 'diary/add_homework.html', {'form': form})

    def post(self, request):
        if request.user.role != 'TEACHER':
            messages.error(request, 'Доступ запрещен')
            return redirect('dashboard')
        form = HomeworkForm(request.POST, teacher=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Домашнее задание добавлено')
            return redirect('homework')
        return render(request, 'diary/add_homework.html', {'form': form})


class ChildrenView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        if request.user.role != 'PARENT':
            messages.error(request, 'Доступ запрещен')
            return redirect('dashboard')
        links = ParentStudent.objects.filter(parent=request.user).select_related('student', 'student__user')
        children = [{'student': link.student, 'school_class': link.student.school_class} for link in links]
        return render(request, 'diary/children.html', {'children': children})


class ChildDetailView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request, student_id):
        if request.user.role != 'PARENT':
            messages.error(request, 'Доступ запрещен')
            return redirect('dashboard')
        student_profile = get_object_or_404(StudentProfile, pk=student_id)
        link = ParentStudent.objects.filter(parent=request.user, student=student_profile).first()
        if not link:
            messages.error(request, 'Этот ученик не является вашим ребенком')
            return redirect('children')
        school_class = student_profile.school_class
        grades = Grade.objects.filter(student=student_profile).select_related('subject')[:20]
        homework = Homework.objects.filter(student=student_profile)[:10]
        return render(request, 'diary/child_detail.html', {
            'student': student_profile,
            'school_class': school_class,
            'grades': grades,
            'homework': homework
        })


class TeacherClassesView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request):
        if request.user.role != 'TEACHER':
            messages.error(request, 'Доступ запрещен')
            return redirect('dashboard')
        subjects = Subject.objects.filter(teacher=request.user)
        managed_classes = Class.objects.filter(class_teacher=request.user)
        class_ids = subjects.values_list('school_class_id', flat=True)
        teaching_classes = Class.objects.filter(id__in=class_ids).distinct()
        return render(request, 'diary/teacher_classes.html', {
            'subjects': subjects,
            'managed_classes': managed_classes,
            'teaching_classes': teaching_classes
        })


class ClassStudentsView(LoginRequiredMixin, View):
    login_url = 'login'

    def get(self, request, class_id):
        school_class = get_object_or_404(Class, pk=class_id)
        students = school_class.students.all()
        return render(request, 'diary/class_students.html', {
            'school_class': school_class,
            'students': students
        })
