// Copyright (c) 2026, shyam and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Ticket Booking", {
// 	refresh(frm) {

// 	},
// });
frappe.ui.form.on("Ticket Booking", {

    refresh(frm) {

        frm.add_custom_button("Select Seats", () => {

            if (!frm.doc.show) {
                frappe.msgprint("Please select Show first");
                return;
            }

            frappe.db.get_doc("Show", frm.doc.show)
                .then(show => {

                    return frappe.db.get_doc(
                        "Screen",
                        show.screen
                    );
                })
                .then(screen => {

                    let rows = screen.seat_rows || 5;
                    let cols = screen.seats_per_row || 10;

                    let html = "";

                    for (let r = 0; r < rows; r++) {

                        let rowLetter =
                            String.fromCharCode(65 + r);

                        html +=
                            `<div style="margin-bottom:8px">`;

                        for (let c = 1; c <= cols; c++) {

                            html += `
                                <button
                                type="button"
                                class="seat-btn btn btn-success btn-xs"
                                data-row="${rowLetter}"
                                data-seat="${c}"
                                data-label="${rowLetter}-${c}"
                                style="margin:2px">

                                ${rowLetter}-${c}

                                </button>
                            `;
                        }

                        html += "</div>";
                    }

                    let d = new frappe.ui.Dialog({
                        title: "Select Seats",
                        fields: [
                            {
                                fieldtype: "HTML",
                                fieldname: "seat_grid"
                            }
                        ]
                    });

                    d.show();

                    d.fields_dict.seat_grid.$wrapper.html(html);

                    let selected = [];

                    d.$wrapper.on(
                        "click",
                        ".seat-btn",
                        function() {

                            let seat = {
                                label:
                                $(this).data("label"),

                                row:
                                $(this).data("row"),

                                seat_no:
                                $(this).data("seat")
                            };

                            if (
                                $(this).hasClass(
                                    "btn-primary"
                                )
                            ) {
                                return;
                            }

                            selected.push(seat);

                            $(this)
                                .removeClass(
                                    "btn-success"
                                )
                                .addClass(
                                    "btn-primary"
                                );
                        }
                    );

                    d.set_primary_action(
                        "Confirm",
                        () => {

                            frm.clear_table(
                                "seats"
                            );

                            selected.forEach(
                                seat => {

                                    let row =
                                    frm.add_child(
                                        "seats"
                                    );

                                    row.seat_label =
                                        seat.label;

                                    row.row_letter =
                                        seat.row;

                                    row.seat_number =
                                        seat.seat_no;
                                }
                            );

                            frm.refresh_field(
                                "seats"
                            );

                            frm.set_value(
                                "number_of_seats",
                                selected.length
                            );

                            frm.set_value(
                                "total_amount",
                                selected.length *
                                (frm.doc.price_per_seat || 0)
                            );

                            d.hide();

                            frappe.show_alert({
                                message:
                                `${selected.length} seats selected`,
                                indicator:
                                "green"
                            });
                        }
                    );
                });

        });

    }
});