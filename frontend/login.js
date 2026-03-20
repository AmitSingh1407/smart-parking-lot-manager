document.getElementById('login-form').addEventListener('submit', function(e) {
    // Prevent the default form submission behavior
    e.preventDefault();
    // Get the email and password values from the form
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    // Send a POST request to the backend login API
    fetch('http://127.0.0.1:5000/api/login', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({email, password})
    })
    // Parse the JSON response
    .then(res => res.json())
    .then(data => {
        // Display the login message to the user
        document.getElementById('login-message').textContent = data.message;
        console.log(data);
        if (data.success) {
            // Store user info including username and email in localStorage
            const userPayload = {
                username: data.user.username || data.user.email,
                email: data.user.email
            };
            localStorage.setItem('user', JSON.stringify(userPayload));
            // Redirect to the main page after a short delay
            setTimeout(() => {
                window.location.href = 'dashboard.html';
            }, 1000);
        }
    });
});