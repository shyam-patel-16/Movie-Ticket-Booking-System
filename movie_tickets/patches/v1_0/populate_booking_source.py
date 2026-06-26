import frappe


def execute():

    bookings = frappe.get_all(
        "Ticket Booking",
        filters={
            "booking_source": [
                "in",
                ["", None]
            ]
        },
        pluck="name"
    )

    for booking in bookings:

        frappe.db.set_value(
            "Ticket Booking",
            booking,
            "booking_source",
            "Counter"
        )

    frappe.db.commit()