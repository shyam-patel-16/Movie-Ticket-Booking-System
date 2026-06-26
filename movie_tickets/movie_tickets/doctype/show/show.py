# Copyright (c) 2026, Rajesh Kumar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today, now_datetime, add_days
from datetime import datetime, timedelta


class Show(Document):

    def before_insert(self):
        screen_data = frappe.db.get_value(
            "Screen",
            self.screen,
            ["total_seats", "base_price"],
            as_dict=True,
        )

        if screen_data:
            self.available_seats = screen_data.total_seats

            if not self.ticket_price:
                self.ticket_price = screen_data.base_price

        self.calculate_end_time()

    def validate(self):
        config = frappe.get_single("Booking Configuration")
        open_days = config.booking_open_days_before or 7

        # Show date cannot be in past
        if getdate(self.show_date) < getdate(today()):
            frappe.throw("Show Date cannot be in the past.")

        # Advance booking limit
        max_allowed_date = add_days(today(), open_days)

        if getdate(self.show_date) > getdate(max_allowed_date):
            frappe.throw(
                f"Cannot schedule show beyond {open_days} days from today. "
                f"Maximum allowed date is {max_allowed_date}."
            )

        # Movie Status
        movie_status = frappe.db.get_value(
            "Movie",
            self.movie,
            "movie_status"
        )

        if movie_status == "Ended":
            frappe.throw("Movie has already ended.")

        self.calculate_end_time()
        self.check_showtime_conflict()

    def on_update(self):
        if self.show_status == "Cancelled":
            self.cancel_associated_bookings()

    def calculate_end_time(self):
        if not self.movie or not self.start_time:
            return

        duration = (
            frappe.db.get_value(
                "Movie",
                self.movie,
                "duration_minutes"
            )
            or 0
        )

        try:
            start_dt = datetime.strptime(
                str(self.start_time),
                "%H:%M:%S"
            )
        except ValueError:
            start_dt = datetime.strptime(
                str(self.start_time),
                "%H:%M"
            )

        end_dt = start_dt + timedelta(minutes=int(duration))

        self.end_time = end_dt.strftime("%H:%M:%S")

    def check_showtime_conflict(self):

        existing_shows = frappe.get_all(
            "Show",
            filters={
                "screen": self.screen,
                "show_date": self.show_date,
                "name": ["!=", self.name],
                "show_status": ["!=", "Cancelled"],
            },
            fields=[
                "name",
                "start_time",
                "end_time",
            ],
        )

        curr_start = str(self.start_time)
        curr_end = str(self.end_time)

        for show in existing_shows:

            ex_start = str(show.start_time)
            ex_end = str(show.end_time)

            if curr_start < ex_end and curr_end > ex_start:

                frappe.throw(
                    f"Screen {self.screen} already has another show "
                    f"scheduled from {ex_start} to {ex_end}."
                )

    def cancel_associated_bookings(self):

        bookings = frappe.get_all(
            "Ticket Booking",
            filters={
                "show": self.name,
                "booking_status": [
                    "in",
                    ["Pending", "Confirmed"],
                ],
            },
            fields=["name"],
        )

        for booking in bookings:

            booking_doc = frappe.get_doc(
                "Ticket Booking",
                booking.name,
            )

            booking_doc.booking_status = "Cancelled"

            if hasattr(booking_doc, "refund_amount"):
                booking_doc.refund_amount = booking_doc.total_amount

            if hasattr(booking_doc, "cancellation_reason"):
                booking_doc.cancellation_reason = "Show Cancelled"

            if hasattr(booking_doc, "cancellation_time"):
                booking_doc.cancellation_time = now_datetime()

            booking_doc.save(ignore_permissions=True)