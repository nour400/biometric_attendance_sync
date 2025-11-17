import frappe
import json
import os
from frappe.utils import get_site_path
import os

def get_zkteco_script_path():
    app_path = frappe.get_app_path("biometric_attendance_sync")    
    zkteco_script_path = os.path.join(app_path, "zkteco_script")    
    return zkteco_script_path

def get_existing_api_credentials(user_email):
    """
    Retrieves API key and checks for API secret existence for a given user.
    Does NOT generate new credentials if missing.
    """
    try:
        user = frappe.get_doc('User', user_email)
        
        credentials = {}
        
        if user.api_key:
            credentials['api_key'] = user.api_key
        else:
            credentials['api_key'] = None
        
        if user.api_secret:
            credentials['api_secret_exists'] = True
            api_secret= user.get_password(fieldname='api_secret')

            credentials['api_secret'] = api_secret
        else:
            credentials['api_secret_exists'] = False
            credentials['api_secret'] = "No API secret set."
        
        return credentials
    
    except frappe.DoesNotExistError:
        return f"User '{user_email}' does not exist."
    except frappe.PermissionError:
        return "Permission denied: You do not have access to this user's data."
    except Exception as e:
        return f"Error: {str(e)}"



def sync_all_devices():
    credentials = get_existing_api_credentials("biometric_sync_user@example.com")
    if isinstance(credentials, dict):
        biometric_sync_api_key = credentials.get('api_key', 'Not set')
        biometric_sync_api_secret = credentials.get('api_secret', False)

    settings = frappe.get_single("Biometric Settings")

#TODO::make it daynamic
    config = {
        "ERPNEXT_API_KEY": biometric_sync_api_key,
        "ERPNEXT_API_SECRET": biometric_sync_api_secret,
        "ERPNEXT_URL": frappe.utils.get_url(),
        "ERPNEXT_VERSION": settings.erpnext_version,
        "IMPORT_START_DATE": settings.import_start_date,
        "PULL_FREQUENCY":settings.pull_frequency,
        "LOGS_DIRECTORY": settings.logs_directory,
        
        "devices": [],
        "shift_type_device_mapping":[]
    }

    config["devices"].append({
        "device_id": settings.device_id,
        "ip": settings.ip_address,
        "punch_direction": settings.punch_direction,  
        "clear_from_device_on_fetch": False, #TODO::getit from settings
        "latitude": settings.latitude,
        "longitude": settings.longitude
    })
    # TODO::GET all realted shift for shift doctype and do this foreach one
    shift_names = [shift['name'] for shift in frappe.get_all('Shift Type', fields=['name'])]

    config["shift_type_device_mapping"].append({
        'shift_type_name': shift_names, 'related_device_id': [settings.device_id]
    })





    # Write config file
    zkteco_path = get_zkteco_script_path()
    config_path = f"{zkteco_path}/local_config.py"
    print(f"config_path: {config_path}")

    with open(config_path, "w") as f:
        for key, value in config.items():
            f.write(f"{key} = {repr(value)}\n")
