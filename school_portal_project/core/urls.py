from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('student/<str:student_id>/', views.student_detail, name='student_detail'),
    path('grade/<int:grade_id>/edit/', views.edit_grade, name='edit_grade'),
    path('search/', views.search_students, name='search_students'),
    path('upload/', views.upload_students, name='upload_students'),
]
