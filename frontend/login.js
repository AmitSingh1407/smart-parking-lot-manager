document.getElementById('login-form').addEventListener('submit', function(e) {
    // Prevent the default form submission behavior
    e.preventDefault();
    // Get the username and password values from the form
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    // Send a POST request to the backend login API
    fetch('http://127.0.0.1:5000/api/login', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username, password})
    })
    // Parse the JSON response
    .then(res => res.json())
    .then(data => {
        // Display the login message to the user
        document.getElementById('login-message').textContent = data.message;
        if (data.success) {
            // Store user info in localStorage if login is successful
            localStorage.setItem('user', JSON.stringify(data.user));
            // Redirect to the main page after a short delay
            setTimeout(() => {
                window.location.href = 'index.html';
            }, 1000);
        }
    });
});