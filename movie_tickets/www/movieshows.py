import frappe

def get_context(context):

    movie_name = frappe.form_dict.get("movie")

    if not movie_name:
        frappe.throw("Movie not found")

    context.movie = frappe.get_doc(
        "Movie",
        movie_name
    )

    context.shows = frappe.get_all(
        "Show",
        filters={
            "movie": movie_name
        },
        fields=[
            "name",
            "show_date",
            "start_time",
            "ticket_price",
            "available_seats"
        ]
    )

    return context
