const user = JSON.parse(localStorage.getItem('user'));
if (!user) {
    window.location.href = 'login.html';
}

fetch(`http://127.0.0.1:5000/api/history?username=${user.username}`)
    .then(res => res.json())
    .then(data => {
        const historyList = document.getElementById('history-list');
        if (!data.history || data.history.length === 0) {
            historyList.innerHTML = '<p>No activity history found.</p>';
            return;
        }
        let html = '<table class="activity-table"><tr><th>Vehicle</th><th>Action</th><th>Space</th><th>Type</th><th>Time</th></tr>';
        data.history.forEach(item => {
            html += `<tr><td>${item.vehicle || ''}</td><td>${item.action}</td><td>${item.space || ''}</td><td>${item.type || ''}</td><td>${item.time}</td></tr>`;
        });
        html += '</table>';
        historyList.innerHTML = html;
    });
