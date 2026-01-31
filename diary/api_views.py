from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from datetime import timedelta

from .models import (
    User, School, Class, TeacherProfile, StudentProfile,
    Subject, Schedule, Grade, Homework, ParentStudent
)
from .serializers import (
    UserSerializer, UserCreateSerializer, SchoolSerializer,
    ClassSerializer, ClassDetailSerializer, TeacherProfileSerializer,
    StudentProfileSerializer, SubjectSerializer, ScheduleSerializer,
    GradeSerializer, HomeworkSerializer, ParentStudentSerializer,
    StudentGradesSerializer, ChildInfoSerializer
)


class IsTeacher(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'TEACHER'


class IsTeacherOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['TEACHER', 'ADMIN']


class IsParent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'PARENT'


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ['create']:
            return [permissions.AllowAny()]
        if self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def students(self, request):
        students = User.objects.filter(role='STUDENT')
        serializer = UserSerializer(students, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def teachers(self, request):
        teachers = User.objects.filter(role='TEACHER')
        serializer = UserSerializer(teachers, many=True)
        return Response(serializer.data)


class SchoolViewSet(viewsets.ModelViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]


class ClassViewSet(viewsets.ModelViewSet):
    queryset = Class.objects.all()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ClassDetailSerializer
        return ClassSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    @action(detail=True, methods=['get'])
    def schedule(self, request, pk=None):
        school_class = self.get_object()
        schedules = Schedule.objects.filter(school_class=school_class)
        serializer = ScheduleSerializer(schedules, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        school_class = self.get_object()
        students = school_class.students.all()
        serializer = StudentProfileSerializer(students, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def homework(self, request, pk=None):
        school_class = self.get_object()
        homework = Homework.objects.filter(school_class=school_class)
        serializer = HomeworkSerializer(homework, many=True)
        return Response(serializer.data)


class TeacherProfileViewSet(viewsets.ModelViewSet):
    queryset = TeacherProfile.objects.all()
    serializer_class = TeacherProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]


class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]


class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return [permissions.IsAuthenticated()]


class ScheduleViewSet(viewsets.ModelViewSet):
    queryset = Schedule.objects.all()
    serializer_class = ScheduleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = Schedule.objects.all()
        class_id = self.request.query_params.get('class_id')
        day_of_week = self.request.query_params.get('day_of_week')
        if class_id:
            queryset = queryset.filter(school_class_id=class_id)
        if day_of_week is not None:
            queryset = queryset.filter(day_of_week=day_of_week)
        return queryset


class GradeViewSet(viewsets.ModelViewSet):
    queryset = Grade.objects.all()
    serializer_class = GradeSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = Grade.objects.all()
        user = self.request.user

        if user.role == 'STUDENT':
            try:
                profile = user.student_profile
                queryset = queryset.filter(student=profile)
            except StudentProfile.DoesNotExist:
                queryset = queryset.none()
        elif user.role == 'PARENT':
            children_ids = ParentStudent.objects.filter(parent=user).values_list('student_id', flat=True)
            queryset = queryset.filter(student_id__in=children_ids)
        elif user.role == 'TEACHER':
            subject_ids = Subject.objects.filter(teacher=user).values_list('id', flat=True)
            queryset = queryset.filter(subject_id__in=subject_ids)

        student_id = self.request.query_params.get('student_id')
        if student_id:
            queryset = queryset.filter(student_id=student_id)
        subject_id = self.request.query_params.get('subject_id')
        if subject_id:
            queryset = queryset.filter(subject_id=subject_id)
        return queryset


class HomeworkViewSet(viewsets.ModelViewSet):
    queryset = Homework.objects.all()
    serializer_class = HomeworkSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacher()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = Homework.objects.all()
        user = self.request.user

        if user.role == 'STUDENT':
            try:
                profile = user.student_profile
                queryset = queryset.filter(student=profile)
            except StudentProfile.DoesNotExist:
                queryset = queryset.none()
        elif user.role == 'PARENT':
            children_ids = ParentStudent.objects.filter(parent=user).values_list('student_id', flat=True)
            queryset = queryset.filter(student_id__in=children_ids)
        elif user.role == 'TEACHER':
            class_ids = Subject.objects.filter(teacher=user).values_list('school_class_id', flat=True)
            queryset = queryset.filter(school_class_id__in=class_ids)

        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(school_class_id=class_id)
        return queryset


class ParentStudentViewSet(viewsets.ModelViewSet):
    queryset = ParentStudent.objects.all()
    serializer_class = ParentStudentSerializer
    permission_classes = [permissions.IsAdminUser]


class StudentGradesView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, student_id=None):
        if student_id is None:
            if request.user.role == 'STUDENT':
                try:
                    student_profile = request.user.student_profile
                    student_id = student_profile.id
                except StudentProfile.DoesNotExist:
                    return Response(
                        {'error': 'Профиль ученика не найден'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            else:
                return Response(
                    {'error': 'Укажите ID ученика (StudentProfile id)'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        user = request.user
        if user.role == 'STUDENT':
            try:
                if user.student_profile.id != int(student_id):
                    return Response({'error': 'Нет доступа'}, status=status.HTTP_403_FORBIDDEN)
            except StudentProfile.DoesNotExist:
                return Response({'error': 'Профиль не найден'}, status=status.HTTP_404_NOT_FOUND)
        if user.role == 'PARENT':
            children_ids = ParentStudent.objects.filter(parent=user).values_list('student_id', flat=True)
            if int(student_id) not in children_ids:
                return Response({'error': 'Нет доступа к оценкам этого ученика'}, status=status.HTTP_403_FORBIDDEN)

        grades = Grade.objects.filter(student_id=student_id).select_related('subject')
        subjects = {}
        for grade in grades:
            subject_name = grade.subject.name
            if subject_name not in subjects:
                subjects[subject_name] = {'grades': [], 'total': 0, 'count': 0}
            subjects[subject_name]['grades'].append(GradeSerializer(grade).data)
            subjects[subject_name]['total'] += grade.value
            subjects[subject_name]['count'] += 1

        result = [
            {
                'subject': name,
                'grades': data['grades'],
                'average': round(data['total'] / data['count'], 2) if data['count'] > 0 else 0
            }
            for name, data in subjects.items()
        ]
        return Response(result)


class ChildInfoView(APIView):
    permission_classes = [IsParent]

    def get(self, request, student_id):
        try:
            student_profile = StudentProfile.objects.get(pk=student_id)
        except StudentProfile.DoesNotExist:
            return Response({'error': 'Ученик не найден'}, status=status.HTTP_404_NOT_FOUND)

        link = ParentStudent.objects.filter(parent=request.user, student=student_profile).first()
        if not link:
            return Response(
                {'error': 'Этот ученик не является вашим ребенком'},
                status=status.HTTP_403_FORBIDDEN
            )

        school_class = student_profile.school_class
        recent_grades = Grade.objects.filter(student=student_profile).order_by('-created_at')[:10]
        upcoming_homework = Homework.objects.filter(
            student=student_profile,
            created_at__gte=timezone.now() - timedelta(days=30)
        )[:10]

        return Response({
            'student': StudentProfileSerializer(student_profile).data,
            'school_class': ClassSerializer(school_class).data if school_class else None,
            'recent_grades': GradeSerializer(recent_grades, many=True).data,
            'upcoming_homework': HomeworkSerializer(upcoming_homework, many=True).data
        })


class MyChildrenView(APIView):
    permission_classes = [IsParent]

    def get(self, request):
        links = ParentStudent.objects.filter(parent=request.user).select_related('student', 'student__user')
        children = [
            {
                'student': StudentProfileSerializer(link.student).data,
            }
            for link in links
        ]
        return Response(children)
