import frappe
from frappe.utils import random_string

def after_install():
    create_sync_user()

import frappe
from frappe.core.doctype.user.user import generate_keys

def create_sync_user():
    # Create user for biometric sync
    user_email = "biometric_sync_user@example.com"
    
    if not frappe.db.exists("User", user_email):
        user = frappe.get_doc({
            "doctype": "User",
            "email": user_email,
            "first_name": "Biometric",
            "last_name": "Sync User",
            "enabled": 1,
            "user_type": "System User",
            "roles": [{
                "role": "HR Check-in Assistant"
            }]
        })
        user.insert(ignore_permissions=True)
        
        api_secret = generate_keys(user_email)
        
        
        user.reload() 
        api_key = user.api_key
        

        frappe.conf.biometric_sync_api_key = api_key
        frappe.conf.biometric_sync_api_secret = api_secret
        
        frappe.db.commit()
        
        frappe.msgprint(f"Biometric sync user created with API Key: {api_key}")
    else:
        # User already exists, just ensure they have the HR User role
        user = frappe.get_doc("User", user_email)
        
        has_hr_role = any(role.role == "HR User" for role in user.get("roles"))
        
        if not has_hr_role:
            user.append("roles", {
                "role": "HR Check-in Assistant"
            })
            user.save(ignore_permissions=True)
            frappe.db.commit()
            
        if not user.api_key:
            api_secret = generate_keys(user_email)
            user.reload()
            api_key = user.api_key
            
            frappe.conf.biometric_sync_api_key = api_key
            frappe.conf.biometric_sync_api_secret = api_secret
            
            frappe.db.commit()

