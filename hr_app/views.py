from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from .models import Profile, Attendance, LeaveRequest, Payroll, Evaluation, Notification
from django.utils import timezone
from datetime import datetime, date

# ----------------------------
# فحص نوع المستخدم
# ----------------------------
def is_hr_manager(user):
    return Profile.objects.filter(user=user, user_type='HR Manager').exists() or user.is_superuser

def is_employee(user):
    return Profile.objects.filter(user=user, user_type='Employee').exists()

def is_finance(user):
    return Profile.objects.filter(user=user, user_type='Finance').exists()

# ----------------------------
# الصفحات العامة
# ----------------------------
def home(request):
    return render(request, 'home.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if user.is_superuser:
                return redirect('/admin/')
            elif is_hr_manager(user):
                return redirect('dashboard_admin')
            elif is_employee(user):
                return redirect('dashboard_employee')
            elif is_finance(user):
                return redirect('dashboard_finance')
        else:
            return render(request, 'login.html', {'error': 'اسم المستخدم أو كلمة المرور غير صحيحة'})
    return render(request, 'login.html')

@login_required
def user_logout(request):
    logout(request)
    return redirect('home')

# ----------------------------
# Dashboards
# ----------------------------
@login_required
@user_passes_test(is_hr_manager)
def dashboard_admin(request):
    total_employees = Profile.objects.filter(user_type='Employee').count()
    pending_leaves = LeaveRequest.objects.filter(status='Pending').count()
    today_attendance = Attendance.objects.filter(date=timezone.now().date()).count()
    context = {
        'total_employees': total_employees,
        'pending_leaves': pending_leaves,
        'today_attendance': today_attendance,
    }
    return render(request, 'dashboards/dashboard_admin.html', context)

@login_required
@user_passes_test(is_employee)
def dashboard_employee(request):
    profile = Profile.objects.get(user=request.user)
    payroll = Payroll.objects.filter(employee=profile).first()
    evaluations = Evaluation.objects.filter(employee=profile).order_by('-month')
    notifications = Notification.objects.filter(user=request.user, is_read=False)
    context = {
        'payroll': payroll,
        'evaluations': evaluations,
        'notifications': notifications,
    }
    return render(request, 'dashboards/dashboard_employee.html', context)

@login_required
@user_passes_test(is_finance)
def dashboard_finance(request):
    return render(request, 'dashboards/dashboard_finance.html')

# ----------------------------
# تحديث الملف الشخصي
# ----------------------------
@login_required
@user_passes_test(is_employee)
def update_profile(request):
    profile = Profile.objects.get(user=request.user)
    if request.method == 'POST':
        profile.user.first_name = request.POST.get('first_name')
        profile.user.last_name = request.POST.get('last_name')
        profile.user.email = request.POST.get('email')
        profile.phone_number = request.POST.get('phone_number')
        profile.address = request.POST.get('address')
        profile.qualification = request.POST.get('qualification')
        if 'profile_image' in request.FILES:
            profile.profile_image = request.FILES['profile_image']
        profile.user.save()
        profile.save()
        return redirect('dashboard_employee')
    context = {'profile': profile}
    return render(request, 'update_profile.html', context)

# ----------------------------
# طلب إجازة
# ----------------------------
@login_required
@user_passes_test(is_employee)
def request_leave(request):
    profile = Profile.objects.get(user=request.user)
    if request.method == 'POST':
        leave_type = request.POST.get('leave_type')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        reason = request.POST.get('reason')
        LeaveRequest.objects.create(
            employee=profile,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            reason=reason
        )
        return redirect('request_leave')
    return render(request, 'request_leave.html')

# ----------------------------
# الحضور والانصراف
# ----------------------------
@login_required
@user_passes_test(is_employee)
def attendance(request):
    profile = Profile.objects.get(user=request.user)
    today = timezone.now().date()
    attendance_record, created = Attendance.objects.get_or_create(employee=profile, date=today)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'check_in' and not attendance_record.check_in:
            attendance_record.check_in = timezone.now().time()
        elif action == 'check_out' and not attendance_record.check_out:
            attendance_record.check_out = timezone.now().time()
            if attendance_record.check_in:
                t_in = datetime.combine(today, attendance_record.check_in)
                t_out = datetime.combine(today, attendance_record.check_out)
                delta = t_out - t_in
                attendance_record.hours_worked = round(delta.total_seconds() / 3600, 2)
        attendance_record.save()
        return redirect('attendance')

    context = {'attendance': attendance_record}
    return render(request, 'attendance.html', context)

# ----------------------------
# إدارة الحضور (HR Manager)
# ----------------------------
@login_required
@user_passes_test(is_hr_manager)
def manage_attendance(request):
    attendances = Attendance.objects.select_related('employee__user').order_by('-date')
    if request.method == 'POST':
        attendance_id = request.POST.get('attendance_id')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        attendance = Attendance.objects.get(id=attendance_id)
        if check_in:
            attendance.check_in = check_in
        if check_out:
            attendance.check_out = check_out
            if attendance.check_in:
                t_in = datetime.combine(attendance.date, attendance.check_in)
                t_out = datetime.combine(attendance.date, attendance.check_out)
                delta = t_out - t_in
                attendance.hours_worked = round(delta.total_seconds()/3600, 2)
        attendance.save()
        return redirect('manage_attendance')
    context = {'attendances': attendances}
    return render(request, 'manage_attendance.html', context)
