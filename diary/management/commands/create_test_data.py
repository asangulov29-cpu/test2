from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from diary.models import (
    School, Class, Subject, Schedule, Grade, 
    Homework, Attendance, ParentStudentLink
)
from datetime import date, time, timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Creates test data for the electronic diary'

    def handle(self, *args, **options):
        self.stdout.write('Creating test data...')
        
        # Create admin
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@school.ru',
                'first_name': 'Администратор',
                'last_name': 'Системы',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS(f'Created admin: admin / admin123'))
        
        # Create teachers
        teacher1, created = User.objects.get_or_create(
            username='teacher1',
            defaults={
                'email': 'ivanova@school.ru',
                'first_name': 'Мария',
                'last_name': 'Иванова',
                'role': 'teacher',
                'phone': '+7 (999) 111-11-11',
            }
        )
        if created:
            teacher1.set_password('teacher123')
            teacher1.save()
            self.stdout.write(self.style.SUCCESS(f'Created teacher: teacher1 / teacher123'))
        
        teacher2, created = User.objects.get_or_create(
            username='teacher2',
            defaults={
                'email': 'sidorov@school.ru',
                'first_name': 'Петр',
                'last_name': 'Сидоров',
                'role': 'teacher',
                'phone': '+7 (999) 222-22-22',
            }
        )
        if created:
            teacher2.set_password('teacher123')
            teacher2.save()
            self.stdout.write(self.style.SUCCESS(f'Created teacher: teacher2 / teacher123'))
        
        # Create students
        students = []
        student_data = [
            ('student1', 'Алексей', 'Петров', 'petrov@school.ru'),
            ('student2', 'Елена', 'Смирнова', 'smirnova@school.ru'),
            ('student3', 'Дмитрий', 'Козлов', 'kozlov@school.ru'),
            ('student4', 'Анна', 'Николаева', 'nikolaeva@school.ru'),
            ('student5', 'Сергей', 'Морозов', 'morozov@school.ru'),
        ]
        
        for username, first_name, last_name, email in student_data:
            student, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'role': 'student',
                }
            )
            if created:
                student.set_password('student123')
                student.save()
                self.stdout.write(self.style.SUCCESS(f'Created student: {username} / student123'))
            students.append(student)
        
        # Create parents
        parent1, created = User.objects.get_or_create(
            username='parent1',
            defaults={
                'email': 'petrova.parent@mail.ru',
                'first_name': 'Ольга',
                'last_name': 'Петрова',
                'role': 'parent',
                'phone': '+7 (999) 333-33-33',
            }
        )
        if created:
            parent1.set_password('parent123')
            parent1.save()
            self.stdout.write(self.style.SUCCESS(f'Created parent: parent1 / parent123'))
        
        parent2, created = User.objects.get_or_create(
            username='parent2',
            defaults={
                'email': 'smirnov.parent@mail.ru',
                'first_name': 'Игорь',
                'last_name': 'Смирнов',
                'role': 'parent',
                'phone': '+7 (999) 444-44-44',
            }
        )
        if created:
            parent2.set_password('parent123')
            parent2.save()
            self.stdout.write(self.style.SUCCESS(f'Created parent: parent2 / parent123'))
        
        # Create schools
        school1, _ = School.objects.get_or_create(
            name='Школа №1 им. А.С. Пушкина',
            defaults={
                'address': 'г. Москва, ул. Пушкинская, д. 10',
                'phone': '+7 (495) 123-45-67',
                'email': 'school1@edu.ru',
            }
        )
        
        school2, _ = School.objects.get_or_create(
            name='Гимназия №42',
            defaults={
                'address': 'г. Москва, ул. Ленина, д. 25',
                'phone': '+7 (495) 765-43-21',
                'email': 'gymnasium42@edu.ru',
            }
        )
        
        # Create classes
        class_9a, _ = Class.objects.get_or_create(
            name='9А',
            school=school1,
            defaults={'class_teacher': teacher1}
        )
        class_9a.students.set(students[:3])
        
        class_9b, _ = Class.objects.get_or_create(
            name='9Б',
            school=school1,
            defaults={'class_teacher': teacher2}
        )
        class_9b.students.set(students[3:])
        
        # Create subjects
        math, _ = Subject.objects.get_or_create(
            name='Математика',
            defaults={'teacher': teacher1}
        )
        math.classes.set([class_9a, class_9b])
        
        russian, _ = Subject.objects.get_or_create(
            name='Русский язык',
            defaults={'teacher': teacher1}
        )
        russian.classes.set([class_9a])
        
        physics, _ = Subject.objects.get_or_create(
            name='Физика',
            defaults={'teacher': teacher2}
        )
        physics.classes.set([class_9a, class_9b])
        
        history, _ = Subject.objects.get_or_create(
            name='История',
            defaults={'teacher': teacher2}
        )
        history.classes.set([class_9a])
        
        # Create schedule
        schedule_data = [
            (class_9a, math, 0, 1, '08:30', '09:15'),
            (class_9a, russian, 0, 2, '09:25', '10:10'),
            (class_9a, physics, 0, 3, '10:20', '11:05'),
            (class_9a, history, 1, 1, '08:30', '09:15'),
            (class_9a, math, 1, 2, '09:25', '10:10'),
            (class_9a, physics, 2, 1, '08:30', '09:15'),
            (class_9a, russian, 2, 2, '09:25', '10:10'),
            (class_9b, math, 0, 1, '08:30', '09:15'),
            (class_9b, physics, 0, 2, '09:25', '10:10'),
        ]
        
        for school_class, subject, weekday, lesson_num, start, end in schedule_data:
            Schedule.objects.get_or_create(
                school_class=school_class,
                weekday=weekday,
                lesson_number=lesson_num,
                defaults={
                    'subject': subject,
                    'start_time': time.fromisoformat(start),
                    'end_time': time.fromisoformat(end),
                }
            )
        
        # Create grades
        today = date.today()
        grade_data = [
            (students[0], math, 5, today - timedelta(days=5), 'Отличная работа'),
            (students[0], math, 4, today - timedelta(days=2), 'Контрольная'),
            (students[0], russian, 5, today - timedelta(days=3), 'Диктант'),
            (students[1], math, 4, today - timedelta(days=5), ''),
            (students[1], physics, 5, today - timedelta(days=4), 'Лабораторная'),
            (students[2], history, 3, today - timedelta(days=1), 'Нужно повторить'),
            (students[2], math, 4, today - timedelta(days=6), ''),
        ]
        
        for student, subject, grade_val, grade_date, comment in grade_data:
            teacher = subject.teacher
            Grade.objects.get_or_create(
                student=student,
                subject=subject,
                date=grade_date,
                defaults={
                    'grade': grade_val,
                    'comment': comment,
                    'teacher': teacher,
                }
            )
        
        # Create homework
        Homework.objects.get_or_create(
            subject=math,
            school_class=class_9a,
            due_date=today + timedelta(days=7),
            defaults={
                'description': 'Решить задачи №15-20 из учебника. Подготовиться к контрольной работе.',
                'teacher': teacher1,
            }
        )
        
        Homework.objects.get_or_create(
            subject=russian,
            school_class=class_9a,
            due_date=today + timedelta(days=5),
            defaults={
                'description': 'Написать сочинение на тему "Мой любимый герой русской литературы". Объем: 2-3 страницы.',
                'teacher': teacher1,
            }
        )
        
        Homework.objects.get_or_create(
            subject=physics,
            school_class=class_9a,
            due_date=today + timedelta(days=3),
            defaults={
                'description': 'Прочитать параграф 25. Ответить на вопросы в конце параграфа письменно.',
                'teacher': teacher2,
            }
        )
        
        # Create attendance
        for i, student in enumerate(students[:3]):
            status = 'present' if i < 2 else 'late'
            Attendance.objects.get_or_create(
                student=student,
                date=today - timedelta(days=1),
                subject=math,
                defaults={
                    'status': status,
                    'note': 'Опоздал на 10 минут' if status == 'late' else '',
                }
            )
        
        # Create parent-student links
        ParentStudentLink.objects.get_or_create(
            parent=parent1,
            student=students[0],
            defaults={'relation': 'mother'}
        )
        
        ParentStudentLink.objects.get_or_create(
            parent=parent2,
            student=students[1],
            defaults={'relation': 'father'}
        )
        
        self.stdout.write(self.style.SUCCESS('Test data created successfully!'))
        self.stdout.write('')
        self.stdout.write('Test accounts:')
        self.stdout.write('  Admin:    admin / admin123')
        self.stdout.write('  Teacher:  teacher1 / teacher123')
        self.stdout.write('  Teacher:  teacher2 / teacher123')
        self.stdout.write('  Student:  student1 / student123')
        self.stdout.write('  Student:  student2 / student123')
        self.stdout.write('  Parent:   parent1 / parent123')
        self.stdout.write('  Parent:   parent2 / parent123')
