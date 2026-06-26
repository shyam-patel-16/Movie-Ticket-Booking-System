window.renderSeatMap = function(frm, rows, cols, booked) {

    let html = `
        <div class="legend">

            <span style="color:green;">🟢 Available</span>

            <span style="color:red;">🔴 Booked</span>

            <span style="color:#ff9800;">🟡 Selected</span>

        </div>
    `;

    for(let r=0;r<rows;r++){

        let rowLetter = String.fromCharCode(65+r);

        html += `<div class="seat-row">`;

        for(let c=1;c<=cols;c++){

            let label=rowLetter+"-"+c;

            let cls="seat-btn seat-available";

            if(booked.includes(label))
                cls="seat-btn seat-booked";

            html+=`
            <button
                class="${cls}"
                data-label="${label}"
                data-row="${rowLetter}"
                data-seat="${c}"
            >
            ${label}
            </button>`;
        }

        html+="</div>";
    }

    return html;
}