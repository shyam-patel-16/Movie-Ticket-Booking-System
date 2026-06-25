# Copyright (c) 2026, Rajesh Kumar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, get_datetime
import re

class TicketBooking(Document):
	def validate(self):
		# Booking Configuration સિંગલ ડોક્યુમેન્ટ મેળવો
		config = frappe.get_single("Booking Configuration")

		# 1. શો સ્ટેટસ વેલિડેશન
		show_data = frappe.db.get_value("Show", self.show, ["show_status", "ticket_price", "screen"], as_dict=1)
		if not show_data:
			frappe.throw("Invalid Show selected.")
			
		if show_data.show_status not in ["Scheduled", "Now Playing"]:
			frappe.throw(f"Cannot book tickets for a {show_data.show_status} show.")

		# 2. સીટોની સંખ્યા અને પ્રાઈઝ સેટ કરો
		self.number_of_seats = len(self.seats) if self.seats else 0
		if show_data.ticket_price:
			self.price_per_seat = show_data.ticket_price
		self.total_amount = self.number_of_seats * (self.price_per_seat or 0)

		# 3. ડાયનેમિક ટિકિટ કાઉન્ટ લિમિટ ચેક (Config માંથી)
		max_seats = config.max_seats_per_booking or 10
		if self.number_of_seats < 1 or self.number_of_seats > max_seats:
			frappe.throw(f"You can book minimum 1 and maximum {max_seats} tickets per booking.")

		# 4. સ્ક્રીનની રો (Rows) અને સીટ લિમિટ મેળવો
		screen_doc = frappe.get_doc("Screen", show_data.screen)
		
		# 5. સીટોનું આંતરિક વેલિડેશન
		seen_seats = set()
		for seat in self.seats:
			if seat.seat_label in seen_seats:
				frappe.throw(f"Duplicate seat {seat.seat_label} found in this booking.")
			seen_seats.add(seat.seat_label)

			if not re.match(r"^[A-Z]-\d+$", str(seat.seat_label)):
				frappe.throw(f"Invalid seat format for {seat.seat_label}. It must be like 'A-12'.")

			row_num = ord(seat.row_letter.upper()) - ord('A') + 1
			if row_num > screen_doc.seat_rows or seat.seat_number > screen_doc.seats_per_row:
				frappe.throw(f"Seat {seat.seat_label} falls outside this screen's total layout range.")

			already_booked = frappe.db.sql("""
				SELECT child.seat_label 
				FROM `tabBooked Seat` child
				JOIN `tabTicket Booking` parent ON child.parent = parent.name
				WHERE parent.show = %s 
				  AND parent.booking_status IN ('Pending', 'Confirmed')
				  AND child.seat_label = %s
				  AND parent.name != %s
			""", (self.show, seat.seat_label, self.name or ""))

			if already_booked:
				frappe.throw(f"Seat {seat.seat_label} is already booked for this show.")

	def on_submit(self):
		self.db_set("booking_status", "Confirmed")
		self.db_set("payment_status", "Paid")
		self.update_show_seats_count(-self.number_of_seats)

	def on_cancel(self):
		self.db_set("booking_status", "Cancelled")
		self.db_set("cancellation_time", now_datetime())
		
		# રીફંડ ગણતરી
		self.calculate_refund()
		self.update_show_seats_count(self.number_of_seats)

	def update_show_seats_count(self, seat_diff):
		show_doc = frappe.get_doc("Show", self.show)
		show_doc.booked_seats = (show_doc.booked_seats or 0) - seat_diff
		show_doc.available_seats = (show_doc.available_seats or 0) + seat_diff
		show_doc.save(ignore_permissions=True)

	def calculate_refund(self):
		# Booking Configuration માંથી ડાયનેમિક કલાકો અને ટકાવારી મેળવો
		config = frappe.get_single("Booking Configuration")
		full_refund_h = config.full_refund_hours or 4
		partial_refund_h = config.partial_refund_hours or 2
		partial_pct = (config.partial_refund_pct or 50) / 100.0

		show_date_time_str = f"{self.show_date} {frappe.db.get_value('Show', self.show, 'start_time')}"
		show_datetime = get_datetime(show_date_time_str)
		now = now_datetime()
		
		# કલાકનો તફાવત
		time_diff = (show_datetime - now).total_seconds() / 3600
		
		if time_diff > full_refund_h:
			# પૂરેપૂરું રીફંડ
			self.db_set("refund_amount", self.total_amount)
			self.db_set("payment_status", "Refunded")
		elif partial_refund_h <= time_diff <= full_refund_h:
			# પાંશિક (Partial) રીફંડ
			self.db_set("refund_amount", self.total_amount * partial_pct)
			self.db_set("payment_status", "Refunded")
		else:
			# કોઈ રીફંડ નહીં
			self.db_set("refund_amount", 0)