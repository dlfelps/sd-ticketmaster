const API_BASE = 'http://localhost:8000';

class Api {
    static getToken() {
        return localStorage.getItem('token');
    }

    static async fetch(endpoint, options = {}) {
        const token = this.getToken();
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers
        });

        if (response.status === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login.html';
            throw new Error('Unauthorized');
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'API Error');
        }

        return data;
    }

    // Auth
    static async login(email, password) {
        return this.fetch('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
    }

    static async register(email, password, name) {
        return this.fetch('/auth/register', {
            method: 'POST',
            body: JSON.stringify({ email, password, name })
        });
    }

    static async getMe() {
        return this.fetch('/auth/me');
    }

    // Search
    static async searchEvents(params = {}) {
        const query = new URLSearchParams();
        if (params.term) query.append('term', params.term);
        if (params.type) query.append('type', params.type);
        if (params.dateFrom) query.append('date_from', params.dateFrom);
        if (params.dateTo) query.append('date_to', params.dateTo);
        if (params.limit) query.append('limit', params.limit);
        if (params.offset) query.append('offset', params.offset);

        const queryString = query.toString();
        return this.fetch(`/search${queryString ? '?' + queryString : ''}`);
    }

    // Events
    static async getEvent(eventId) {
        return this.fetch(`/event/${eventId}`);
    }

    // Booking
    static async reserveTicket(ticketId) {
        return this.fetch('/booking/reserve', {
            method: 'POST',
            body: JSON.stringify({ ticket_id: ticketId })
        });
    }

    static async confirmBooking(ticketId) {
        return this.fetch('/booking/confirm', {
            method: 'PUT',
            body: JSON.stringify({ ticket_id: ticketId })
        });
    }

    static async cancelReservation(ticketId) {
        return this.fetch(`/booking/cancel/${ticketId}`, {
            method: 'DELETE'
        });
    }
}

window.Api = Api;
