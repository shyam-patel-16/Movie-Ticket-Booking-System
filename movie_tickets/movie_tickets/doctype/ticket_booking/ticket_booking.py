# Copyright (c) 2026, Rajesh Kumar and contributors
# For license information, please see license.txt

import re

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime, get_datetime


class TicketBooking(Document):

    def validate(self):
        self.validate_booking()

    def validate_booking(self):
        # Booking Configuration
        config = frappe.get_single("Booking Configuration")

        # ----------------------------
        # Show Validation
        # ----------------------------
        show_data = frappe.db.get_value(
            "Show",
            self.show,
            [
                "show_status",
                "ticket_price",
                "screen",
                "available_seats",
            ],
            as_dict=True,
        )

        if not show_data:
            frappe.throw(_("Invalid Show Selected."))

        if show_data.show_status not in ["Scheduled", "Now Playing"]:
            frappe.throw(
                _("Cannot book tickets for a {0} show.").format(
                    show_data.show_status
                )
            )

        # ----------------------------
        # Seat Count
        # ----------------------------
        self.number_of_seats = len(self.seats or [])

        max_seats = config.max_seats_per_booking or 10

        if self.number_of_seats < 1:
            frappe.throw(_("Please select at least one seat."))

        if self.number_of_seats > max_seats:
            frappe.throw(
                _("Maximum {0} seats allowed in one booking.").format(
                    max_seats
                )
            )

        if self.number_of_seats > (show_data.available_seats or 0):
            frappe.throw(_("Not enough seats available."))

        # ----------------------------
        # Ticket Price
        # ----------------------------
        self.price_per_seat = show_data.ticket_price or 0
        self.total_amount = self.price_per_seat * self.number_of_seats

        # ----------------------------
        # Screen Validation
        # ----------------------------
        screen = frappe.get_doc("Screen", show_data.screen)

        used = set()

        for seat in self.seats:

            if not seat.seat_label:
                frappe.throw(_("Seat Label is required."))

            if seat.seat_label in used:
                frappe.throw(
                    _("Duplicate Seat {0}").format(
                        seat.seat_label
                    )
                )

            used.add(seat.seat_label)

            if not re.match(r"^[A-Z]-\d+$", seat.seat_label):
                frappe.throw(
                    _("Invalid Seat Format : {0}").format(
                        seat.seat_label
                    )
                )

            row_no = ord(seat.row_letter.upper()) - ord("A") + 1

            if row_no > screen.seat_rows:
                frappe.throw(
                    _("Seat Row {0} not available").format(
                        seat.row_letter
                    )
                )

            if seat.seat_number > screen.seats_per_row:
                frappe.throw(
                    _("Seat Number {0} not available").format(
                        seat.seat_number
                    )
                )

            # seat price
            if not seat.seat_price:
                seat.seat_price = self.price_per_seat

            # already booked?
            booked = frappe.db.sql(
                """
                SELECT child.name
                FROM `tabBooked Seat` child
                INNER JOIN `tabTicket Booking` parent
                ON parent.name = child.parent
                WHERE
                    parent.show=%s
                    AND parent.booking_status IN
                    ('Pending','Confirmed')
                    AND child.seat_label=%s
                    AND parent.name!=%s
                """,
                (
                    self.show,
                    seat.seat_label,
                    self.name or "",
                ),
            )

            if booked:
                frappe.throw(
                    _("Seat {0} is already booked.").format(
                        seat.seat_label
                    )
                )

    # -----------------------------------------------------

    def before_insert(self):
        if not self.booking_time:
            self.booking_time = now_datetime()

    # -----------------------------------------------------

    def on_submit(self):

        self.db_set("booking_status", "Confirmed")
        self.db_set("payment_status", "Paid")

        show = frappe.get_doc("Show", self.show)

        show.booked_seats = (show.booked_seats or 0) + self.number_of_seats
        show.available_seats = (show.available_seats or 0) - self.number_of_seats

        show.save(ignore_permissions=True)

    # -----------------------------------------------------

    def on_cancel(self):

        self.db_set("booking_status", "Cancelled")
        self.db_set("cancellation_time", now_datetime())

        self.calculate_refund()

        show = frappe.get_doc("Show", self.show)

        show.booked_seats = (show.booked_seats or 0) - self.number_of_seats
        show.available_seats = (show.available_seats or 0) + self.number_of_seats

        show.save(ignore_permissions=True)

    # -----------------------------------------------------

    def calculate_refund(self):

        config = frappe.get_single("Booking Configuration")

        full_hours = config.full_refund_hours or 4
        partial_hours = config.partial_refund_hours or 2
        partial_pct = config.partial_refund_pct or 50

        start_time = frappe.db.get_value(
            "Show",
            self.show,
            "start_time"
        )

        show_datetime = get_datetime(
            f"{self.show_date} {start_time}"
        )

        diff = (
            show_datetime - now_datetime()
        ).total_seconds() / 3600

        if diff > full_hours:

            refund = self.total_amount

            self.db_set("refund_amount", refund)
            self.db_set("payment_status", "Refunded")

        elif diff >= partial_hours:

            refund = self.total_amount * partial_pct / 100

            self.db_set("refund_amount", refund)
            self.db_set("payment_status", "Refunded")

        else:

            self.db_set("refund_amount", 0)


# ----------------------------------------------------------------


def has_permission(doc, user=None, permission_type=None):

    user = user or frappe.session.user

    roles = frappe.get_roles(user)

    if "System Manager" in roles:
        return True

    if "Cinema Manager" in roles:
        return True

    if "Box Office Staff" in roles:
        return True

    if "Customer" in roles:
        return doc.booked_by == user

    return False