# Copyright (c) 2026, shyam and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Movie(Document):
	pass
# Copyright (c) 2026, Rajesh Kumar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today

class Movie(Document):
	def validate(self):
		# 1. duration_minutes નું વેલિડેશન
		if self.duration_minutes < 1 or self.duration_minutes > 600:
			frappe.throw("Duration minutes must be between 1 and 600.")
			
		# 2. end_date નું વેલિડેશન
		if self.end_date and getdate(self.end_date) <= getdate(self.release_date):
			frappe.throw("End Date must be greater than Release Date.")
			
		# 3. title પરથી ઓટોમેટીક slug જનરેશન
		if self.title:
			self.slug = frappe.scrub(self.title).replace("_", "-")
			
		# 4. movie_status ઓટોમેટીક નક્કી કરવું
		self.set_movie_status()

	def set_movie_status(self):
		current_date = getdate(today())
		rel_date = getdate(self.release_date)
		
		if current_date < rel_date:
			self.movie_status = "Upcoming"
		elif self.end_date and current_date > getdate(self.end_date):
			# તમારા Select ઓપ્શન મુજબ અહીં આખી સ્ટ્રિંગ લખવી જરૂરી છે
			self.movie_status = "Ended (Read Only, Default: Upcoming)"
		else:
			self.movie_status = "Now Showing"