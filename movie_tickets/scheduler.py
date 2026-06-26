import frappe
from frappe.utils import (
    now_datetime,
    add_to_date,
    getdate,
    nowtime,
    today,
)


def auto_expire_unpaid_bookings():
    settings = frappe.get_single("Cinema Settings")
    expiry_minutes = settings.booking_expiry_minutes

    expiry_time = add_to_date(
        now_datetime(),
        minutes=-expiry_minutes
    )

    bookings = frappe.get_all(
        "Ticket Booking",
        filters={
            "booking_status": "Pending",
            "payment_status": "Unpaid"
        },
        fields=[
            "name",
            "show"
        ]
    )

    for booking in bookings:
        booking_doc = frappe.get_doc(
            "Ticket Booking",
            booking.name
        )

        if booking_doc.booking_time <= expiry_time:

            booking_doc.db_set(
                "booking_status",
                "Expired"
            )

            if booking.show:

                show = frappe.get_doc(
                    "Show",
                    booking.show
                )

                seats = booking_doc.number_of_tickets or 0

                show.booked_seats = max(
                    0,
                    (show.booked_seats or 0) - seats
                )

                show.available_seats = (
                    (show.available_seats or 0) + seats
                )

                show.save(ignore_permissions=True)

    frappe.db.commit()


def update_movie_status():

    today_date = getdate()

    movies = frappe.get_all(
        "Movie",
        fields=[
            "name",
            "release_date",
            "end_date"
        ]
    )

    for movie in movies:

        status = "Coming Soon"

        if movie.release_date and movie.release_date <= today_date:
            status = "Now Showing"

        if movie.end_date and movie.end_date < today_date:
            status = "Ended"

        frappe.db.set_value(
            "Movie",
            movie.name,
            "movie_status",
            status
        )

    frappe.db.commit()


def update_show_status():

    today_date = getdate()
    current_time = nowtime()

    shows = frappe.get_all(
        "Show",
        fields=[
            "name",
            "show_date",
            "start_time",
            "end_time"
        ]
    )

    for show in shows:

        status = "Scheduled"

        if show.show_date < today_date:
            status = "Completed"

        elif show.show_date == today_date:

            if current_time >= str(show.end_time):
                status = "Completed"

            elif (
                current_time >= str(show.start_time)
                and current_time < str(show.end_time)
            ):
                status = "Now Playing"

        frappe.db.set_value(
            "Show",
            show.name,
            "show_status",
            status
        )

    frappe.db.commit()


def daily_revenue_digest():

    bookings = frappe.get_all(
        "Ticket Booking",
        filters={
            "booking_date": today(),
            "payment_status": "Paid"
        },
        fields=[
            "movie",
            "total_amount"
        ]
    )

    total_bookings = len(bookings)

    revenue = 0

    movie_count = {}

    for booking in bookings:

        revenue += booking.total_amount or 0

        movie_count.setdefault(
            booking.movie,
            0
        )

        movie_count[booking.movie] += 1

    top_movie = "-"

    if movie_count:
        top_movie = max(
            movie_count,
            key=movie_count.get
        )

    html = f"""
    <h3>Daily Revenue Report</h3>

    <table border="1" cellpadding="6">

        <tr>
            <td>Total Bookings</td>
            <td>{total_bookings}</td>
        </tr>

        <tr>
            <td>Total Revenue</td>
            <td>₹ {revenue}</td>
        </tr>

        <tr>
            <td>Top Movie</td>
            <td>{top_movie}</td>
        </tr>

    </table>
    """

    managers = frappe.get_all(
        "User",
        filters={
            "role_profile_name": "Cinema Manager",
            "enabled": 1
        },
        pluck="email"
    )

    if managers:
        frappe.sendmail(
            recipients=managers,
            subject="Daily Revenue Digest",
            message=html
        )

    frappe.db.commit()