frappe.listview_settings["Movie"] = {

    add_fields: [
        "movie_status"
    ],

    get_indicator(doc) {

        if (doc.movie_status === "Now Showing") {
            return [
                "Now Showing",
                "green",
                "movie_status,=,Now Showing"
            ];
        }

        if (doc.movie_status === "Upcoming") {
            return [
                "Upcoming",
                "blue",
                "movie_status,=,Upcoming"
            ];
        }

        return [
            "Ended",
            "gray",
            "movie_status,=,Ended"
        ];
    }
};