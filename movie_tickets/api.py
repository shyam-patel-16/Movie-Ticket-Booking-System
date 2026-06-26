# movie_tickets/api.py

import frappe

@frappe.whitelist()
def send_booking_confirmation(booking_name):

    booking = frappe.get_doc(
        "Ticket Booking",
        booking_name
    )

    seats = ", ".join(
        [d.seat_number for d in booking.booked_seats]
    )

    html = f"""
    <h2>Booking Confirmation</h2>
    <p><b>Booking ID:</b> {booking.name}</p>
    <p><b>Seats:</b> {seats}</p>
    <p><b>Amount:</b> ₹{booking.total_amount}</p>
    """

    frappe.sendmail(
        recipients=[booking.customer_email],
        subject="Movie Ticket Booking Confirmation",
        message=html
    )

    return {"success": True}

show = frappe.get_doc("Show", show_name)
screen = frappe.get_doc("Screen", show.screen)

rows = screen.total_rows
seats_per_row = screen.seats_per_row

booked_seats = []

bookings = frappe.get_all(
    "Ticket Booking",
    filters={
        "show": show_name,
        "booking_status": ["in", ["Pending", "Confirmed"]]
    },
    pluck="name"
)

for booking in bookings:
    seats = frappe.get_all(
        "Booked Seat",
        filters={"parent": booking},
        fields=["seat_number"]
    )

    booked_seats.extend(
        [d.seat_number for d in seats]
    )

seat_grid = []

for r in range(rows):

    row_letter = chr(65 + r)
    row_data = []

    for c in range(1, seats_per_row + 1):

        seat = f"{row_letter}-{c}"

        row_data.append({
            "seat_label": seat,
            "status":
                "booked"
                if seat in booked_seats
                else "available"
        })

    seat_grid.append(row_data)

return {
    "rows": rows,
    "seats_per_row": seats_per_row,
    "seats": seat_grid
}

@frappe.whitelist(allow_guest=False)
def create_booking(
show,
customer_name,
customer_email,
customer_phone,
seats
):

if isinstance(seats, str):
    seats = json.loads(seats)

show_doc = frappe.get_doc("Show", show)

frappe.lock_doc("Show", show)

already_booked = []

bookings = frappe.get_all(
    "Ticket Booking",
    filters={
        "show": show,
        "booking_status": ["in", ["Pending", "Confirmed"]]
    },
    pluck="name"
)

for booking in bookings:

    booked = frappe.get_all(
        "Booked Seat",
        filters={"parent": booking},
        fields=["seat_number"]
    )

    already_booked.extend(
        [x.seat_number for x in booked]
    )

for seat in seats:

    if seat in already_booked:
        frappe.throw(
            _("Seat {0} already booked").format(seat)
        )

booking = frappe.new_doc(
    "Ticket Booking"
)

booking.show = show
booking.customer_name = customer_name
booking.customer_email = customer_email
booking.customer_phone = customer_phone
booking.booking_status = "Pending"

total_amount = 0

for seat in seats:

    booking.append(
        "booked_seats",
        {
            "seat_number": seat,
            "price": show_doc.ticket_price
        }
    )

    total_amount += show_doc.ticket_price

booking.total_amount = total_amount

booking.insert(ignore_permissions=True)

frappe.db.commit()

return {
    "success": True,
    "booking_name": booking.name,
    "total_amount": total_amount,
    "message":
        "Booking created. Complete payment within 15 minutes."
}


@frappe.whitelist(allow_guest=True)
def get_shows_for_movie(
movie,
city=None,
date=None
):


filters = {
    "movie": movie,
    "show_status": "Scheduled"
}

if date:
    filters["show_date"] = date

shows = frappe.get_all(
    "Show",
    filters=filters,
    fields=[
        "name",
        "theater",
        "screen",
        "screen_type",
        "show_date",
        "start_time",
        "ticket_price",
        "available_seats"
    ]
)

if city:
    filtered = []

    for s in shows:

        theater_city = frappe.db.get_value(
            "Theater",
            s.theater,
            "city"
        )

        if theater_city == city:
            filtered.append(s)

    shows = filtered

return [
    {
        "show_name": s.name,
        "theater": s.theater,
        "screen": s.screen,
        "screen_type": s.screen_type,
        "show_date": s.show_date,
        "start_time": s.start_time,
        "ticket_price": s.ticket_price,
        "available_seats": s.available_seats
    }
    for s in shows
]


@frappe.whitelist()
def send_booking_confirmation(
booking_name
):


booking = frappe.get_doc(
    "Ticket Booking",
    booking_name
)

seats = ", ".join(
    [d.seat_number for d in booking.booked_seats]
)

html = f"""
<h2>Booking Confirmation</h2>

<p><b>Booking ID:</b> {booking.name}</p>
<p><b>Movie:</b> {booking.movie_title}</p>
<p><b>Theater:</b> {booking.theater}</p>
<p><b>Screen:</b> {booking.screen}</p>
<p><b>Show Time:</b> {booking.start_time}</p>
<p><b>Seats:</b> {seats}</p>
<p><b>Amount:</b> ₹{booking.total_amount}</p>
"""

frappe.sendmail(
    recipients=[booking.customer_email],
    subject="Movie Ticket Booking Confirmation",
    message=html
)

return {
    "success": True
}


@frappe.whitelist()
def get_revenue_summary(
theater=None,
from_date=None,
to_date=None
):


conditions = ""
values = {}

if theater:
    conditions += " and s.theater = %(theater)s "
    values["theater"] = theater

if from_date:
    conditions += " and s.show_date >= %(from_date)s "
    values["from_date"] = from_date

if to_date:
    conditions += " and s.show_date <= %(to_date)s "
    values["to_date"] = to_date

revenue = frappe.db.sql(
    f"""
    select
        count(distinct tb.name) as total_bookings,
        sum(tb.total_amount) as total_revenue,
        count(bs.name) as total_seats_sold
    from `tabTicket Booking` tb
    left join `tabBooked Seat` bs
        on bs.parent = tb.name
    left join `tabShow` s
        on s.name = tb.show
    where tb.docstatus = 1
    {conditions}
    """,
    values,
    as_dict=True
)[0]

top_movie = frappe.db.sql(
    f"""
    select
        s.movie_title,
        sum(tb.total_amount) revenue
    from `tabTicket Booking` tb
    join `tabShow` s
        on s.name = tb.show
    where tb.docstatus = 1
    {conditions}
    group by s.movie_title
    order by revenue desc
    limit 1
    """,
    values,
    as_dict=True
)

return {
    "total_bookings":
        revenue.total_bookings or 0,

    "total_revenue":
        revenue.total_revenue or 0,

    "total_seats_sold":
        revenue.total_seats_sold or 0,

    "avg_occupancy_pct": 0,

    "top_movie":
        top_movie[0].movie_title
        if top_movie else ""
}

import frappe

@frappe.whitelist()
def get_booked_seats(show):

    seats = frappe.db.sql("""
        SELECT bs.seat_label
        FROM `tabBooked Seat` bs
        INNER JOIN `tabTicket Booking` tb
            ON tb.name = bs.parent
        WHERE tb.show=%s
        AND tb.booking_status IN ('Pending','Confirmed')
    """, (show,), as_dict=True)

    return [d.seat_label for d in seats]