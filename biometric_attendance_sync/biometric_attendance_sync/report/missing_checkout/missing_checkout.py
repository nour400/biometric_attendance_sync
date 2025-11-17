# Copyright (c) 2025, QQQ and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import getdate

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {
            "label": _("Employee"),
            "fieldname": "employee",
            "fieldtype": "Link",
            "options": "Employee",
            "width": 120
        },
        {
            "label": _("Employee Name"),
            "fieldname": "employee_name",
            "fieldtype": "Data",
            "width": 150
        },
        {
            "label": _("Attendance Date"),
            "fieldname": "attendance_date",
            "fieldtype": "Date",
            "width": 120
        },
        {
            "label": _("Check In Time"),
            "fieldname": "in_time",
            "fieldtype": "Datetime",
            "width": 150
        },
        {
            "label": _("Check Out Time"),
            "fieldname": "out_time",
            "fieldtype": "Datetime",
            "width": 150
        },
        {
            "label": _("Status"),
            "fieldname": "status",
            "fieldtype": "Data",
            "width": 120
        },
        {
            "label": _("Missing"),
            "fieldname": "missing_field",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Actions"),
            "fieldname": "actions",
            "fieldtype": "Data",
            "width": 120
        }
    ]

def get_data(filters=None):
    conditions = ["att.docstatus = 1"]
    
    # Default to show all records if no filters are applied
    if filters:
        # Month and year filtering - handle cases where only one is selected
        month = filters.get("month")
        year = filters.get("year")
        
        if month and year:
            month_num = get_month_number(month)
            conditions.append(f"MONTH(att.attendance_date) = {month_num}")
            conditions.append(f"YEAR(att.attendance_date) = {year}")
        elif year:  # Only year is selected
            conditions.append(f"YEAR(att.attendance_date) = {year}")
        elif month:  # Only month is selected (use current year)
            month_num = get_month_number(month)
            current_year = get_current_year()
            conditions.append(f"MONTH(att.attendance_date) = {month_num}")
            conditions.append(f"YEAR(att.attendance_date) = {current_year}")
        
        if filters.get("employee"):
            conditions.append(f"att.employee = '{filters.get('employee')}'")
        
        # Filter by missing type
        missing_type = filters.get("missing_type", "All")
        if missing_type == "Check In":
            conditions.append("(att.in_time IS NULL OR att.in_time = '') AND (att.out_time IS NOT NULL AND att.out_time != '')")
        elif missing_type == "Check Out":
            conditions.append("(att.out_time IS NULL OR att.out_time = '') AND (att.in_time IS NOT NULL AND att.in_time != '')")
        elif missing_type == "Both":
            conditions.append("(att.in_time IS NULL OR att.in_time = '') AND (att.out_time IS NULL OR att.out_time = '')")
        else:  # All - show any missing check-in or check-out
            conditions.append("((att.in_time IS NULL OR att.in_time = '') OR (att.out_time IS NULL OR att.out_time = ''))")
    else:
        # Show all records with missing check-in/check-out when no filters
        conditions.append("((att.in_time IS NULL OR att.in_time = '') OR (att.out_time IS NULL OR att.out_time = ''))")
    
    where_clause = " AND ".join(conditions)
    
    query = f"""
        SELECT 
            att.name,
            att.employee,
            att.employee_name,
            att.attendance_date,
            att.in_time,
            att.out_time,
            att.status,
            CASE 
                WHEN (att.in_time IS NULL OR att.in_time = '') AND (att.out_time IS NOT NULL AND att.out_time != '') THEN 'Check In'
                WHEN (att.out_time IS NULL OR att.out_time = '') AND (att.in_time IS NOT NULL AND att.in_time != '') THEN 'Check Out'
                WHEN (att.in_time IS NULL OR att.in_time = '') AND (att.out_time IS NULL OR att.out_time = '') THEN 'Both'
            END as missing_field
        FROM 
            `tabAttendance` att
        WHERE 
            {where_clause}
        ORDER BY 
            att.attendance_date DESC, att.employee
    """
    
    data = frappe.db.sql(query, as_dict=True)
    
    # Add actions column with clickable links
    for row in data:
        row['actions'] = f'<a href="/app/attendance/{row["name"]}" class="btn btn-xs btn-default" target="_blank">Open Record</a>'
    
    return data

def get_month_number(month_name):
    """Convert month name to month number"""
    months = {
        "January": 1, "February": 2, "March": 3, "April": 4,
        "May": 5, "June": 6, "July": 7, "August": 8,
        "September": 9, "October": 10, "November": 11, "December": 12
    }
    return months.get(month_name, 1)

def get_current_year():
    """Get current year"""
    from datetime import datetime
    return str(datetime.now().year)

# Remove the formatter functions since they might cause issues
# and handle the link generation in get_data instead
