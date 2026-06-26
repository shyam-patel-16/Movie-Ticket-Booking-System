import frappe

from frappe.utils import getdate

from frappe.utils import scrub


def before_save(doc, method=None):

    if doc.title:
        doc.slug = scrub(doc.title)

    today = getdate()

    if doc.release_date and today < doc.release_date:
        doc.movie_status = "Coming Soon"

    elif (
        doc.release_date
        and doc.end_date
        and doc.release_date <= today <= doc.end_date
    ):
        doc.movie_status = "Now Showing"

    elif doc.end_date and today > doc.end_date:
        doc.movie_status = "Ended"