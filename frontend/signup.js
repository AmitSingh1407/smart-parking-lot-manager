document.getElementById('signup-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    fetch('http://127.0.0.1:5000/api/signup', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username, password})
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('signup-message').textContent = data.message;
        if (data.success) {
            setTimeout(() => {
                window.location.href = 'login.html';
            }, 1000);
        }
    });
});