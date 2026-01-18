class Auth {
    static isLoggedIn() {
        return !!localStorage.getItem('token');
    }

    static getUser() {
        const user = localStorage.getItem('user');
        return user ? JSON.parse(user) : null;
    }

    static setAuth(token, user) {
        localStorage.setItem('token', token);
        localStorage.setItem('user', JSON.stringify(user));
    }

    static logout() {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.href = '/index.html';
    }

    static requireAuth() {
        if (!this.isLoggedIn()) {
            const returnUrl = encodeURIComponent(window.location.href);
            window.location.href = `/login.html?return=${returnUrl}`;
            return false;
        }
        return true;
    }

    static updateNavigation() {
        const navLinks = document.querySelector('.nav-links');
        if (!navLinks) return;

        const user = this.getUser();

        if (user) {
            navLinks.innerHTML = `
                <span>Hello, ${user.name || user.email}</span>
                <a href="#" onclick="Auth.logout(); return false;">Logout</a>
            `;
        } else {
            navLinks.innerHTML = `
                <a href="/login.html">Login</a>
            `;
        }
    }
}

// Update navigation on page load
document.addEventListener('DOMContentLoaded', () => {
    Auth.updateNavigation();
});

window.Auth = Auth;
