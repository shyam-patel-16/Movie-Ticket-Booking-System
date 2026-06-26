import frappe

def get_context(context):

    if frappe.session.user == "Guest":
        frappe.throw("Please Login")

    context.bookings = frappe.get_all(
        "Ticket Booking",
        filters={
            "booked_by": frappe.session.user
        },
        fields=[
            "name",
            "movie_title",
            "show_date",
            "total_amount",
            "booking_status"
        ]
    )

    return context