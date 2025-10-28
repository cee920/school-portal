import csv
import io
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction, models
from .models import Profile, Student, Grade
from .forms import LoginForm, GradeForm, StudentSearchForm, CSVUploadForm

def is_teacher(user):
    return hasattr(user, 'profile') and user.profile.role in ['teacher', 'admin']

def is_admin(user):
    return hasattr(user, 'profile') and user.profile.role == 'admin'

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    user = request.user
    context = {}
    
    if user.profile.role == 'student':
        try:
            student = Student.objects.get(user=user)
            grades = Grade.objects.filter(student=student)
            context['grades'] = grades
            context['student'] = student
        except Student.DoesNotExist:
            messages.error(request, "Student profile not found.")
    
    elif user.profile.role == 'teacher':
        grades = Grade.objects.filter(created_by=user)
        context['grades'] = grades
    
    elif user.profile.role == 'admin':
        students_count = Student.objects.count()
        teachers_count = User.objects.filter(profile__role='teacher').count()
        grades_count = Grade.objects.count()
        context.update({
            'students_count': students_count,
            'teachers_count': teachers_count,
            'grades_count': grades_count,
        })
    
    return render(request, 'dashboard.html', context)

@login_required
@user_passes_test(is_teacher)
def student_detail(request, student_id):
    student = get_object_or_404(Student, student_id=student_id)
    grades = Grade.objects.filter(student=student)
    
    if request.method == 'POST':
        form = GradeForm(request.POST)
        if form.is_valid():
            grade = form.save(commit=False)
            grade.student = student
            grade.created_by = request.user
            grade.save()
            messages.success(request, 'Grade added successfully!')
            return redirect('student_detail', student_id=student_id)
    else:
        form = GradeForm()
    
    return render(request, 'student_detail.html', {
        'student': student,
        'grades': grades,
        'form': form
    })

@login_required
@user_passes_test(is_teacher)
def edit_grade(request, grade_id):
    grade = get_object_or_404(Grade, id=grade_id)
    
    if request.user != grade.created_by and request.user.profile.role != 'admin':
        messages.error(request, "You don't have permission to edit this grade.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = GradeForm(request.POST, instance=grade)
        if form.is_valid():
            form.save()
            messages.success(request, 'Grade updated successfully!')
            return redirect('student_detail', student_id=grade.student.student_id)
    else:
        form = GradeForm(instance=grade)
    
    return render(request, 'edit_grade.html', {
        'form': form,
        'grade': grade
    })

@login_required
@user_passes_test(is_teacher)
def search_students(request):
    form = StudentSearchForm(request.GET or None)
    students = []
    
    if form.is_valid() and form.cleaned_data['query']:
        query = form.cleaned_data['query']
        students = Student.objects.filter(
            models.Q(student_id__icontains=query) |
            models.Q(user__first_name__icontains=query) |
            models.Q(user__last_name__icontains=query)
        )
    
    return render(request, 'search.html', {
        'form': form,
        'students': students
    })

@login_required
@user_passes_test(is_admin)
def upload_students(request):
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['csv_file']
            
            if not csv_file.name.endswith('.csv'):
                messages.error(request, 'Please upload a CSV file.')
                return render(request, 'upload.html', {'form': form})
            
            try:
                data_set = csv_file.read().decode('UTF-8')
                io_string = io.StringIO(data_set)
                reader = csv.reader(io_string, delimiter=',')
                
                with transaction.atomic():
                    for row in reader:
                        if len(row) >= 5:
                            username, password, first_name, last_name, student_id = row[0], row[1], row[2], row[3], row[4]
                            
                            user = User.objects.create_user(
                                username=username,
                                password=password,
                                first_name=first_name,
                                last_name=last_name
                            )
                            user.profile.role = 'student'
                            user.profile.save()
                            
                            Student.objects.create(
                                user=user,
                                student_id=student_id
                            )
                
                messages.success(request, 'Students imported successfully!')
                return redirect('upload_students')
            
            except Exception as e:
                messages.error(request, f'Error importing CSV: {str(e)}')
    
    else:
        form = CSVUploadForm()
    
    return render(request, 'upload.html', {'form': form})
