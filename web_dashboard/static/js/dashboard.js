// Modern Dashboard JavaScript with Smooth Animations
let gpuChart, statusChart;
let dataLoaded = false;
let previousCompletedCount = 0;
let previousRunningJobs = new Set();

// Initialize dashboard with fade-in animation
document.addEventListener('DOMContentLoaded', () => {
    // Add page load animation
    document.body.style.opacity = '0';
    setTimeout(() => {
        document.body.style.transition = 'opacity 0.5s ease';
        document.body.style.opacity = '1';
    }, 100);
    
    initCharts();
    loadDashboardData();
    
    // Refresh every 5 seconds with smooth transitions
    setInterval(() => {
        loadDashboardData(true);
    }, 5000);
    
    // Add smooth scroll behavior
    document.documentElement.style.scrollBehavior = 'smooth';
});

// Initialize charts
function initCharts() {
    // GPU Utilization Chart
    const gpuCtx = document.getElementById('gpu-chart').getContext('2d');
    gpuChart = new Chart(gpuCtx, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'GPU Utilization (%)',
                data: [],
                backgroundColor: 'rgba(96, 165, 250, 0.8)',
                borderColor: 'rgba(96, 165, 250, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            layout: {
                padding: 10
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#334155' }
                },
                x: {
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#334155' }
                }
            },
            plugins: {
                legend: {
                    labels: { color: '#94a3b8' },
                    display: true,
                    position: 'top'
                }
            }
        }
    });

    // Status Distribution Chart
    const statusCtx = document.getElementById('status-chart').getContext('2d');
    statusChart = new Chart(statusCtx, {
        type: 'doughnut',
        data: {
            labels: ['Queued', 'Running', 'Completed', 'Failed'],
            datasets: [{
                data: [0, 0, 0, 0],
                backgroundColor: [
                    'rgba(245, 158, 11, 0.9)',
                    'rgba(16, 185, 129, 0.9)',
                    'rgba(59, 130, 246, 0.9)',
                    'rgba(239, 68, 68, 0.9)'
                ],
                borderColor: [
                    'rgba(245, 158, 11, 1)',
                    'rgba(16, 185, 129, 1)',
                    'rgba(59, 130, 246, 1)',
                    'rgba(239, 68, 68, 1)'
                ],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            layout: {
                padding: 10
            },
            plugins: {
                legend: {
                    labels: { color: '#94a3b8' },
                    display: true,
                    position: 'top'
                }
            }
        }
    });
}

// Load dashboard data
async function loadDashboardData() {
    try {
        // Load statistics
        const statsResponse = await fetch('/api/stats');
        const stats = await statsResponse.json();
        
        updateStats(stats);
        updateCharts(stats);
        
        // Load recent jobs
        const jobsResponse = await fetch('/api/jobs?limit=10');
        const jobs = await jobsResponse.json();
        
        updateJobsTable(jobs);
        
        // Load GPU data
        const gpusResponse = await fetch('/api/gpus');
        const gpus = await gpusResponse.json();
        
        updateGPUChart(gpus);
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
    }
}

// Update statistics with animation
function updateStats(stats) {
    const jobStats = stats.jobs || {};
    const statusCounts = jobStats.status_counts || {};
    
    const totalJobs = jobStats.total_jobs || 0;
    const runningJobs = statusCounts.running || 0;
    const queuedJobs = statusCounts.queued || 0;
    const completedJobs = statusCounts.completed || 0;
    
    // Detect job completions
    if (dataLoaded && completedJobs > previousCompletedCount) {
        const newCompletions = completedJobs - previousCompletedCount;
        showNotification(`✅ ${newCompletions} job(s) completed!`, 'success');
    }
    previousCompletedCount = completedJobs;
    
    animateNumber('total-jobs', totalJobs);
    animateNumber('running-jobs', runningJobs);
    animateNumber('queued-jobs', queuedJobs);
    animateNumber('completed-jobs', completedJobs);
    
    // Update available GPUs
    const gpuMetrics = stats.gpus || {};
    const gpuCount = gpuMetrics.gpu_count || 0;
    document.getElementById('available-gpus').textContent = gpuCount;
}

// Update charts
function updateCharts(stats) {
    const jobStats = stats.jobs || {};
    const statusCounts = jobStats.status_counts || {};
    
    // Update status chart
    statusChart.data.datasets[0].data = [
        statusCounts.queued || 0,
        statusCounts.running || 0,
        statusCounts.completed || 0,
        statusCounts.failed || 0
    ];
    statusChart.update('none'); // Update without animation to prevent resizing
}

// Update GPU chart
function updateGPUChart(gpus) {
    const labels = gpus.map(gpu => `GPU ${gpu.gpu_id}`);
    const data = gpus.map(gpu => gpu.utilization);
    
    gpuChart.data.labels = labels;
    gpuChart.data.datasets[0].data = data;
    gpuChart.update('none'); // Update without animation to prevent resizing
}

// Update jobs table
function updateJobsTable(jobs) {
    const tbody = document.getElementById('jobs-tbody');
    
    if (jobs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6">No jobs found</td></tr>';
        return;
    }
    
    tbody.innerHTML = jobs.map(job => `
        <tr>
            <td><code>${job.job_id.substring(0, 12)}</code></td>
            <td>${job.user}</td>
            <td title="${job.command}">${truncate(job.command, 40)}</td>
            <td><span class="status-badge status-${job.status}">${job.status.toUpperCase()}</span></td>
            <td>${job.gpu_count}</td>
            <td>${formatDate(job.submit_time)}</td>
        </tr>
    `).join('');
}

// Utility functions
function truncate(str, maxLength) {
    return str.length > maxLength ? str.substring(0, maxLength) + '...' : str;
}

function formatDate(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleString();
}

// Animate number changes
function animateNumber(elementId, targetValue) {
    const element = document.getElementById(elementId);
    if (!element) return;
    
    const currentValue = parseInt(element.textContent) || 0;
    if (currentValue === targetValue) return;
    
    const duration = 500; // ms
    const steps = 20;
    const increment = (targetValue - currentValue) / steps;
    const stepDuration = duration / steps;
    
    let currentStep = 0;
    
    const timer = setInterval(() => {
        currentStep++;
        const newValue = Math.round(currentValue + (increment * currentStep));
        element.textContent = newValue;
        
        if (currentStep >= steps) {
            element.textContent = targetValue;
            clearInterval(timer);
        }
    }, stepDuration);
}

// Add loading state helper
function showLoading(show = true) {
    const loadingElements = document.querySelectorAll('.loading-indicator');
    loadingElements.forEach(el => {
        el.style.opacity = show ? '1' : '0';
    });
}

// Show notification toast
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <span class="notification-icon">${type === 'success' ? '✅' : type === 'error' ? '❌' : 'ℹ️'}</span>
        <span class="notification-message">${message}</span>
    `;
    
    // Add to body
    document.body.appendChild(notification);
    
    // Trigger animation
    setTimeout(() => notification.classList.add('show'), 10);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}
