import re
import frappe


def make_slug(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def execute():
    movies = frappe.get_all(
        "Movie",
        fields=["name", "title", "slug"]
    )

    for movie in movies:
        if not movie.slug:
            frappe.db.set_value(
                "Movie",
                movie.name,
                "slug",
                make_slug(movie.title)
            )

    frappe.db.commit()