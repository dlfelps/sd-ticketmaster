document.addEventListener('DOMContentLoaded', async () => {
    const searchForm = document.getElementById('search-form');
    const eventGrid = document.getElementById('event-grid');
    const loadingEl = document.getElementById('loading');

    // Load initial events
    await loadEvents();

    // Handle search
    searchForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await loadEvents();
    });

    async function loadEvents() {
        const term = document.getElementById('search-term').value;
        const type = document.getElementById('search-type').value;

        showLoading();

        try {
            const events = await Api.searchEvents({ term, type });
            renderEvents(events);
        } catch (error) {
            console.error('Search error:', error);
            eventGrid.innerHTML = '<p class="alert alert-error">Failed to load events. Please try again.</p>';
        }

        hideLoading();
    }

    function renderEvents(events) {
        if (events.length === 0) {
            eventGrid.innerHTML = '<p class="loading">No events found. Try a different search.</p>';
            return;
        }

        eventGrid.innerHTML = events.map(event => `
            <a href="/event.html?id=${event.id}" class="card">
                <div class="card-img" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; color: white; font-size: 2rem;">
                    ${getCategoryIcon(event.category)}
                </div>
                <div class="card-body">
                    <span class="category-badge">${event.category || 'Event'}</span>
                    <h3 class="card-title">${event.name}</h3>
                    <p class="card-text">${formatDate(event.event_date)}</p>
                    <p class="card-text">${event.venue_name || 'TBA'}, ${event.venue_city || ''}</p>
                    <div style="margin-top: 0.5rem; display: flex; justify-content: space-between; align-items: center;">
                        ${event.min_price ? `<span class="price-badge">From $${event.min_price}</span>` : '<span></span>'}
                        <span class="card-text">${event.available_tickets} tickets</span>
                    </div>
                </div>
            </a>
        `).join('');
    }

    function getCategoryIcon(category) {
        switch (category) {
            case 'music': return '🎵';
            case 'sports': return '🏆';
            case 'theater': return '🎭';
            default: return '🎟️';
        }
    }

    function formatDate(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', {
            weekday: 'short',
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: 'numeric',
            minute: '2-digit'
        });
    }

    function showLoading() {
        loadingEl.classList.remove('hidden');
        eventGrid.classList.add('hidden');
    }

    function hideLoading() {
        loadingEl.classList.add('hidden');
        eventGrid.classList.remove('hidden');
    }
});
