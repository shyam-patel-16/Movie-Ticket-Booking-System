frappe.ui.form.on("Ticket Booking", {

    refresh(frm){

        frm.add_custom_button("Select Seats",function(){

            if(!frm.doc.show){

                frappe.msgprint("Please Select Show");

                return;
            }

            frappe.call({

                method:"frappe.client.get",

                args:{
                    doctype:"Show",
                    name:frm.doc.show
                },

                callback:function(r){

                    let show=r.message;

                    frappe.call({

                        method:"frappe.client.get",

                        args:{
                            doctype:"Screen",
                            name:show.screen
                        },

                        callback:function(res){

                            let screen=res.message;

                            frappe.call({

                                method:"frappe.client.get_list",

                                args:{
                                    doctype:"Booked Seat",

                                    fields:["seat_label"],

                                    filters:[
                                        ["parenttype","=","Ticket Booking"]
                                    ],

                                    limit_page_length:500
                                },

                                callback:function(b){

                                    let booked=[];

                                    b.message.forEach(function(x){

                                        booked.push(x.seat_label);

                                    });

                                    let d=new frappe.ui.Dialog({

                                        title:"Seat Selection",

                                        size:"extra-large",

                                        fields:[
                                            {
                                                fieldtype:"HTML",
                                                fieldname:"seatmap"
                                            }
                                        ]
                                    });

                                    d.show();

                                    d.fields_dict.seatmap.$wrapper.html(

                                        renderSeatMap(

                                            frm,

                                            screen.seat_rows,

                                            screen.seats_per_row,

                                            booked

                                        )

                                    );

                                    let selected=[];

                                    d.$wrapper.on("click",".seat-available",function(){

                                        let seat=$(this).attr("data-label");

                                        if(selected.includes(seat)){

                                            selected.splice(selected.indexOf(seat),1);

                                            $(this)

                                            .removeClass("seat-selected")

                                            .addClass("seat-available");

                                        }

                                        else{

                                            selected.push(seat);

                                            $(this)

                                            .removeClass("seat-available")

                                            .addClass("seat-selected");

                                        }

                                    });

                                    d.set_primary_action("Confirm",function(){

                                        frm.clear_table("seats");

                                        selected.forEach(function(x){

                                            let s=x.split("-");

                                            let row=frm.add_child("seats");

                                            row.seat_label=x;

                                            row.row_letter=s[0];

                                            row.seat_number=parseInt(s[1]);

                                            row.seat_price=frm.doc.price_per_seat;

                                        });

                                        frm.refresh_field("seats");

                                        frm.set_value("number_of_seats",selected.length);

                                        frm.set_value(

                                            "total_amount",

                                            selected.length*frm.doc.price_per_seat

                                        );

                                        d.hide();

                                    });

                                }

                            });

                        }

                    });

                }

            });

        });

    }

});