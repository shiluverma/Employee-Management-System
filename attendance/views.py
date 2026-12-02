from reportlab.pdfgen import canvas
from django.http import HttpResponse
import csv
from django.http import HttpResponse
import openpyxl
from django.http import HttpResponse
from openpyxl.styles import Font
from decimal import Decimal
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import Employee, Attendance


# Login Page
@login_required(login_url='login')
def logout_page(request):
    logout(request)
    return redirect('login')
def login_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        return render(request, 'attendance/login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'attendance/login.html')
       
# Dashboard
@login_required(login_url='login')
def dashboard(request):
    employees = Employee.objects.all()
    attendances = Attendance.objects.all().order_by('-date')

    today = timezone.localdate()

    present_count = Attendance.objects.filter(
        date=today,
        status='Present'
    ).count()

    absent_count = Attendance.objects.filter(
        date=today,
        status='Absent'
    ).count()

    from django.db.models import Count, Q
    from django.db.models.functions import TruncMonth

    monthly_data = (
        Attendance.objects
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(
            present=Count('id', filter=Q(status='Present')),
            absent=Count('id', filter=Q(status='Absent'))
        )
        .order_by('month')
    )

    months = []
    monthly_present = []
    monthly_absent = []

    for item in monthly_data:
        months.append(item['month'].strftime('%B %Y'))
        monthly_present.append(item['present'])
        monthly_absent.append(item['absent'])

    total_employees = employees.count()

    attendance_percentage = 0
    if total_employees > 0:
        attendance_percentage = round(
            (present_count / total_employees) * 100, 2
        )

    context = {
        'employees': employees,
        'attendances': attendances,
        'present_count': present_count,
        'absent_count': absent_count,
        'total_employees': total_employees,
        'attendance_percentage': attendance_percentage,
        'months': months,
        'monthly_present': monthly_present,
        'monthly_absent': monthly_absent,

    }

    return render(request, 'attendance/dashboard.html', context)

    # Monthly Attendance Data
    monthly_present = []
    monthly_absent = []
    months = []

    for i in range(1, 13):
        months.append(
            timezone.datetime(today.year, i, 1).strftime('%b')
        )

        monthly_present.append(
            Attendance.objects.filter(
                date__year=today.year,
                date__month=i,
                status='Present'
            ).count()
        )

        monthly_absent.append(
            Attendance.objects.filter(
                date__year=today.year,
                date__month=i,
                status='Absent'
            ).count()
        )

    return render(request, 'attendance/dashboard.html', {
        'employees': employees,
        'attendances': attendances,
        'present_count': present_count,
        'absent_count': absent_count,
        'months': months,
        'monthly_present': monthly_present,
        'monthly_absent': monthly_absent,
    })

# Add Employee
@login_required(login_url='login')
def add_employee(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        department = request.POST.get('department')
        designation = request.POST.get('designation')
        salary = request.POST.get('salary') or 0

        Employee.objects.create(
            name=name,
            email=email,
            department=department,
            designation=designation,
            salary=salary
        )

        return redirect('dashboard')

    return render(request, 'attendance/add_employee.html')


# Edit Employee
@login_required(login_url='login')
def edit_employee(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        employee.name = request.POST.get('name')
        employee.email = request.POST.get('email')
        employee.department = request.POST.get('department')
        employee.designation = request.POST.get('designation')
        employee.salary = request.POST.get('salary') or 0

        employee.save()

        return redirect('dashboard')

    return render(request, 'attendance/edit_employee.html', {
        'employee': employee
    })


# Delete Employee
@login_required(login_url='login')
def delete_employee(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        employee.delete()

    return redirect('dashboard')


# Mark Attendance
@login_required(login_url='login')
def mark_attendance(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        status = request.POST.get('status')

        if status in ['Present', 'Absent']:
            attendance, created = Attendance.objects.get_or_create(
                employee=employee,
                date=timezone.localdate(),
                defaults={'status': status}
            )

            if not created:
                attendance.status = status
                attendance.save()

    return redirect('dashboard')


# Employee Check In
@login_required(login_url='login')
def check_in(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        attendance, created = Attendance.objects.get_or_create(
            employee=employee,
            date=timezone.localdate(),
            defaults={
                'status': 'Present',
                'check_in': timezone.now()
            }
        )

        if not created and not attendance.check_in:
            attendance.check_in = timezone.now()
            attendance.status = 'Present'
            attendance.save()

    return redirect('dashboard')


# Employee Check Out
@login_required(login_url='login')
def check_out(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == 'POST':
        attendance = Attendance.objects.filter(
            employee=employee,
            date=timezone.localdate()
        ).first()

        if attendance and attendance.check_in and not attendance.check_out:
            attendance.check_out = timezone.now()
            attendance.save()

    return redirect('dashboard')


# Monthly Attendance Report
@login_required(login_url='login')
def monthly_report(request):
    month = request.GET.get('month')

    attendances = Attendance.objects.all().order_by('-date')

    if month:
        year, month_number = month.split('-')

        attendances = attendances.filter(
            date__year=year,
            date__month=month_number
        )

    return render(request, 'attendance/monthly_report.html', {
        'attendances': attendances,
        'selected_month': month
    })


# Salary Report
@login_required(login_url='login')
def salary_report(request):
    employees = Employee.objects.all()

    total_salary = sum(
        (employee.salary for employee in employees),
        Decimal('0.00')
    )

    return render(request, 'attendance/salary_report.html', {
        'employees': employees,
        'total_salary': total_salary,
    })



# Employee Profile
@login_required(login_url='login')
def employee_profile(request, id):
    employee = get_object_or_404(Employee, id=id)

    attendances = Attendance.objects.filter(
        employee=employee
    ).order_by('-date')

    present_days = attendances.filter(status='Present').count()
    absent_days = attendances.filter(status='Absent').count()

    total_days = present_days + absent_days

    if total_days > 0:
        attendance_percentage = round(
            (present_days / total_days) * 100, 2
        )
    else:
        attendance_percentage = 0

    return render(request, 'attendance/employee_profile.html', {
        'employee': employee,
        'attendances': attendances,
        'present_days': present_days,
        'absent_days': absent_days,
        'attendance_percentage': attendance_percentage,
    })

# Export Employees to Excel
@login_required(login_url='login')
def export_employees(request):

    employees = Employee.objects.all()

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Employees"

    headers = [
        "Name",
        "Email",
        "Department",
        "Designation",
        "Salary"
    ]

    sheet.append(headers)

    for cell in sheet[1]:
        cell.font = Font(bold=True)

    for employee in employees:
        sheet.append([
            employee.name,
            employee.email,
            employee.department,
            employee.designation,
            float(employee.salary)
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = 'attachment; filename="employees.xlsx"'

    workbook.save(response)

    return response
# Export Attendance to Excel
@login_required(login_url='login')
def export_attendance(request):

    attendances = Attendance.objects.select_related('employee').all()

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Attendance"

    sheet.append([
        "Employee",
        "Date",
        "Check In",
        "Check Out",
        "Status"
    ])

    for attendance in attendances:
        sheet.append([
            attendance.employee.name,
            str(attendance.date),
            str(attendance.check_in or "Not Checked In"),
            str(attendance.check_out or "Not Checked Out"),
            attendance.status
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = 'attachment; filename="attendance.xlsx"'

    workbook.save(response)

    return response
def employee_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        else:
            return render(request, 'attendance/employee_login.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'attendance/employee_login.html') 

@login_required
def employee_dashboard(request):
    employee = Employee.objects.filter(
        email=request.user.email
    ).first()

    if employee is None:
        return render(request, 'attendance/employee_dashboard.html', {
            'error': 'Your employee profile is not linked to this account.'
        })

    attendances = Attendance.objects.filter(
        employee=employee
    ).order_by('-date')

    for item in attendances:
        if item.check_in and item.check_out:
            item.working_hours = item.check_out - item.check_in
        else:
            item.working_hours = None

    return render(request, 'attendance/employee_dashboard.html', {
        'employee': employee,
        'attendances': attendances
    })

@login_required
def employee_check_in(request):
    employee = Employee.objects.filter(email=request.user.email).first()

    if employee and request.method == 'POST':
        today = timezone.localdate()

        attendance, created = Attendance.objects.get_or_create(
            employee=employee,
            date=today,
            defaults={'status': 'Present'}
        )

        if attendance.check_in is None:
            attendance.check_in = timezone.now()
            attendance.status = 'Present'
            attendance.save()

    return redirect('employee_dashboard')


@login_required
def employee_check_out(request):
    employee = Employee.objects.filter(email=request.user.email).first()

    if employee and request.method == 'POST':
        today = timezone.localdate()

        attendance = Attendance.objects.filter(
            employee=employee,
            date=today
        ).first()

        if attendance and attendance.check_in and not attendance.check_out:
            attendance.check_out = timezone.now()
            attendance.save()

    return redirect('employee_dashboard')

@login_required(login_url='login')
def monthly_working_report(request):
    employees = Employee.objects.all()
    report_data = []

    today = timezone.localdate()

    for employee in employees:
        records = Attendance.objects.filter(
            employee=employee,
            date__year=today.year,
            date__month=today.month
        )

        total_seconds = 0

        for record in records:
            if record.check_in and record.check_out:
                duration = record.check_out - record.check_in
                total_seconds += duration.total_seconds()

        total_hours = round(total_seconds / 3600, 2)

        report_data.append({
            'employee': employee,
            'total_hours': total_hours,
            'total_records': records.count()
        })

    return render(
        request,
        'attendance/monthly_working_report.html',
        {'report_data': report_data}
    )

@login_required
def monthly_attendance_summary(request):
    employees = Employee.objects.all()
    summary_data = []
    today = timezone.localdate()

    for employee in employees:
        records = Attendance.objects.filter(
            employee=employee,
            date__year=today.year,
            date__month=today.month
        )

        present_days = records.filter(status='Present').count()
        absent_days = records.filter(status='Absent').count()

        total_seconds = 0
        for record in records:
            if record.check_in and record.check_out:
                total_seconds += (
                    record.check_out - record.check_in
                ).total_seconds()

        summary_data.append({
            'employee': employee,
            'present_days': present_days,
            'absent_days': absent_days,
            'total_hours': round(total_seconds / 3600, 2)
        })

    return render(request, 'attendance/monthly_attendance_summary.html', {
        'summary_data': summary_data
    })

def export_attendance_excel(request):
    import openpyxl

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Monthly Attendance"

    sheet.append([
        "Employee Name",
        "Present Days",
        "Absent Days",
        "Total Working Hours"
    ])

    employees = Employee.objects.all()

    for employee in employees:
        attendances = Attendance.objects.filter(employee=employee)

        present_days = attendances.count()
        absent_days = 0

        total_seconds = 0

        for attendance in attendances:
            if attendance.check_in and attendance.check_out:
                difference = attendance.check_out - attendance.check_in
                total_seconds += difference.total_seconds()

        sheet.append([
            employee.name,
            present_days,
            absent_days,
            round(total_seconds / 3600, 2)
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="attendance_report.xlsx"'

    workbook.save(response)
    return response

def export_attendance_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.pdf"'

    pdf = canvas.Canvas(response)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(150, 800, "Monthly Attendance Report")

    pdf.setFont("Helvetica", 11)

    y = 750

    pdf.drawString(40, y, "Employee Name")
    pdf.drawString(200, y, "Present Days")
    pdf.drawString(320, y, "Absent Days")
    pdf.drawString(430, y, "Working Hours")

    y -= 30

    for employee in Employee.objects.all():
        attendances = Attendance.objects.filter(employee=employee)

        present_days = attendances.count()

        total_seconds = 0

        for attendance in attendances:
            if attendance.check_in and attendance.check_out:
                total_seconds += (
                    attendance.check_out - attendance.check_in
                ).total_seconds()

        pdf.drawString(40, y, employee.name[:20])
        pdf.drawString(220, y, str(present_days))
        pdf.drawString(340, y, "0")
        pdf.drawString(450, y, str(round(total_seconds / 3600, 2)))

        y -= 25

        if y < 50:
            pdf.showPage()
            y = 800

    pdf.save()
    return response

from django.db.models import Count, Q

def employee_performance_report(request):
    employees = Employee.objects.annotate(
        present_days=Count(
            'attendance',
            filter=Q(attendance__status='Present')
        ),
        absent_days=Count(
            'attendance',
            filter=Q(attendance__status='Absent')
        )
    )

    for employee in employees:
        total = employee.present_days + employee.absent_days

        if total > 0:
            employee.attendance_percentage = round(
                (employee.present_days / total) * 100, 2
            )
        else:
            employee.attendance_percentage = 0

    return render(
        request,
        'attendance/employee_performance_report.html',
        {'employees': employees}
    )
