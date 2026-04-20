const API_URL = '/api';

// Utility: Show alerts
function showAlert(id, message, type='error') {
    const el = document.getElementById(id);
    if(el) {
        el.className = `alert alert-${type}`;
        el.innerText = message;
        el.classList.remove('hidden');
        setTimeout(() => el.classList.add('hidden'), 5000);
    }
}

// Auth Logic
async function login(e) {
    e.preventDefault();
    const formData = new FormData();
    formData.append("username", document.getElementById('email').value);
    formData.append("password", document.getElementById('password').value);
    
    try {
        const res = await fetch(`${API_URL}/login`, { method: 'POST', body: formData });
        if(!res.ok) throw new Error("Login failed");
        const data = await res.json();
        localStorage.setItem('token', data.access_token);
        window.location.href = '/dashboard';
    } catch(err) {
        showAlert('login-alert', err.message);
    }
}

async function register(e) {
    e.preventDefault();
    const email = document.getElementById('reg_email').value;
    const password = document.getElementById('reg_password').value;
    
    try {
        const res = await fetch(`${API_URL}/register`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({email, password})
        });
        if(!res.ok) throw new Error("Registration failed");
        
        // Auto login
        const form = new FormData();
        form.append("username", email);
        form.append("password", password);
        const loginRes = await fetch(`${API_URL}/login`, { method: 'POST', body: form });
        const data = await loginRes.json();
        localStorage.setItem('token', data.access_token);
        window.location.href = '/dashboard';
    } catch(err) {
        showAlert('reg-alert', err.message);
    }
}

function logout() {
    localStorage.removeItem('token');
    window.location.href = '/login';
}

async function fetchWithAuth(url, options = {}) {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = '/login';
        return;
    }
    const headers = {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
        ...options.headers
    };
    const response = await fetch(url, { ...options, headers });
    if (response.status === 401) {
        logout();
    }
    return response;
}
