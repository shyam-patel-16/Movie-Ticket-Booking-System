frappe.msgprint("on_submit called")
import io

import frappe
import qrcode
from frappe.utils.file_manager import save_file


def generate_qr(doc):
    """Generate QR Code and attach to Ticket Booking"""

    movie = frappe.db.get_value(
        "Show",
        doc.show,
        "movie_title"
    ) or "-"

    start_time = frappe.db.get_value(
        "Show",
        doc.show,
        "start_time"
    ) or "-"

    seats = ", ".join(
        [d.seat_label for d in doc.seats]
    ) if doc.seats else "-"

    qr_text = f"""
Booking ID : {doc.name}
Movie : {movie}
Customer : {doc.customer_name}
Seats : {seats}
Theater : {doc.theater}
Screen : {doc.screen}
Date : {doc.show_date}
Time : {start_time}
Amount : ₹ {doc.total_amount}
"""

    img = qrcode.make(qr_text)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")

    return save_file(
        f"{doc.name}_QR.png",
        buffer.getvalue(),
        doc.doctype,
        doc.name,
        is_private=0
    )


def after_insert(doc, method=None):
    """Booking Received Email"""

    expiry = frappe.db.get_single_value(
        "Booking Configuration",
        "booking_expiry_minutes"
    ) or 15

    movie = frappe.db.get_value(
        "Show",
        doc.show,
        "movie_title"
    ) or "-"

    try:
        frappe.sendmail(
            recipients=[doc.customer_email],
            subject="Booking Received",
            message=f"""
<h3>Booking Received</h3>

<p>Your booking <b>{doc.name}</b> has been received.</p>

<table border="1" cellpadding="6">
<tr>
<td>Movie</td>
<td>{movie}</td>
</tr>

<tr>
<td>Booking ID</td>
<td>{doc.name}</td>
</tr>

<tr>
<td>Complete Payment Within</td>
<td>{expiry} Minutes</td>
</tr>
</table>
"""
        )

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Booking Received Email Failed"
        )


def on_submit(doc, method=None):
    """Generate QR and Send Confirmation Email"""

    movie = frappe.db.get_value(
        "Show",
        doc.show,
        "movie_title"
    ) or "-"

    start_time = frappe.db.get_value(
        "Show",
        doc.show,
        "start_time"
    ) or "-"

    seats = ", ".join(
        [d.seat_label for d in doc.seats]
    ) if doc.seats else "-"

    qr_file = generate_qr(doc)

    try:

        frappe.sendmail(

            recipients=[doc.customer_email],

            subject="Booking Confirmed",

            message=f"""
<h2>Booking Confirmed</h2>

<table border="1" cellpadding="6">

<tr>
<td>Booking ID</td>
<td>{doc.name}</td>
</tr>

<tr>
<td>Movie</td>
<td>{movie}</td>
</tr>

<tr>
<td>Theater</td>
<td>{doc.theater}</td>
</tr>

<tr>
<td>Screen</td>
<td>{doc.screen}</td>
</tr>

<tr>
<td>Seats</td>
<td>{seats}</td>
</tr>

<tr>
<td>Total Amount</td>
<td>₹ {doc.total_amount}</td>
</tr>

<tr>
<td>Show Date</td>
<td>{doc.show_date}</td>
</tr>

<tr>
<td>Show Time</td>
<td>{start_time}</td>
</tr>

</table>

<br><br>

<p>Your QR Code has been attached with this booking.</p>
""",

            attachments=[
                {
                    "fname": f"{doc.name}_QR.png",
                    "fcontent": qr_file.get_content(),
                }
            ]

        )

    except Exception:

        frappe.log_error(
            frappe.get_traceback(),
            "Booking Confirmation Email Failed"
        )