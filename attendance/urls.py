from . import views
from django.urls import path

urlpatterns = [
    path('', views.login_page, name='login'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('add-employee/', views.add_employee, name='add_employee'),

    path('edit-employee/<int:id>/', views.edit_employee, name='edit_employee'),

    path('delete-employee/<int:id>/', views.delete_employee, name='delete_employee'),

    path('mark-attendance/<int:id>/', views.mark_attendance, name='mark_attendance'),

    path('check-in/<int:id>/', views.check_in, name='check_in'),

    path('check-out/<int:id>/', views.check_out, name='check_out'),
    path('monthly-report/', views.monthly_report, name='monthly_report'),
    path('employee/<int:id>/', views.employee_profile, name='employee_profile'),
    path('logout/', views.logout_page, name='logout'),
    path('salary-report/', views.salary_report, name='salary_report'),
    path('export-employees/', views.export_employees, name='export_employees'),
    path('export-attendance/', views.export_attendance, name='export_attendance'),
    path('export-attendance/', views.export_attendance, name='export_attendance_excel'),
    path('employee-login/', views.employee_login, name='employee_login'),
    path('employee-dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('employee-check-in/', views.employee_check_in, name='employee_check_in'),

    path('employee-check-out/', views.employee_check_out, name='employee_check_out'),
    path(
    'monthly-working-report/',
    views.monthly_working_report,
    name='monthly_working_report'
),
path(
    'monthly-attendance-summary/',
    views.monthly_attendance_summary,
    name='monthly_attendance_summary'
),
path('export-attendance-pdf/', views.export_attendance_pdf, name='export_attendance_pdf'),
path(
    'employee-performance/',
    views.employee_performance_report,
    name='employee_performance_report'
),
path(
    'export-attendance-pdf/',
    views.export_attendance_pdf,
    name='export_attendance_pdf'
),]