# Copyright (c) 2026, Rajesh Kumar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Screen(Document):
	def autoname(self):
		# થીયેટર આઈડી અને સ્ક્રીન નેમ ભેગું કરીને આઈડી બનાવશે (દા.ત. "PVR IMAX - Ahmedabad - Screen 1")
		if self.theater and self.screen_name:
			self.name = f"{self.theater.strip()} - {self.screen_name.strip()}"

	def validate(self):
		# 1. બેઠકોની ગણતરીનું વેલિડેશન (Rows * Seats Per Row = Total Seats)
		calculated_seats = self.seat_rows * self.seats_per_row
		if self.total_seats != calculated_seats:
			frappe.throw(
				f"Total Seats mismatch! Based on {self.seat_rows} rows and {self.seats_per_row} seats per row, "
				f"total seats must be exactly {calculated_seats}."
			)

	def on_update(self):
		# જ્યારે સ્ક્રીન સેવ થાય ત્યારે થિયેટરના સ્ક્રીન કાઉન્ટ અપડેટ કરવા
		self.update_theater_screens_count()

	def on_trash(self):
		# જ્યારે સ્ક્રીન ડિલીટ થાય ત્યારે પણ થિયેટરના સ્ક્રીન કાઉન્ટ અપડેટ કરવા
		# ડિલીટ થતી વખતે કરંટ સ્ક્રીનને બાદ કરવા માટે આ જરૂરી છે
		frappe.db.after_commit.add(lambda: self.update_theater_screens_count())

	def update_theater_screens_count(self):
		if self.theater:
			# આ થીયેટર સાથે જોડાયેલી કુલ કેટલી એક્ટિવ/ઇનએક્ટિવ સ્ક્રીન છે તેની ગણતરી કરવી
			screens_count = frappe.db.count("Screen", filters={"theater": self.theater})
			
			# Theater DocType માં જઈને કાઉન્ટ અપડેટ કરવો
			frappe.db.set_value("Theater", self.theater, "total_screens", screens_count)