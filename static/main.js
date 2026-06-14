// =====================================================
// RideFleet Pro - main.js (V2 Complete)
// Features: Flash messages, Wallet, Negotiation, Map, Tracking
// =====================================================

// ─────────────────────────────────────────
// FLASH MESSAGES (Auto-dismiss after 4 seconds)
// ─────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  const flashes = document.querySelectorAll(".flash");
  flashes.forEach(f => {
    setTimeout(() => {
      f.style.transition = "opacity 0.4s";
      f.style.opacity    = "0";
      setTimeout(() => f.remove(), 400);
    }, 4000);
  });
});

// ─────────────────────────────────────────
// WALLET FUNCTIONS
// ─────────────────────────────────────────

function refreshWalletBalance() {
    const balanceElement = document.getElementById('wallet_balance');
    if (!balanceElement) return;
    
    fetch('/api/wallet/balance')
        .then(response => response.json())
        .then(data => {
            balanceElement.innerHTML = `PKR ${data.balance.toLocaleString()}`;
        })
        .catch(error => console.error('Wallet refresh error:', error));
}

function addToWallet(amount) {
    fetch('/wallet/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: `amount=${amount}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            refreshWalletBalance();
            showNotification('Money added to wallet!', 'success');
        }
    })
    .catch(error => console.error('Add to wallet error:', error));
}

// Auto-refresh wallet balance every 30 seconds on customer portal
if (document.getElementById('wallet_balance')) {
    refreshWalletBalance();
    setInterval(refreshWalletBalance, 30000);
}

// ─────────────────────────────────────────
// NOTIFICATION SYSTEM
// ─────────────────────────────────────────

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `flash flash-${type}`;
    notification.innerHTML = message;
    notification.style.position = 'fixed';
    notification.style.top = '80px';
    notification.style.right = '20px';
    notification.style.zIndex = '9999';
    notification.style.maxWidth = '350px';
    document.body.appendChild(notification);
    
    setTimeout(() => notification.remove(), 4000);
}

// ─────────────────────────────────────────
// NEGOTIATION FUNCTIONS
// ─────────────────────────────────────────

function showCounterForm(negotiationId, currentOffer) {
    const form = document.getElementById('counter-form-' + negotiationId);
    if (form) {
        form.style.display = 'block';
        const input = form.querySelector('input[name="offered_fare"]');
        if (input && !input.value) {
            input.value = Math.round(parseFloat(currentOffer) * 0.9);
        }
    }
}

function hideCounterForm(negotiationId) {
    const form = document.getElementById('counter-form-' + negotiationId);
    if (form) {
        form.style.display = 'none';
    }
}

// ─────────────────────────────────────────
// DRIVER LOCATION UPDATE (for live tracking)
// ─────────────────────────────────────────

function updateMyLocation() {
    if (!navigator.geolocation) {
        console.log('Geolocation not supported');
        return;
    }
    
    navigator.geolocation.getCurrentPosition(position => {
        fetch('/api/driver/location', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                lat: position.coords.latitude,
                lng: position.coords.longitude
            })
        })
        .then(response => response.json())
        .then(data => {
            console.log('Location updated:', data);
        })
        .catch(error => console.error('Location update error:', error));
    }, error => {
        console.error('Geolocation error:', error);
    });
}

// Start location tracking if on driver portal
if (document.getElementById('driverLocationBtn') || document.querySelector('.driver-location-track')) {
    updateMyLocation();
    setInterval(updateMyLocation, 30000);
}

// ─────────────────────────────────────────
// FORM VALIDATION
// ─────────────────────────────────────────

function validateBookingForm() {
    const typeId = document.getElementById('type_id');
    if (typeId && !typeId.value) {
        showNotification('Please select a vehicle type', 'danger');
        return false;
    }
    
    const useMap = document.querySelector('input[name="use_map"]');
    if (useMap && useMap.value === '1') {
        const pickupLat = document.getElementById('pickup_lat');
        const dropoffLat = document.getElementById('dropoff_lat');
        if ((!pickupLat || !pickupLat.value) || (!dropoffLat || !dropoffLat.value)) {
            showNotification('Please select both pickup and dropoff locations on map', 'danger');
            return false;
        }
    }
    return true;
}

// ─────────────────────────────────────────
// Toggle Schedule Fields (for booking form)
// ─────────────────────────────────────────

function toggleScheduleFields() {
    const bookingType = document.querySelector('select[name="booking_type"]');
    const scheduleDiv = document.getElementById('schedule_fields');
    if (bookingType && scheduleDiv) {
        scheduleDiv.style.display = bookingType.value === 'scheduled' ? 'block' : 'none';
    }
}

// Attach event listener if elements exist
document.addEventListener('DOMContentLoaded', () => {
    const bookingTypeSelect = document.querySelector('select[name="booking_type"]');
    if (bookingTypeSelect) {
        bookingTypeSelect.addEventListener('change', toggleScheduleFields);
        toggleScheduleFields();
    }
});

// ─────────────────────────────────────────
// CONFIRM DIALOGS FOR DANGEROUS ACTIONS
// ─────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.btn-danger, .delete-btn, .cancel-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            if (!confirm('Are you sure you want to perform this action?')) {
                e.preventDefault();
            }
        });
    });
});

// ─────────────────────────────────────────
// EXPORT FUNCTIONS (for reports)
// ─────────────────────────────────────────

function exportToExcel(tableId, filename = 'report') {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    let csv = [];
    const rows = table.querySelectorAll('tr');
    
    rows.forEach(row => {
        const rowData = [];
        row.querySelectorAll('td, th').forEach(cell => {
            rowData.push('"' + cell.innerText.replace(/"/g, '""') + '"');
        });
        csv.push(rowData.join(','));
    });
    
    const blob = new Blob([csv.join('\n')], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${filename}.csv`;
    a.click();
    URL.revokeObjectURL(url);
}

// ─────────────────────────────────────────
// STAR RATING INPUT (for review form)
// ─────────────────────────────────────────

function setRating(rating) {
    const ratingInput = document.getElementById('rating_input');
    if (ratingInput) ratingInput.value = rating;
    
    for (let i = 1; i <= 5; i++) {
        const star = document.getElementById('star_' + i);
        if (star) {
            if (i <= rating) {
                star.style.color = 'var(--accent)';
                star.style.opacity = '1';
            } else {
                star.style.color = 'var(--muted)';
                star.style.opacity = '0.5';
            }
        }
    }
}

// ─────────────────────────────────────────
// PAYMENT METHOD SELECTION HIGHLIGHT
// ─────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    const paymentOpts = document.querySelectorAll('.payment-opt');
    paymentOpts.forEach(opt => {
        const radio = opt.querySelector('input[type="radio"]');
        if (radio) {
            radio.addEventListener('change', () => {
                paymentOpts.forEach(o => o.style.borderColor = 'var(--border)');
                if (radio.checked) {
                    opt.style.borderColor = 'var(--accent)';
                }
            });
        }
    });
});