// Copyright (c) 2026, shyam and contributors
// For license information, please see license.txt

frappe.ui.form.on("Show", {
    // ૧. જ્યારે સ્ક્રીન બદલાય ત્યારે બેઝ પ્રાઈઝ સેટ કરવા માટે
    screen(frm) {
        if (!frm.doc.screen) return;

        frappe.db.get_value("Screen", frm.doc.screen, "base_price")
            .then(r => {
                if (r && r.message) {
                    frm.set_value("ticket_price", r.message.base_price);
                }
            });
    },

    // ૨. જ્યારે મુવી સિલેક્ટ થાય ત્યારે તેની ડ્યુરેશન લાવીને એન્ડ ટાઈમ ગણવા માટે
    movie(frm) {
        if (!frm.doc.movie || !frm.doc.start_time) return;

        frappe.db.get_doc("Movie", frm.doc.movie)
            .then(movie => {
                frappe.msgprint(`Duration: ${movie.duration_minutes} Minutes`);

                // એન્ડ ટાઈમની ગણતરી
                let end = moment(frm.doc.start_time, "HH:mm:ss")
                    .add(movie.duration_minutes, "minutes")
                    .format("HH:mm:ss");

                frm.set_value("end_time", end);
            });
    },

    // ૩. જ્યારે સ્ટાર્ટ ટાઈમ બદલાય ત્યારે પણ એન્ડ ટાઈમ અપડેટ થવો જોઈએ
    start_time(frm) {
        if (frm.doc.movie && frm.doc.start_time) {
            frm.trigger("movie"); 
        }
    },

    // ૪. ફોર્મ લોડ (Refresh) થાય ત્યારે બટન અને ડેશબોર્ડ ઇન્ડિકેટર બતાવવા માટે
    refresh(frm) {
        // કસ્ટમ બટન એડ કરવા માટે
        frm.add_custom_button("View Bookings", () => {
            frappe.set_route("List", "Ticket Booking", {
                show: frm.doc.name
            });
        });

        // ડેશબોર્ડ ઇન્ડિકેટર્સ (સીટોની ગણતરી) - નવો રેકોર્ડ હોય ત્યારે એરર ન આવે એટલે '&& !frm.doc.__islocal' ઉમેર્યું છે
        if (frm.doc.total_seats && !frm.doc.__islocal) {
            let booked = frm.doc.total_seats - (frm.doc.available_seats || 0);
            let occupancy = (booked / frm.doc.total_seats) * 100;

            // અહીંયાથી એ ખોટું ફંક્શન હટાવી દીધું છે

            frm.dashboard.add_indicator(`Booked: ${booked}`, "blue");
            frm.dashboard.add_indicator(`Available: ${frm.doc.available_seats || 0}`, "green");

            let color = "orange";
            if (occupancy >= 100) color = "red";

            frm.dashboard.add_indicator(`Occupancy ${occupancy.toFixed(1)}%`, color);
        }
    }
});