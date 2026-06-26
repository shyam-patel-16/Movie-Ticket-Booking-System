frappe.ready(function () {

    console.log("Movie Tickets App Loaded");

});

document.addEventListener("keydown", function (e) {

    if (e.ctrlKey && e.shiftKey && e.key === "B") {

        window.location.href =
            "/app/ticket-booking/new-ticket-booking-1";

    }

});