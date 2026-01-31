from rest_framework import serializers
from .models import (
    User, School, Class, TeacherProfile, StudentProfile,
    ParentStudent, Subject, Schedule, Grade, Homework
)


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    role_display = serializers.CharField(source='get_role_display', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'role_display', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating users"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 'first_name', 'last_name', 'role']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Пароли не совпадают'})
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class SchoolSerializer(serializers.ModelSerializer):
    """Serializer for School model"""
    class Meta:
        model = School
        fields = ['id', 'name', 'address', 'created_at']


class ClassSerializer(serializers.ModelSerializer):
    """Serializer for Class model"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    class_teacher_name = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = Class
        fields = ['id', 'name', 'school', 'school_name', 'class_teacher', 'class_teacher_name', 'student_count', 'created_at']

    def get_class_teacher_name(self, obj):
        if obj.class_teacher:
            return obj.class_teacher.get_full_name()
        return None

    def get_student_count(self, obj):
        return obj.students.count()


class ClassDetailSerializer(ClassSerializer):
    """Detailed serializer for Class with students list"""
    students = serializers.SerializerMethodField()

    def get_students(self, obj):
        return StudentProfileSerializer(obj.students.all(), many=True).data


class TeacherProfileSerializer(serializers.ModelSerializer):
    """Serializer for TeacherProfile"""
    user = UserSerializer(read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True)

    class Meta:
        model = TeacherProfile
        fields = ['id', 'user', 'school', 'school_name']


class StudentProfileSerializer(serializers.ModelSerializer):
    """Serializer for StudentProfile"""
    user = UserSerializer(read_only=True)
    class_name = serializers.CharField(source='school_class.name', read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['id', 'user', 'school_class', 'class_name', 'birth_date']


class SubjectSerializer(serializers.ModelSerializer):
    """Serializer for Subject model"""
    teacher_name = serializers.SerializerMethodField()
    class_name = serializers.CharField(source='school_class.name', read_only=True)

    class Meta:
        model = Subject
        fields = ['id', 'name', 'teacher', 'teacher_name', 'school_class', 'class_name', 'created_at']

    def get_teacher_name(self, obj):
        if obj.teacher:
            return obj.teacher.get_full_name()
        return None


class ScheduleSerializer(serializers.ModelSerializer):
    """Serializer for Schedule model"""
    day_of_week_display = serializers.CharField(source='get_day_of_week_display', read_only=True)
    class_name = serializers.CharField(source='school_class.name', read_only=True)

    class Meta:
        model = Schedule
        fields = ['id', 'school_class', 'class_name', 'day_of_week', 'day_of_week_display', 'lesson_number', 'created_at']


class GradeSerializer(serializers.ModelSerializer):
    """Serializer for Grade model"""
    student_name = serializers.SerializerMethodField()
    subject_name = serializers.CharField(source='subject.name', read_only=True)

    class Meta:
        model = Grade
        fields = ['id', 'student', 'student_name', 'subject', 'subject_name', 'value', 'created_at']

    def get_student_name(self, obj):
        return obj.student.user.get_full_name()


class HomeworkSerializer(serializers.ModelSerializer):
    """Serializer for Homework model"""
    student_name = serializers.SerializerMethodField()
    class_name = serializers.CharField(source='school_class.name', read_only=True)

    class Meta:
        model = Homework
        fields = ['id', 'student', 'student_name', 'school_class', 'class_name', 'text', 'created_at']

    def get_student_name(self, obj):
        return obj.student.user.get_full_name()


class ParentStudentSerializer(serializers.ModelSerializer):
    """Serializer for ParentStudent model"""
    parent_name = serializers.SerializerMethodField()
    student_name = serializers.SerializerMethodField()

    class Meta:
        model = ParentStudent
        fields = ['id', 'parent', 'parent_name', 'student', 'student_name']

    def get_parent_name(self, obj):
        return obj.parent.get_full_name()

    def get_student_name(self, obj):
        return obj.student.user.get_full_name()


class StudentGradesSerializer(serializers.Serializer):
    """Serializer for student grades summary"""
    subject = serializers.CharField()
    grades = GradeSerializer(many=True)
    average = serializers.FloatField()


class ChildInfoSerializer(serializers.Serializer):
    """Serializer for parent's view of child information"""
    student = StudentProfileSerializer()
    school_class = ClassSerializer()
    recent_grades = GradeSerializer(many=True)
    upcoming_homework = HomeworkSerializer(many=True)
