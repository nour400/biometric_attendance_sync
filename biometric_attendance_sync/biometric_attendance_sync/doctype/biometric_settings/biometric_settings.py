# Copyright (c) 2025, QQQ and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import subprocess
import os
import signal
from biometric_attendance_sync.tasks import sync_all_devices

class BiometricSettings(Document):
	def start_script(self):
		try:
			# Check if script is already running
			if self.script_status == 'Running' and self.pid:
				try:
					# Verify if the process actually exists
					os.kill(int(self.pid), 0)
					frappe.msgprint('Script is already running')
					return
				except (ProcessLookupError, ValueError):
					# Process doesn't exist or PID is invalid
					# Continue to start a new one
					pass
				except OSError:
					# Process doesn't exist
					# Continue to start a new one
					pass
			
			# Stop any existing process (cleanup)
			self.stop_script()
			sync_all_devices()

			print(f"\n\n\nsync_all_devices()")

			bench_path = frappe.utils.get_bench_path()
			script_path = os.path.join(frappe.get_app_path('biometric_attendance_sync'), 'zkteco_script', 'erpnext_sync.py')
			print(f"\n\n\nbench_path: {bench_path} script_path: {script_path}")
			command = f"cd {bench_path} && source env/bin/activate && python3 {script_path}"
			print(f"\n\n\ncommand: {command}")

			process = subprocess.Popen(command, shell=True, executable='/bin/bash')
			print(f"\n\n\nprocess: {process}")
			# Update status
			self.script_status = 'Running'
			self.pid = str(process.pid)
			self.last_started = frappe.utils.now()
			self.save()
			
			frappe.msgprint('Script started successfully')
			
		except Exception as e:
			self.script_status = 'Error'
			self.save()
			frappe.throw(f'Failed to start script: {str(e)}')

	def stop_script(self):
		try:
			print(f"\n\n\nstop_script:self.pid {self.pid} ")

			if self.pid:
				try:
					os.kill(int(self.pid), signal.SIGTERM)
				except (ProcessLookupError, ValueError):
					# Process doesn't exist or invalid PID
					pass
				except OSError:
					# Process doesn't exist
					pass
				
				self.script_status = 'Stopped'
				self.pid = ''
				self.save()
				frappe.msgprint('Script stopped successfully')
		except Exception as e:
			# Process might not exist anymore
			self.script_status = 'Stopped'
			self.pid = ''
			self.save()
			print(f"Error stopping script: {e}")

	def check_status(self):
		try:
			if self.pid and self.script_status == 'Running':
				# Check if process is still running
				os.kill(int(self.pid), 0)
				return 'Running'
			else:
				return 'Stopped'
		except:
			self.script_status = 'Stopped'
			self.pid = ''
			self.save()
			return 'Stopped'

@frappe.whitelist()
def start_script():
    doc = frappe.get_single('Biometric Settings')
    doc.start_script()
    return doc.script_status

@frappe.whitelist()
def stop_script():
    doc = frappe.get_single('Biometric Settings')
    doc.stop_script()
    return doc.script_status

@frappe.whitelist()
def get_status():
    doc = frappe.get_single('Biometric Settings')
    status = doc.check_status()
    return status