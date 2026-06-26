import frappe


def execute():

    shows = frappe.get_all(
        "Show",
        fields=[
            "name",
            "total_seats"
        ]
    )

    for show in shows:

        bookings = frappe.get_all(
            "Ticket Booking",
            filters={
                "show": show.name,
                "booking_status": "Confirmed"
            },
            fields=[
                "number_of_seats"
            ]
        )

        booked = sum(
            (booking.number_of_seats or 0)
            for booking in bookings
        )

        available = max(
            (show.total_seats or 0) - booked,
            0
        )

        frappe.db.set_value(
            "Show",
            show.name,
            {
                "booked_seats": booked,
                "available_seats": available
            }
        )

    frappe.db.commit()