// API Base URL
const API_BASE_URL = 'http://127.0.0.1:5000/api';

// Parking lot configuration
let parkingCapacity = 10;
let parkedVehiclesMap = {};
let selectedVehicle = null;  // Track the selected vehicle to park

// Initialize the page
document.addEventListener('DOMContentLoaded', function() {
    console.log('📋 DOMContentLoaded - Initializing parking lot manager');
    
    // Wait a moment to ensure all elements are ready
    setTimeout(() => {
        const container = document.getElementById('slots-container');
        if (!container) {
            console.error('❌ slots-container element not found!');
            return;
        }
        
        console.log('✓ Found slots-container');
        generateParkingSlots();
        updateStatus();
        
        // Update status every 2 seconds
        setInterval(updateStatus, 2000);

        // Show date/time and pre-book if logged in
        const user = JSON.parse(localStorage.getItem('user'));
        if (user) {
            document.getElementById('datetime-user').style.display = '';
            document.getElementById('prebook-section').style.display = '';
            document.getElementsByClassName('nav-btn').style.display = 'none';
            updateDateTimeUser(user);
            showUserAvatar(user);
            console.log('✓ User is logged in:', user);
        }
function showUserAvatar(user) {
    // Show avatar section
    document.getElementById('user-avatar-section').style.display = '';
    // Show first character of email/username
    const firstChar = user.username ? user.username.charAt(0).toUpperCase() : '?';
    document.getElementById('user-avatar').innerHTML = `<div class="avatar-circle">${firstChar}</div>`;
    // Fetch and show car/bike count
    fetch(`${API_BASE_URL}/history?username=${user.username}`)
        .then(res => res.json())
        .then(data => {
            let carCount = 0, bikeCount = 0;
            if (data.history) {
                data.history.forEach(item => {
                    if (item.type === 'car') carCount++;
                    else if (item.type === 'bike') bikeCount++;
                });
            }
            document.getElementById('user-counts').innerHTML = `<b>Cars:</b> ${carCount} &nbsp; <b>Bikes:</b> ${bikeCount}`;
        });
    // Show history toggle
    document.getElementById('show-history-btn').onclick = function() {
        const histDiv = document.getElementById('user-history');
        if (histDiv.style.display === 'none') {
            fetch(`${API_BASE_URL}/history?username=${user.username}`)
                .then(res => res.json())
                .then(data => {
                    let html = '<table style="width:100%;color:white"><tr><th>Vehicle</th><th>Action</th><th>Space</th><th>Type</th><th>Time</th></tr>';
                    (data.history||[]).forEach(item => {
                        html += `<tr><td>${item.vehicle||''}</td><td>${item.action}</td><td>${item.space||''}</td><td>${item.type||''}</td><td>${item.time}</td></tr>`;
                    });
                    html += '</table>';
                    histDiv.innerHTML = html;
                    histDiv.style.display = '';
                });
        } else {
            histDiv.style.display = 'none';
        }
    };
}

        // Add keyboard event listeners for Enter key
        const enterVehicleInput = document.getElementById('enter-vehicle');
        const exitVehicleInput = document.getElementById('exit-vehicle');
        
        if (enterVehicleInput) {
            enterVehicleInput.addEventListener('keypress', function(event) {
                if (event.key === 'Enter') enterVehicle();
            });
        }

        if (exitVehicleInput) {
            exitVehicleInput.addEventListener('keypress', function(event) {
                if (event.key === 'Enter') exitVehicle();
            });
        }
        
        // Add Enter key support for quick vehicle input
        const quickVehicleInput = document.getElementById('quick-vehicle-input');
        if (quickVehicleInput) {
            quickVehicleInput.addEventListener('keypress', function(event) {
                if (event.key === 'Enter') setSelectedVehicle();
            });
        }

        // Pre-booking form handler
        const prebookBtn = document.getElementById('prebook-btn');
        if (prebookBtn) {
            prebookBtn.onclick = function() {
                handlePrebook();
                return false;
            };
        }
        console.log('✓ Parking lot manager initialized');
    }, 100);
});

function updateDateTimeUser(user) {
    const dt = new Date();
    const dateStr = dt.toLocaleDateString();
    const timeStr = dt.toLocaleTimeString();
    document.getElementById('datetime-user').innerHTML = `<b>User:</b> ${user.username} &nbsp; <b>Date:</b> ${dateStr} &nbsp; <b>Time:</b> ${timeStr}`;
    setTimeout(() => updateDateTimeUser(user), 1000);
}

function handlePrebook() {
    const vehicle = document.getElementById('prebook-vehicle').value.trim();
    const date = document.getElementById('prebook-date').value;
    const time = document.getElementById('prebook-time').value;
    const msg = document.getElementById('prebook-message');
    if (!vehicle || !date || !time) {
        msg.textContent = 'Please fill all fields.';
        msg.style.color = 'red';
        return;
    }
    // Here you would send a request to the backend to pre-book
    msg.textContent = `Pre-booked ${vehicle} for ${date} at ${time}! (Backend integration needed)`;
    msg.style.color = 'green';
}

/**
 * Generate parking slots UI
 */
function generateParkingSlots() {
    const container = document.getElementById('slots-container');
    if (!container) {
        console.error('❌ slots-container element not found!');
        return;
    }
    
    console.log(`🔄 Generating ${parkingCapacity} parking slots...`);
    container.innerHTML = '';
    
    for (let i = 1; i <= parkingCapacity; i++) {
        const slot = document.createElement('div');
        slot.className = 'parking-slot available';
        slot.id = `slot-${i}`;
        slot.onclick = () => {
            console.log(`User clicked on slot-${i}`);
            // Randomly allocate space
            const user = JSON.parse(localStorage.getItem('user'));
            const vehicleType = document.querySelector('input[name="vehicle-type"]:checked')?.value || 'car';
            if (!selectedVehicle) {
                alert('Select a vehicle first!');
                return;
            }
            fetch(`${API_BASE_URL}/enter`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    vehicle_number: selectedVehicle,
                    username: user ? user.username : undefined,
                    vehicle_type: vehicleType
                })
            })
            .then(res => res.json())
            .then(data => {
                alert(data.message);
                updateStatus();
            });
        };
            handleSlotClick(i);
        };
        slot.innerHTML = `
            <div class="slot-label">SLOT ${i}</div>
            <div class="slot-icon">⭕</div>
            <div class="slot-vehicle-info hidden"></div>
        `;
        container.appendChild(slot);
    }
    // Add vehicle type selector
    if (!document.getElementById('vehicle-type-selector')) {
        const selector = document.createElement('div');
        selector.id = 'vehicle-type-selector';
        selector.innerHTML = '<label><input type="radio" name="vehicle-type" value="car" checked> Car</label> <label><input type="radio" name="vehicle-type" value="bike"> Bike</label>';
        container.parentNode.insertBefore(selector, container);
    }
    
    
    console.log(`✅ Generated ${parkingCapacity} parking slots successfully`);


/**
 * Set the selected vehicle to park
 */
function setSelectedVehicle() {
    const input = document.getElementById('quick-vehicle-input');
    const vehicleNumber = input.value.trim();
    const display = document.getElementById('selected-vehicle-display');
    
    console.log(`📝 Input value: "${vehicleNumber}"`);
    
    if (!vehicleNumber) {
        selectedVehicle = null;
        display.className = 'selected-vehicle-display empty';
        display.textContent = '⚠️ Please enter a vehicle number';
        console.log('❌ No vehicle entered');
        return;
    }
    
    // Store as entered (will be converted to uppercase on server)
    selectedVehicle = vehicleNumber.toUpperCase();
    display.className = 'selected-vehicle-display active';
    display.textContent = `✅ Ready: ${selectedVehicle} — Click a slot`;
    
    // Clear the input and focus for next entry
    input.value = '';
    input.focus();
    
    console.log(`✅ Selected vehicle: ${selectedVehicle}`);
}

/**
 * Handle parking slot click
 */
function handleSlotClick(slotNumber) {
    console.log(`🖱️ Clicked on slot ${slotNumber}`);
    const slot = document.getElementById(`slot-${slotNumber}`);
    
    if (!slot) {
        console.error(`❌ Could not find slot-${slotNumber}`);
        return;
    }
    
    // If occupied, allow removing the vehicle
    if (slot.classList.contains('occupied')) {
        const vehicleNumber = slot.dataset.vehicle;
        console.log(`This slot is occupied by ${vehicleNumber}`);
        const confirmed = confirm(`Exit vehicle: ${vehicleNumber}?`);
        if (confirmed) {
            exitVehicleByNumber(vehicleNumber);
        }
        return;
    }
    
    // If available slot
    if (slot.classList.contains('available')) {
        console.log(`Slot ${slotNumber} is available`);
        
        // Check if a vehicle is selected
        if (!selectedVehicle) {
            console.warn('❌ No vehicle selected');
            alert('⚠️ Please enter a vehicle number and click "Select Vehicle" first');
            return;
        }
        
        console.log(`🚗 Attempting to book ${selectedVehicle} in slot ${slotNumber}`);
        // Book the vehicle in this slot
        bookVehicleInSlot(selectedVehicle, slotNumber);
    } else {
        console.warn(`⚠️ Slot ${slotNumber} has unknown status`);
    }
}

/**
 * Book a vehicle in a specific slot
 */
function bookVehicleInSlot(vehicleNumber, slotNumber) {
    console.log(`📤 Sending booking request for ${vehicleNumber} to slot ${slotNumber}`);
    const message = document.getElementById('enter-message');
    
    fetch(`${API_BASE_URL}/enter`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ vehicle_number: vehicleNumber })
    })
    .then(response => {
        console.log(`📨 Server response status: ${response.status}`);
        return response.json();
    })
    .then(data => {
        console.log(`📦 Server response:`, data);
        if (data.success) {
            console.log(`✅ Successfully booked ${vehicleNumber}`);
            showMessage(message, `✅ ${vehicleNumber} parked in Slot ${slotNumber}!`, 'success');
            selectedVehicle = null;
            const display = document.getElementById('selected-vehicle-display');
            if (display) {
                display.className = 'selected-vehicle-display empty';
                display.textContent = 'Select another vehicle';
            }
        } else {
            console.error(`❌ Booking failed: ${data.message}`);
            showMessage(message, data.message, 'error');
        }
        updateStatus();
    })
    .catch(error => {
        console.error('❌ Network error:', error);
        showMessage(message, `Error: ${error.message}`, 'error');
    });
}

/**
 * Exit vehicle by number
 */
function exitVehicleByNumber(vehicleNumber) {
    const message = document.getElementById('exit-message');
    
    fetch(`${API_BASE_URL}/exit`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ vehicle_number: vehicleNumber })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showMessage(message, data.message, 'success');
        } else {
            showMessage(message, data.message, 'error');
        }
        updateStatus();
    })
    .catch(error => {
        console.error('Error:', error);
        showMessage(message, 'Error communicating with server', 'error');
    });
}

/**
 * Update the parking lot status display
 */
async function updateStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/status`);
        const data = await response.json();

        // Update parking lot configuration
        parkingCapacity = data.total_capacity;

        // Update status cards
        const occupancyEl = document.getElementById('occupancy');
        const availableEl = document.getElementById('available');
        const capacityEl = document.getElementById('capacity');
        const rateEl = document.getElementById('occupancy-rate');
        
        if (occupancyEl) occupancyEl.textContent = data.occupied_spaces;
        if (availableEl) availableEl.textContent = data.available_spaces;
        if (capacityEl) capacityEl.textContent = data.total_capacity;
        if (rateEl) rateEl.textContent = data.occupancy_rate + '%';

        // Update progress bar
        const progressFill = document.getElementById('progress-fill');
        if (progressFill) {
            progressFill.style.width = data.occupancy_rate + '%';
        }

        // Update parking slots
        updateParkingSlots(data.parked_vehicles);

        // Update parked vehicles list
        updateVehiclesList(data.parked_vehicles);

        // Update history
        updateHistory();
    } catch (error) {
        console.error('❌ Error updating status:', error);
    }
}

/**
 * Update parking slots based on parked vehicles
 */
function updateParkingSlots(parkedVehicles) {
    // Clear the map
    parkedVehiclesMap = {};
    parkedVehicles.forEach(vehicle => {
        parkedVehiclesMap[vehicle] = true;
    });

    // Update slot UI
    for (let i = 1; i <= parkingCapacity; i++) {
        const slot = document.getElementById(`slot-${i}`);
        if (!slot) {
            // Regenerate slots if capacity changed
            console.log('Slot not found, regenerating...');
            generateParkingSlots();
            updateParkingSlots(parkedVehicles);
            return;
        }

        // Check if this slot has a parked vehicle
        const isOccupied = i <= parkedVehicles.length;
        
        if (isOccupied) {
            const vehicleNumber = parkedVehicles[i - 1];
            slot.classList.remove('available');
            slot.classList.add('occupied');
            slot.dataset.vehicle = vehicleNumber;
            slot.innerHTML = `
                <div class="slot-label">SLOT ${i}</div>
                <div class="slot-icon">🚗</div>
                <div class="slot-vehicle-info">${vehicleNumber}</div>
            `;
        } else {
            slot.classList.remove('occupied');
            slot.classList.add('available');
            delete slot.dataset.vehicle;
            slot.innerHTML = `
                <div class="slot-label">SLOT ${i}</div>
                <div class="slot-icon">⭕</div>
                <div class="slot-vehicle-info hidden"></div>
            `;
        }
        
        // RE-ATTACH CLICK HANDLER after updating innerHTML
        slot.onclick = () => {
            console.log(`🖱️ Clicked on slot ${i}`);
            handleSlotClick(i);
        };
    }
}

/**
 * Update the list of parked vehicles
 */
function updateVehiclesList(vehicles) {
    const vehiclesList = document.getElementById('vehicles-list');

    if (vehicles.length === 0) {
        vehiclesList.innerHTML = '<p class="empty-state">No vehicles parked</p>';
        return;
    }

    vehiclesList.innerHTML = vehicles.map(vehicle => `
        <div class="vehicle-card">
            <div class="vehicle-number">${vehicle}</div>
        </div>
    `).join('');
}

/**
 * Update the activity history
 */
async function updateHistory() {
    try {
        const response = await fetch(`${API_BASE_URL}/history`);
        const data = await response.json();
        const historyList = document.getElementById('history-list');

        if (data.history.length === 0) {
            historyList.innerHTML = '<p class="empty-state">No activity yet</p>';
            return;
        }

        // Show latest items first (reverse order)
        historyList.innerHTML = data.history.reverse().map(item => {
            const date = new Date(item.time);
            const timeString = date.toLocaleTimeString();
            const action = item.action === 'entered' ? '🚗 Entered' : '🚪 Exited';
            const actionClass = item.action;

            return `
                <div class="history-item ${actionClass}">
                    <strong>${action}</strong>: ${item.vehicle}
                    <div class="history-time">${timeString}</div>
                </div>
            `;
        }).join('');
    } catch (error) {
        console.error('Error updating history:', error);
    }
}

/**
 * Park a vehicle
 */
async function enterVehicle() {
    const vehicleInput = document.getElementById('enter-vehicle');
    const message = document.getElementById('enter-message');
    const vehicleNumber = vehicleInput.value.trim();

    // Validation
    if (!vehicleNumber) {
        showMessage(message, 'Please enter a vehicle number', 'error');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/enter`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ vehicle_number: vehicleNumber })
        });

        const data = await response.json();

        if (data.success) {
            showMessage(message, data.message, 'success');
            vehicleInput.value = '';
        } else {
            showMessage(message, data.message, 'error');
        }

        updateStatus();
    } catch (error) {
        console.error('Error entering vehicle:', error);
        showMessage(message, 'Error communicating with server', 'error');
    }
}

/**
 * Remove a vehicle from the lot
 */
async function exitVehicle() {
    const vehicleInput = document.getElementById('exit-vehicle');
    const message = document.getElementById('exit-message');
    const vehicleNumber = vehicleInput.value.trim();

    // Validation
    if (!vehicleNumber) {
        showMessage(message, 'Please enter a vehicle number', 'error');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/exit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ vehicle_number: vehicleNumber })
        });

        const data = await response.json();

        if (data.success) {
            showMessage(message, data.message, 'success');
            vehicleInput.value = '';
        } else {
            showMessage(message, data.message, 'error');
        }

        updateStatus();
    } catch (error) {
        console.error('Error exiting vehicle:', error);
        showMessage(message, 'Error communicating with server', 'error');
    }
}

/**
 * Toggle history visibility
 */
function toggleHistory() {
    const historyList = document.getElementById('history-list');
    historyList.classList.toggle('hidden');
}

/**
 * Show a message to the user
 */
function showMessage(element, text, type) {
    element.textContent = text;
    element.className = `message ${type}`;

    // Auto-clear success messages after 3 seconds
    if (type === 'success') {
        setTimeout(() => {
            element.textContent = '';
            element.className = 'message';
        }, 3000);
    }
}
