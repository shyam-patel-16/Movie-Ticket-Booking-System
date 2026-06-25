# Copyright (c) 2026, Rajesh Kumar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Theater(Document):
	def autoname(self):
		# આ મેથડ ડાયરેક્ટ થીયેટર નું આઈડી "Name - City" ફોર્મેટમાં સેટ કરી દેશે
		if self.theater_name and self.city:
			self.name = f"{self.theater_name.strip()} - {self.city.strip()}"

	def validate(self):
		pass