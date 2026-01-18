document.addEventListener('DOMContentLoaded', async () => {
    if (!Auth.requireAuth()) return;

    const reservationData = sessionStorage.getItem('reservation');
    if (!reservationData) {
        window.location.href = '/index.html';
        return;
    }

    const reservation = JSON.parse(reservationData);
    const bookingContent = document.getElementById('booking-content');
    let timerInterval = null;

    renderBookingPage();

    function renderBookingPage() {
        const expiresAt = new Date(reservation.expires_at);

        bookingContent.innerHTML = `
            <div class="event-header">
                <h1>Complete Your Booking</h1>
                <p>${reservation.event.name}</p>
                <p style="color: var(--secondary);">${reservation.event.venue}</p>
            </div>

            <div class="two-column">
                <div class="booking-panel">
                    <h3>Order Summary</h3>

                    <div id="timer" class="timer">
                        Time remaining: <span id="countdown">10:00</span>
                    </div>

                    <div class="booking-details">
                        <p><span>Event</span><span>${reservation.event.name}</span></p>
                        <p><span>Date</span><span>${formatDate(reservation.event.date)}</span></p>
                        <p><span>Section</span><span>${reservation.seat.section.toUpperCase()}</span></p>
                        <p><span>Row</span><span>${reservation.seat.row}</span></p>
                        <p><span>Seat</span><span>${reservation.seat.number}</span></p>
                    </div>

                    <div class="booking-total">
                        <span>Total</span>
                        <span>$${parseFloat(reservation.price).toFixed(2)}</span>
                    </div>

                    <button id="confirm-btn" class="btn btn-success" style="width: 100%; margin-top: 1rem;">
                        Confirm Purchase
                    </button>

                    <button id="cancel-btn" class="btn btn-outline" style="width: 100%; margin-top: 0.5rem;">
                        Cancel Reservation
                    </button>

                    <p style="margin-top: 1rem; font-size: 0.8rem; color: var(--secondary); text-align: center;">
                        This is a demo. No actual payment will be processed.
                    </p>
                </div>

                <div class="card" style="padding: 1.5rem;">
                    <h3 style="margin-bottom: 1rem;">Booking Information</h3>
                    <p style="margin-bottom: 1rem;">Your ticket has been reserved for 10 minutes. Complete your purchase before the timer expires to secure your seat.</p>
                    <p style="color: var(--secondary);">If the timer expires, your reservation will be released and the seat will become available to others.</p>
                </div>
            </div>
        `;

        // Start countdown timer
        startTimer(expiresAt);

        // Event handlers
        document.getElementById('confirm-btn').addEventListener('click', handleConfirm);
        document.getElementById('cancel-btn').addEventListener('click', handleCancel);
    }

    function startTimer(expiresAt) {
        const countdownEl = document.getElementById('countdown');
        const timerEl = document.getElementById('timer');

        timerInterval = setInterval(() => {
            const now = new Date();
            const diff = expiresAt - now;

            if (diff <= 0) {
                clearInterval(timerInterval);
                countdownEl.textContent = 'EXPIRED';
                timerEl.classList.add('expired');
                document.getElementById('confirm-btn').disabled = true;
                document.getElementById('confirm-btn').textContent = 'Reservation Expired';
                sessionStorage.removeItem('reservation');
                return;
            }

            const minutes = Math.floor(diff / 60000);
            const seconds = Math.floor((diff % 60000) / 1000);
            countdownEl.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;

            // Warning when under 2 minutes
            if (diff < 120000) {
                timerEl.style.background = '#ff5722';
                timerEl.style.color = 'white';
            }
        }, 1000);
    }

    async function handleConfirm() {
        const btn = document.getElementById('confirm-btn');
        btn.disabled = true;
        btn.textContent = 'Processing...';

        try {
            const result = await Api.confirmBooking(reservation.ticket_id);
            clearInterval(timerInterval);
            sessionStorage.removeItem('reservation');

            // Show success
            bookingContent.innerHTML = `
                <div class="auth-container" style="max-width: 500px; text-align: center;">
                    <div style="font-size: 4rem; margin-bottom: 1rem;">🎉</div>
                    <h1>Booking Confirmed!</h1>
                    <p style="margin: 1rem 0; color: var(--secondary);">
                        Your tickets have been booked successfully.
                    </p>
                    <div class="alert alert-success" style="text-align: left;">
                        <p><strong>Confirmation #:</strong> ${result.booking_id.slice(0, 8).toUpperCase()}</p>
                        <p><strong>Event:</strong> ${reservation.event.name}</p>
                        <p><strong>Seat:</strong> ${reservation.seat.section.toUpperCase()} Row ${reservation.seat.row} Seat ${reservation.seat.number}</p>
                        <p><strong>Total:</strong> $${parseFloat(result.total_amount).toFixed(2)}</p>
                    </div>
                    <a href="/index.html" class="btn btn-primary" style="margin-top: 1rem;">
                        Browse More Events
                    </a>
                </div>
            `;
        } catch (error) {
            console.error('Confirm error:', error);
            alert(error.message || 'Failed to confirm booking. Please try again.');
            btn.disabled = false;
            btn.textContent = 'Confirm Purchase';
        }
    }

    async function handleCancel() {
        if (!confirm('Are you sure you want to cancel this reservation?')) return;

        try {
            await Api.cancelReservation(reservation.ticket_id);
        } catch (error) {
            console.error('Cancel error:', error);
        }

        clearInterval(timerInterval);
        sessionStorage.removeItem('reservation');
        window.location.href = `/event.html?id=${reservation.event.id}`;
    }

    function formatDate(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', {
            weekday: 'short',
            month: 'short',
            day: 'numeric',
            hour: 'numeric',
            minute: '2-digit'
        });
    }
});
