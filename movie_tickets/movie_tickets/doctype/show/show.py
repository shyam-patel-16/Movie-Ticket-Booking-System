# Copyright (c) 2026, Rajesh Kumar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today, now_datetime, add_days
from datetime import datetime, timedelta

class Show(Document):
	def before_insert(self):
		screen_data = frappe.db.get_value("Screen", self.screen, ["total_seats", "base_price"], as_dict=1)
		if screen_data:
			self.available_seats = screen_data.total_seats
			if not self.ticket_price:
				self.ticket_price = screen_data.base_price
		self.calculate_end_time()

	def validate(self):
		# Configuration માંથી ઓપન ડેઝ લિમિટ લો
		config = frappe.get_single("Booking Configuration")
		open_days = config.booking_open_days_before or 7

		# 1. ભૂતકાળની તારીખ ચેક
		if getdate(self.show_date) < getdate(today()):
			frappe.throw("Show Date cannot be in the past.")

		# 2. એડવાન્સ બુકિંગ ડેઝ લિમિટ ચેક (Config માંથી)
		max_allowed_date = add_days(today(), open_days)
		if getdate(self.show_date) > getdate(max_allowed_date):
			frappe.throw(f"Cannot schedule show beyond {open_days} days from today (Max allowed: {max_allowed_date}).")

		# 3. મુવીનું સ્ટેટસ ચેક
		movie_status = frappe.db.get_value("Movie", self.movie, "movie_status")
		if movie_status == "Ended (Read Only, Default: Upcoming)":
			frappe.throw(f"Cannot schedule a show. The movie status is 'Ended'.")

		self.calculate_end_time()
		self.check_showtime_conflict()

	def on_update(self):
		if self.show_status == "Cancelled":
			self.cancel_associated_bookings()

	def calculate_end_time(self):
		if self.movie and self.start_time:
			duration = frappe.db.get_value("Movie", self.movie, "duration_minutes") or 0
			try:
				start_dt = datetime.strptime(str(self.start_time), "%H:%M:%S")
			except ValueError:
				start_dt = datetime.strptime(str(self.start_time), "%H:%M")
			
			end_dt = start_dt + timedelta(minutes=int(duration))
			self.name_time = end_dt.strftime("%H:%M:%S")
			self.end_time = self.name_time

	def check_showtime_conflict(self):
		existing_shows = frappe.db.get_all(
			"Show",
			filters={
				"screen": self.screen,
				"show_date": self.show_date,
				"name": ["!=", self.name],
				"show_status": ["!=", "Cancelled"]
			},
			fields=["name", "start_time", "end_time"]
		)

		for s in existing_shows:
			curr_start = str(self.start_time)
			curr_end = str(self.end_time)
			ex_start = str(s.start_time)
			ex_end = str(s.end_time)

			if curr_start < ex_end and curr_end > ex_start:
				frappe.throw(
					f"Screen {self.screen} already has a show scheduled from {ex_start} to {ex_end} on {self.show_date}."
				)

	def cancel_associated_bookings(self):
		active_bookings = frappe.get_all(
			"Ticket Booking",
			filters={"show": self.name, "booking_status": ["in", ["Pending", "Confirmed"]]},
			fields=["name"]
		)
		for b in active_bookings:
			bk_doc = frappe.get_doc("Ticket Booking", b.name)
			bk_doc.booking_status = "Cancelled"
			bk_doc.payment_status = "Refunded"
			bk_doc.refund_amount = bk_doc.total_amount
			bk_doc.cancellation_reason = "Show Cancelled"
			bk_doc.cancellation_time = now_datetime()
			bk_doc.save(ignore_permissions=True)