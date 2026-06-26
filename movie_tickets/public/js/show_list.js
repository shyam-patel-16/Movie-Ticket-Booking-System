frappe.listview_settings["Show"] = {

    add_fields: [
        "show_status"
    ],

    get_indicator(doc) {

        if (doc.show_status === "Scheduled") {
            return [
                "Scheduled",
                "green",
                "show_status,=,Scheduled"
            ];
        }

        if (doc.show_status === "Now Playing") {
            return [
                "Now Playing",
                "orange",
                "show_status,=,Now Playing"
            ];
        }

        if (doc.show_status === "Completed") {
            return [
                "Completed",
                "gray",
                "show_status,=,Completed"
            ];
        }

        return [
            "Cancelled",
            "red",
            "show_status,=,Cancelled"
        ];
    }
};