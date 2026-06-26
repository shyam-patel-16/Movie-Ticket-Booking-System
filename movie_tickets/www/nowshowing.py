import frappe

def get_context(context):

    filters = {
        "movie_status": "Now Showing"
    }

    genre = frappe.form_dict.get("genre")
    language = frappe.form_dict.get("language")

    if genre:
        filters["genre"] = genre

    if language:
        filters["language"] = language

    context.movies = frappe.get_all(
        "Movie",
        filters=filters,
        fields=[
            "name",
            "title",
            "poster",
            "language",
            "genre",
            "rating",
            "duration_minutes"
        ]
    )

    genres = frappe.get_all(
        "Movie",
        pluck="genre"
    )

    context.genres = sorted(
        list(set([g for g in genres if g]))
    )

    languages = frappe.get_all(
        "Movie",
        pluck="language"
    )

    context.languages = sorted(
        list(set([l for l in languages if l]))
    )

    return context