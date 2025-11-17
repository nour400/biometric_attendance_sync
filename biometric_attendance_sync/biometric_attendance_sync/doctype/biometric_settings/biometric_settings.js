// Copyright (c) 2025, QQQ and contributors
// For license information, please see license.txt

frappe.ui.form.on("Biometric Settings", {
    refresh: function(frm) {
        frm.add_custom_button(__('Start sync process'), function() {
            frappe.call({
                method: 'biometric_attendance_sync.api.start_script',
                callback: function(r) {
                    frm.reload_doc();
                    frappe.show_alert({message: __('Script started'), indicator:'green'});
                }
            });
        }).addClass('btn-primary');

        frm.add_custom_button(__('Stop sync process'), function() {
            frappe.call({
                method: 'biometric_attendance_sync.api.stop_script',
                callback: function(r) {
                    frm.reload_doc();
                    frappe.show_alert({message: __('Script stopped'), indicator:'red'});
                }
            });
        }).addClass('btn-danger');

        // Add status field
        if(!frm.fields_dict.script_status) {
            frm.add_custom_field('script_status', {
                fieldname: 'script_status',
                fieldtype: 'Data',
                read_only: 1,
                label: __('Script Status')
            });
        }

        // Update status periodically
        // setInterval(function() {
        //     frappe.call({
        //         method: 'biometric_attendance_sync.api.get_status',
        //         callback: function(r) {
        //             if(frm.fields_dict.script_status) {
        //                 frm.set_value('script_status', r.message);
        //             }
        //         }
        //     });
        // }, 60000); // Check every 5 seconds
    }
});
