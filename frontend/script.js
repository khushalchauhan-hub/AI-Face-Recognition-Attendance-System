// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// DOM Elements
let currentDateTime = document.getElementById('currentDateTime');
let totalStudents = document.getElementById('totalStudents');
let todayPresent = document.getElementById('todayPresent');
let todayTotal = document.getElementById('todayTotal');
let attendanceRate = document.getElementById('attendanceRate');
let recentActivity = document.getElementById('recentActivity');
let deptStats = document.getElementById('deptStats');
let cameraFeed = document.getElementById('cameraFeed');


// Charts
let attendanceChart;
let rateChart;

// Initialize the dashboard
document.addEventListener('DOMContentLoaded', function() {
    // Update current date and time
    updateDateTime();
    setInterval(updateDateTime, 1000);
    async function loadDashboardData() {
    try {
        const response = await fetch(`${API_BASE_URL}/analytics/dashboard`);
        const data = await response.json();
        
        if (data.success) {
            totalStudents.textContent = data.today_stats.total;
            todayPresent.textContent = data.today_stats.present;
            todayTotal.textContent = data.today_stats.total;

            const rate = data.today_stats.total > 0 
                ? (data.today_stats.present / data.today_stats.total * 100).toFixed(1)
                : 0;

            attendanceRate.textContent = `${rate}%`;
        }
    } catch (error) {
        console.error('Error:', error);
    }
}
    
    // Initialize charts
    initializeCharts();
    
    // Load recent activity
    loadRecentActivity();
    
    // Load department statistics
    loadDepartmentStats();
    
    // Setup event listeners
    setupEventListeners();
});

// Update current date and time
function updateDateTime() {
    const now = new Date();
    const options = { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    };
    currentDateTime.textContent = now.toLocaleDateString('en-US', options);
}

// Load dashboard statistics
async function loadDashboardData() {
    try {
        const response = await fetch(`${API_BASE_URL}/analytics/dashboard`);
        const data = await response.json();
        
        if (data.success) {
            // Update statistics
            totalStudents.textContent = data.today_stats.total;
            todayPresent.textContent = data.today_stats.present;
            todayTotal.textContent = data.today_stats.total;
            
            // Calculate attendance rate
            const rate = data.today_stats.total > 0 
                ? (data.today_stats.present / data.today_stats.total * 100).toFixed(1)
                : 0;
            attendanceRate.textContent = `${rate}%`;
            
            // Update rate chart
            updateRateChart(rate);
        }
    } catch (error) {
        console.error('Error loading dashboard data:', error);
    }
}

// Initialize charts
function initializeCharts() {
    // Weekly attendance chart
    const ctx = document.getElementById('attendanceChart').getContext('2d');
    attendanceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Attendance',
                data: [65, 78, 85, 72, 90, 88, 82],
                borderColor: '#4A90E2',
                backgroundColor: 'rgba(74, 144, 226, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            }
        }
    });
    
    // Attendance rate donut chart
    const rateCtx = document.getElementById('rateChart').getContext('2d');
    rateChart = new Chart(rateCtx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [85, 15],
                backgroundColor: ['#50C878', '#E0E0E0'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: false,
            cutout: '70%',
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    enabled: false
                }
            }
        }
    });
}

// Update rate chart
function updateRateChart(rate) {
    rateChart.data.datasets[0].data = [rate, 100 - rate];
    rateChart.update();
}

// Load recent activity
async function loadRecentActivity() {
    try {
        const response = await fetch(`${API_BASE_URL}/analytics/dashboard`);
        const data = await response.json();
        
        if (data.success) {
            recentActivity.innerHTML = '';
            
            data.recent_activity.forEach(activity => {
                const activityItem = document.createElement('div');
                activityItem.className = 'activity-item';
                
                const icon = activity.attendance_method === 'face' ? 'fa-camera' :
                            activity.attendance_method === 'qr' ? 'fa-qrcode' : 'fa-keyboard';
                
                const time = new Date(activity.check_in_time).toLocaleTimeString([], { 
                    hour: '2-digit', 
                    minute: '2-digit' 
                });
                
                activityItem.innerHTML = `
                    <i class="fas ${icon}"></i>
                    <div>
                        <strong>${activity.full_name}</strong> 
                        checked in via ${activity.attendance_method}
                        <span class="activity-time">${time}</span>
                    </div>
                `;
                
                recentActivity.appendChild(activityItem);
            });
        }
    } catch (error) {
        console.error('Error loading recent activity:', error);
    }
}

// Load department statistics
async function loadDepartmentStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/analytics/dashboard`);
        const data = await response.json();
        
        if (data.success && data.department_stats) {
            deptStats.innerHTML = '';
            
            data.department_stats.forEach(dept => {
                const deptItem = document.createElement('div');
                deptItem.className = 'dept-stat-item';
                deptItem.style.background = getRandomGradient();
                
                deptItem.innerHTML = `
                    <h4>${dept.department}</h4>
                    <p>${dept.total_students} Students</p>
                    <div class="stat-value">${dept.attendance_rate}%</div>
                `;
                
                deptStats.appendChild(deptItem);
            });
        }
    } catch (error) {
        console.error('Error loading department stats:', error);
    }
}

// Setup event listeners
function setupEventListeners() {
    // Face attendance modal
    const faceModal = document.getElementById('faceAttendanceModal');
    const closeModal = document.querySelector('.close-modal');
    
    if (closeModal) {
        closeModal.addEventListener('click', () => {
            faceModal.style.display = 'none';
            stopCamera();
        });
    }
   
    
    // Chart filter
    const chartFilter = document.getElementById('chartFilter');
    if (chartFilter) {
        chartFilter.addEventListener('change', updateChartData);
    }
    startCamera();
}

// Quick action functions
function takeFaceAttendance() {
    const modal = document.getElementById('faceAttendanceModal');
    modal.style.display = 'flex';
    startCamera();
}

function openQRScanner() {
    window.location.href = 'qr-scanner.html';
}

    window.addNewStudent = function() {
        showStudentRegistrationModal();
}


function generateReport() {
    // Generate and download report
    window.open(`${API_BASE_URL}/reports/daily?date=${getCurrentDate()}`, '_blank');
}

function viewAnalytics() {
    window.location.href = 'analytics.html';
}

function backupSystem() {
    fetch(`${API_BASE_URL}/backup/database`, { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification('Backup created successfully!', 'success');
            }
        });
}

// Camera functions
async function startCamera() {
    const faceStatus = document.getElementById('faceStatus'); // 🔥 FIX

    try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                width: { ideal: 1280 },
                height: { ideal: 720 }
            } 
        });

        cameraFeed.srcObject = stream;

        if (faceStatus) {
            faceStatus.innerHTML = '<i class="fas fa-user"></i><span>Ready to recognize...</span>';
        }

    } catch (error) {
        console.error('Error accessing camera:', error);

        if (faceStatus) {
            faceStatus.innerHTML = '<i class="fas fa-exclamation-triangle"></i><span>Camera access denied</span>';
        }
    }
}

async function captureFace() {
    console.log("Face function called 🔥");
    const faceStatus = document.getElementById('faceStatus'); // 🔥 yahan add
    if (!cameraFeed.srcObject) return;
    
    // Create canvas to capture image
    const canvas = document.createElement('canvas');
    canvas.width = cameraFeed.videoWidth;
    canvas.height = cameraFeed.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(cameraFeed, 0, 0, canvas.width, canvas.height);
    
    // Convert to blob
    canvas.toBlob(async (blob) => {
        const formData = new FormData();
        formData.append('image', blob, 'face.jpg');
        formData.append('location', 'Main Hall');
        
        faceStatus.innerHTML = '<i class="fas fa-spinner fa-spin"></i><span>Recognizing face...</span>';
        
        try {
            const response = await fetch(`${API_BASE_URL}/attendance/mark/face`, {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {

    faceStatus.innerHTML = `
        <i class="fas fa-check-circle" style="color:#50C878;"></i>
        <span>Recognized: ${data.student.full_name} (${data.confidence}%)</span>
    `;

    // ✅ WhatsApp yahi hona chahiye
    if (typeof sendWhatsAppAPI === "function" && data.student.phone) { sendWhatsAppAPI(data.student.phone, `Hello ${data.student.full_name}, your attendance is marked ✅`); }

    // ✅ Notification bhi yahi
    showNotification(`Attendance marked for ${data.student.full_name}`, 'success');

    setTimeout(() => {
        loadDashboardData();
    }, 2000);

} else {

    faceStatus.innerHTML = `
        <i class="fas fa-times-circle" style="color:#FF6B6B;"></i>
        <span>${data.error}</span>
    `;

    if (data.suggestions && data.suggestions.length > 0) {
        showSuggestions(data.suggestions);
    }
}
        } catch (error) {
            faceStatus.innerHTML = `
                <i class="fas fa-exclamation-triangle" style="color: #FFA500;"></i>
                <span>Recognition failed. Try again.</span>
            `;
        }
    }, 'image/jpeg');
}

// Utility functions
function getRandomGradient() {
    const gradients = [
        'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
        'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
        'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
        'linear-gradient(135deg, #fa709a 0%, #fee140 100%)'
    ];
    return gradients[Math.floor(Math.random() * gradients.length)];
}

function getCurrentDate() {
    const now = new Date();
    return now.toISOString().split('T')[0];
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    // Style the notification
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#50C878' : '#4A90E2'};
        color: white;
        padding: 15px 25px;
        border-radius: 10px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.2);
        display: flex;
        align-items: center;
        gap: 15px;
        z-index: 10000;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    // Remove notification after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

function showSuggestions(suggestions) {
    const suggestionsDiv = document.createElement('div');
    suggestionsDiv.className = 'suggestions';
    suggestionsDiv.innerHTML = `
        <h4>Did you mean?</h4>
        ${suggestions.map(s => `
            <div class="suggestion-item">
                <span>${s.student_id}</span>
                <span>${s.confidence}% match</span>
            </div>
        `).join('')}
    `;
    
    faceStatus.appendChild(suggestionsDiv);
}

// Update chart based on filter
function updateChartData() {
    const filter = document.getElementById('chartFilter').value;
    
    // Simulate different data based on filter
    let labels, data;
    switch(filter) {
        case 'week':
            labels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
            data = [65, 78, 85, 72, 90, 88, 82];
            break;
        case 'month':
            labels = ['Week 1', 'Week 2', 'Week 3', 'Week 4'];
            data = [75, 82, 79, 85];
            break;
        case 'year':
            labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
            data = [72, 75, 78, 82, 85, 88, 90, 87, 84, 81, 79, 76];
            break;
    }
    
    attendanceChart.data.labels = labels;
    attendanceChart.data.datasets[0].data = data;
    attendanceChart.update();
}
async function sendWhatsAppAPI(phone, message) {
    try {
        const res = await fetch('http://localhost:5000/api/send-whatsapp', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ phone, message })
        });

        const data = await res.json();

        if (data.success) {
            console.log("Message sent ✅");
        } else {
            console.log("Error:", data.error);
        }
    } catch (err) {
        console.log("Server error", err);
    }
}


// Student registration modal
function showStudentRegistrationModal() {

    const existing = document.querySelector('.modal-overlay');
    if (existing) existing.remove();

    const modal = document.createElement('div');
    modal.classList.add('modal-overlay');

    modal.innerHTML = `
    <div style="
        position:fixed;
        top:0; left:0;
        width:100%; height:100%;
        background:rgba(0,0,0,0.5);
        display:flex;
        justify-content:center;
        align-items:center;
        z-index:1000;
    ">
        <div style="
            background:white;
            padding:25px;
            border-radius:12px;
            width:400px;
        ">
            <h2 style="margin-bottom:15px;">Add Student</h2>

            <input placeholder="Student ID" style="
                width:100%;
                padding:10px;
                margin:10px 0;
                border-radius:6px;
                border:1px solid #ccc;
            ">

            <input placeholder="Full Name" style="
                width:100%;
                padding:10px;
                margin:10px 0;
                border-radius:6px;
                border:1px solid #ccc;
            ">

            <div style="display:flex; gap:10px; margin-top:15px;">
                <button style="
                    flex:1;
                    background:#4A90E2;
                    color:white;
                    padding:10px;
                    border:none;
                    border-radius:6px;
                    cursor:pointer;
                ">
                    Register Student
                </button>

                <button onclick="this.closest('.modal-overlay').remove()" style="
                    flex:1;
                    background:#eee;
                    padding:10px;
                    border:none;
                    border-radius:6px;
                    cursor:pointer;
                ">
                    Cancel
                </button>
            </div>
        </div>
    </div>
    `;

    document.body.appendChild(modal);
}
    


    `;
    
    document.body.appendChild(modal);

document.getElementById("registerBtn").addEventListener("click", async () => {

    const inputs = document.querySelectorAll(".modal-box input");

    const formData = new FormData();
    formData.append("student_id", inputs[0].value);
    formData.append("full_name", inputs[1].value);
    formData.append("email", inputs[2].value);
    formData.append("phone", inputs[3].value);

    const fileInput = document.getElementById("studentImage");

    if (fileInput.files.length === 0) {
        alert("Please upload at least 1 image 📸");
        return;
    }

    for (let i = 0; i < fileInput.files.length; i++) {
        formData.append("face_images", fileInput.files[i]);
    }

    const res = await fetch("http://localhost:5000/api/students/register", {
        method: "POST",
        body: formData
    });

    const data = await res.json();

    if (data.success) {
        alert("Student Registered + AI Ready 🔥");
        location.reload();
    } else {
        alert("Error: " + data.error);
    }
});
    
    // Handle form submission
    const form = modal.querySelector('#studentRegistrationForm');
    form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const formData = new FormData(form);

    let id = formData.get("student_id");
    let name = formData.get("full_name");
    let phone = formData.get("phone");

    // 🔥 Table me add kar
    const table = document.getElementById("studentTableBody");

    const newRow = `
       

    table.innerHTML += newRow;

    // 🔥 Modal close
    modal.remove();

    // 🔥 Reset form
    form.reset();

        
        try {
            const response = await fetch(`${API_BASE_URL}/students/register`, {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                showNotification('Student registered successfully!', 'success');
                modal.remove();
                loadDashboardData();
            } else {
                showNotification(data.error, 'warning');
            }
        } catch (error) {
            showNotification('Registration failed. Please try again.', 'warning');
        }
    ;
