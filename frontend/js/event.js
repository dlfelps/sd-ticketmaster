document.addEventListener('DOMContentLoaded', async () => {
    const urlParams = new URLSearchParams(window.location.search);
    const eventId = urlParams.get('id');

    if (!eventId) {
        window.location.href = '/index.html';
        return;
    }

    const eventHeader = document.getElementById('event-header');
    const seatmapContainer = document.getElementById('seatmap-container');
    const bookingPanel = document.getElementById('booking-panel');
    const loadingEl = document.getElementById('loading');

    let selectedTicket = null;
    let event = null;

    // Load event
    try {
        showLoading();
        event = await Api.getEvent(eventId);
        renderEvent(event);
        hideLoading();
    } catch (error) {
        console.error('Error loading event:', error);
        eventHeader.innerHTML = '<div class="alert alert-error">Failed to load event. Please try again.</div>';
        hideLoading();
        return;
    }

    function renderEvent(event) {
        // Header
        eventHeader.classList.remove('hidden');
        eventHeader.innerHTML = `
            <h1>${event.name}</h1>
            <div class="event-meta">
                <span>${formatDate(event.event_date)}</span>
                <span>${event.venue?.name || 'TBA'}</span>
                <span>${event.venue?.city || ''}, ${event.venue?.state || ''}</span>
            </div>
            ${event.description ? `<p style="margin-top: 1rem; color: var(--secondary);">${event.description}</p>` : ''}
            ${event.performer ? `<p style="margin-top: 0.5rem;"><strong>Featuring:</strong> ${event.performer.name}</p>` : ''}
        `;

        // Seat Map
        if (event.venue && event.tickets) {
            new SeatMap('seatmap-container', event.venue, event.tickets, handleSeatSelect);
        }

        // Initial booking panel state
        updateBookingPanel();
    }

    function handleSeatSelect(ticket) {
        selectedTicket = ticket;
        updateBookingPanel();
    }

    function updateBookingPanel() {
        if (!selectedTicket) {
            bookingPanel.innerHTML = `
                <h3>Select a Seat</h3>
                <p style="color: var(--secondary);">Click on an available seat to select it.</p>
            `;
            return;
        }

        bookingPanel.innerHTML = `
            <h3>Your Selection</h3>
            <div class="booking-details">
                <p><span>Section</span><span>${(selectedTicket.section || '').toUpperCase()}</span></p>
                <p><span>Row</span><span>${selectedTicket.row || ''}</span></p>
                <p><span>Seat</span><span>${selectedTicket.seat || ''}</span></p>
            </div>
            <div class="booking-total">
                <span>Total</span>
                <span>$${Number(selectedTicket.price).toFixed(2)}</span>
            </div>
            <button id="reserve-btn" class="btn btn-primary" style="width: 100%; margin-top: 1rem;">
                Reserve Ticket
            </button>
        `;

        document.getElementById('reserve-btn').addEventListener('click', handleReserve);
    }

    async function handleReserve() {
        if (!Auth.requireAuth()) return;
        if (!selectedTicket) return;

        const btn = document.getElementById('reserve-btn');
        btn.disabled = true;
        btn.textContent = 'Reserving...';

        try {
            const reservation = await Api.reserveTicket(selectedTicket.id);

            // Store reservation data and redirect to booking page
            sessionStorage.setItem('reservation', JSON.stringify({
                ...reservation,
                event: {
                    id: event.id,
                    name: event.name,
                    date: event.event_date,
                    venue: event.venue?.name
                },
                seat: {
                    section: selectedTicket.section,
                    row: selectedTicket.row,
                    number: selectedTicket.seat
                }
            }));

            window.location.href = '/booking.html';
        } catch (error) {
            console.error('Reservation error:', error);
            alert(error.message || 'Failed to reserve ticket. Please try again.');
            btn.disabled = false;
            btn.textContent = 'Reserve Ticket';
        }
    }

    function formatDate(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', {
            weekday: 'long',
            month: 'long',
            day: 'numeric',
            year: 'numeric',
            hour: 'numeric',
            minute: '2-digit'
        });
    }

    function showLoading() {
        loadingEl.classList.remove('hidden');
    }

    function hideLoading() {
        loadingEl.classList.add('hidden');
    }
});
