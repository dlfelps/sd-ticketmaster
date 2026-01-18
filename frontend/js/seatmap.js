class SeatMap {
    constructor(containerId, venue, tickets, onSelect) {
        this.container = document.getElementById(containerId);
        this.venue = venue;
        this.tickets = tickets;
        this.onSelect = onSelect;
        this.selectedTicket = null;
        this.ticketMap = this.buildTicketMap();
        this.render();
    }

    buildTicketMap() {
        const map = {};
        this.tickets.forEach(ticket => {
            const key = `${ticket.section}-${ticket.row_name}-${ticket.seat_number}`;
            map[key] = ticket;
        });
        return map;
    }

    getTicket(section, row, seat) {
        return this.ticketMap[`${section}-${row}-${seat}`];
    }

    render() {
        if (!this.venue || !this.venue.seat_map_config) {
            this.container.innerHTML = '<p>Seat map not available</p>';
            return;
        }

        const config = this.venue.seat_map_config;
        const priceTiers = config.price_tiers || {};

        this.container.innerHTML = `
            <h2>Select Your Seat</h2>

            <div class="seatmap-legend">
                <div class="legend-item">
                    <div class="legend-seat available"></div>
                    <span>Available</span>
                </div>
                <div class="legend-item">
                    <div class="legend-seat selected"></div>
                    <span>Selected</span>
                </div>
                <div class="legend-item">
                    <div class="legend-seat reserved"></div>
                    <span>Reserved</span>
                </div>
                <div class="legend-item">
                    <div class="legend-seat booked"></div>
                    <span>Sold</span>
                </div>
            </div>

            <div class="stage">STAGE</div>

            <div class="seatmap-sections">
                ${config.sections.map(section => this.renderSection(section, priceTiers)).join('')}
            </div>

            <div id="selected-seat-info" class="selected-seat-info hidden">
                <h4>Selected Seat</h4>
                <p id="seat-details"></p>
            </div>
        `;

        // Add click handlers
        this.container.querySelectorAll('.seat.available').forEach(seat => {
            seat.addEventListener('click', (e) => this.handleSeatClick(e));
        });
    }

    renderSection(section, priceTiers) {
        const rows = section.rows || [];
        const firstRow = rows[0];
        const priceTier = firstRow?.price_tier || 'standard';
        const price = priceTiers[priceTier] || 50;

        return `
            <div class="section" data-section="${section.id}">
                <div class="section-header">
                    <span class="section-name">${section.name}</span>
                    <span class="section-price">$${price}</span>
                </div>
                ${rows.map(row => this.renderRow(section.id, row, priceTiers)).join('')}
            </div>
        `;
    }

    renderRow(sectionId, row, priceTiers) {
        const seats = [];
        const priceTier = row.price_tier || 'standard';
        const price = priceTiers[priceTier] || 50;

        for (let i = 1; i <= row.seats; i++) {
            const ticket = this.getTicket(sectionId, row.name, String(i));
            const status = ticket ? ticket.status : 'unavailable';
            const ticketId = ticket ? ticket.id : '';

            seats.push(`
                <button
                    class="seat ${status}"
                    data-ticket-id="${ticketId}"
                    data-section="${sectionId}"
                    data-row="${row.name}"
                    data-seat="${i}"
                    data-price="${price}"
                    title="Row ${row.name}, Seat ${i} - $${price}"
                    ${status !== 'available' ? 'disabled' : ''}
                >${i}</button>
            `);
        }

        return `
            <div class="row-container">
                <span class="row-label">${row.name}</span>
                <div class="seats">${seats.join('')}</div>
            </div>
        `;
    }

    handleSeatClick(e) {
        const seatEl = e.target;
        const ticketId = seatEl.dataset.ticketId;
        const section = seatEl.dataset.section;
        const row = seatEl.dataset.row;
        const seat = seatEl.dataset.seat;
        const price = seatEl.dataset.price;

        // Deselect previous
        if (this.selectedTicket) {
            const prevSeat = this.container.querySelector(`[data-ticket-id="${this.selectedTicket.id}"]`);
            if (prevSeat) {
                prevSeat.classList.remove('selected');
                prevSeat.classList.add('available');
            }
        }

        // Select new
        seatEl.classList.remove('available');
        seatEl.classList.add('selected');

        const ticket = this.tickets.find(t => t.id === ticketId);
        this.selectedTicket = {
            ...ticket,
            id: ticketId,
            section,
            row,
            seat,
            price: parseFloat(price)
        };

        // Update info panel
        const infoEl = document.getElementById('selected-seat-info');
        const detailsEl = document.getElementById('seat-details');
        infoEl.classList.remove('hidden');
        detailsEl.innerHTML = `
            Section: ${section.toUpperCase()} | Row: ${row} | Seat: ${seat}<br>
            <strong>Price: $${price}</strong>
        `;

        // Callback
        if (this.onSelect) {
            this.onSelect(this.selectedTicket);
        }
    }

    getSelectedTicket() {
        return this.selectedTicket;
    }
}

window.SeatMap = SeatMap;
