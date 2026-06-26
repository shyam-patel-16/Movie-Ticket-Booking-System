import frappe


def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    chart = get_charts(filters)

    return columns, data, None, chart


def get_columns():
    return [
        {
            "label": "Movie Title",
            "fieldname": "movie_title",
            "fieldtype": "Data",
            "width": 220,
        },
        {
            "label": "Genre",
            "fieldname": "genre",
            "fieldtype": "Data",
            "width": 120,
        },
        {
            "label": "Language",
            "fieldname": "language",
            "fieldtype": "Data",
            "width": 110,
        },
        {
            "label": "Total Shows",
            "fieldname": "total_shows",
            "fieldtype": "Int",
            "width": 110,
        },
        {
            "label": "Total Bookings",
            "fieldname": "total_bookings",
            "fieldtype": "Int",
            "width": 120,
        },
        {
            "label": "Total Seats Sold",
            "fieldname": "total_seats",
            "fieldtype": "Int",
            "width": 120,
        },
        {
            "label": "Total Revenue",
            "fieldname": "revenue",
            "fieldtype": "Currency",
            "width": 140,
        },
        {
            "label": "Avg Occupancy %",
            "fieldname": "occupancy",
            "fieldtype": "Percent",
            "width": 130,
        },
        {
            "label": "Avg Ticket Price",
            "fieldname": "avg_price",
            "fieldtype": "Currency",
            "width": 140,
        },
    ]


def get_conditions(filters):
    conditions = ""

    if filters.get("theater"):
        conditions += " AND s.theater = %(theater)s "

    if filters.get("genre"):
        conditions += " AND m.genre = %(genre)s "

    if filters.get("language"):
        conditions += " AND m.language = %(language)s "

    if filters.get("from_date"):
        conditions += " AND s.show_date >= %(from_date)s "

    if filters.get("to_date"):
        conditions += " AND s.show_date <= %(to_date)s "

    return conditions


def get_data(filters):
    conditions = get_conditions(filters)

    return frappe.db.sql(
        f"""
        SELECT

            m.title AS movie_title,
            m.genre,
            m.language,

            COUNT(DISTINCT s.name) AS total_shows,

            COUNT(DISTINCT tb.name) AS total_bookings,

            COALESCE(SUM(tb.number_of_seats),0) AS total_seats,

            COALESCE(SUM(tb.total_amount),0) AS revenue,

            ROUND(
                (
                    COALESCE(SUM(tb.number_of_seats),0) * 100
                ) /
                NULLIF(SUM(s.total_seats),0),
                2
            ) AS occupancy,

            ROUND(
                AVG(tb.price_per_seat),
                2
            ) AS avg_price

        FROM `tabMovie` m

        LEFT JOIN `tabShow` s
            ON s.movie = m.name

        LEFT JOIN `tabTicket Booking` tb
            ON tb.show = s.name
            AND tb.docstatus = 1

        WHERE 1=1
        {conditions}

        GROUP BY m.name

        ORDER BY revenue DESC
        """,
        filters,
        as_dict=True,
    )


def get_charts(filters):
    conditions = get_conditions(filters)

    top_movies = frappe.db.sql(
        f"""
        SELECT

            m.title,

            SUM(tb.total_amount) AS revenue

        FROM `tabMovie` m

        JOIN `tabShow` s
            ON s.movie = m.name

        JOIN `tabTicket Booking` tb
            ON tb.show = s.name

        WHERE tb.docstatus = 1
        {conditions}

        GROUP BY m.name

        ORDER BY revenue DESC

        LIMIT 10
        """,
        filters,
        as_dict=True,
    )

    revenue_screen = frappe.db.sql(
        f"""
        SELECT

            sc.screen_type,

            SUM(tb.total_amount) AS revenue

        FROM `tabShow` s

        JOIN `tabScreen` sc
            ON sc.name = s.screen

        JOIN `tabTicket Booking` tb
            ON tb.show = s.name

        WHERE tb.docstatus = 1
        {conditions}

        GROUP BY sc.screen_type
        """,
        filters,
        as_dict=True,
    )

    return [
        {
            "data": {
                "labels": [d.title for d in top_movies],
                "datasets": [
                    {
                        "name": "Revenue",
                        "values": [d.revenue for d in top_movies],
                    }
                ],
            },
            "type": "bar",
            "title": "Top 10 Movies by Revenue",
        },
        {
            "data": {
                "labels": [d.screen_type for d in revenue_screen],
                "datasets": [
                    {
                        "values": [d.revenue for d in revenue_screen],
                    }
                ],
            },
            "type": "pie",
            "title": "Revenue by Screen Type",
        },
    ]