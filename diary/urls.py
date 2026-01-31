from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import api_views
from . import views

# API router
router = DefaultRouter()
router.register(r'users', api_views.UserViewSet)
router.register(r'schools', api_views.SchoolViewSet)
router.register(r'classes', api_views.ClassViewSet)
router.register(r'teacher-profiles', api_views.TeacherProfileViewSet)
router.register(r'student-profiles', api_views.StudentProfileViewSet)
router.register(r'subjects', api_views.SubjectViewSet)
router.register(r'schedule', api_views.ScheduleViewSet)
router.register(r'grades', api_views.GradeViewSet)
router.register(r'homework', api_views.HomeworkViewSet)
router.register(r'parent-students', api_views.ParentStudentViewSet)

# API URLs
api_urlpatterns = [
    path('', include(router.urls)),
    path('student-grades/', api_views.StudentGradesView.as_view(), name='student-grades'),
    path('student-grades/<int:student_id>/', api_views.StudentGradesView.as_view(), name='student-grades-detail'),
    path('child-info/<int:student_id>/', api_views.ChildInfoView.as_view(), name='child-info'),
    path('my-children/', api_views.MyChildrenView.as_view(), name='my-children'),
]

# Template URLs
urlpatterns = [
    # Home and dashboard
    path('', views.HomeView.as_view(), name='home'),
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # Authentication
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    
    # Schedule
    path('schedule/', views.ScheduleView.as_view(), name='schedule'),
    path('schedule/<int:class_id>/', views.ClassScheduleView.as_view(), name='class-schedule'),
    
    # Grades
    path('grades/', views.GradesView.as_view(), name='grades'),
    path('grades/add/', views.AddGradeView.as_view(), name='add-grade'),
    
    # Homework
    path('homework/', views.HomeworkListView.as_view(), name='homework'),
    path('homework/add/', views.AddHomeworkView.as_view(), name='add-homework'),
    
    # Parent views
    path('children/', views.ChildrenView.as_view(), name='children'),
    path('child/<int:student_id>/', views.ChildDetailView.as_view(), name='child-detail'),
    
    # Teacher views
    path('my-classes/', views.TeacherClassesView.as_view(), name='my-classes'),
    path('class/<int:class_id>/students/', views.ClassStudentsView.as_view(), name='class-students'),
]
