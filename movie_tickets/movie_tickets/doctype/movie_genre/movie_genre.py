import frappe
from frappe.model.document import Document

class MovieGenre(Document):

    def validate(self):
        self.validate_duplicate_genre()

    def validate_duplicate_genre(self):
        existing = frappe.db.sql("""
            SELECT name
            FROM `tabMovie Genre`
            WHERE LOWER(genre_name) = LOWER(%s)
            AND name != %s
        """, (self.genre_name, self.name))

        if existing:
            frappe.throw(
                f"Genre '{self.genre_name}' already exists."
            )