import frappe
from frappe.model.document import Document
from frappe import _

class MovieGenre(Document):
    def validate(self):
        # Case-insensitive duplicate check for genre_name
        if self.genre_name:
            duplicate = frappe.db.sql("""
                SELECT name FROM `tabMovie Genre` 
                WHERE LOWER(genre_name) = LOWER(%s) AND name != %s
            """, (self.genre_name.strip(), self.name))
            
            if duplicate:
                frappe.throw(
                    _("Genre '{0}'").format(self.genre_name),
                    frappe.ValidationError
                )