// Configuration & State
const state = {
    mode: 'medium', // low, medium, high
    gpuUsage: 68,
    cpuUsage: 42,
    temperature: null
};

// Allow overriding backend base via query param ?api=http://host:port
const params = new URLSearchParams(window.location.search);
const apiBase = (params.get('api') || 'http://127.0.0.1:5000').replace(/\/$/, '');
const API_URL = `${apiBase}/data`;
const HISTORY_URL = `${apiBase}/history/today`;
const ANALYTICS_REFRESH_MS = 15000;
const MAX_POINTS = 60; // keep GPU/CPU series and labels aligned

// Colors from CSS
const colors = {
    cyan: '#00f0ff',
    blue: '#2d5bff',
    purple: '#8f00ff',
    green: '#00ff88',
    red: '#ff3366',
    grid: 'rgba(255, 255, 255, 0.05)',
    text: '#9494a0'
};

// DOM Elements
const gpuValEl = document.getElementById('gpuVal');
const cpuValEl = document.getElementById('cpuVal');
const vramValEl = document.getElementById('vramVal');
const tempValEl = document.getElementById('tempVal');
const modeTextEl = document.getElementById('modeText');
const modeIndicator = document.querySelector('.indicator-dot');
const modeBtns = document.querySelectorAll('.mode-btn');
const liveStatusEl = document.getElementById('liveStatus');
const analyticsStatusEl = document.getElementById('analyticsStatus');

// --- Main Chart.js Setup ---
let usageChart;
let powerChart;
let hasSeededLiveData = false;
const initCharts = () => {
    // Shared Chart.js Defaults
    Chart.defaults.color = colors.text;
    Chart.defaults.font.family = "'Inter', sans-serif";

    // 1. Dashboard Line Chart (Real-time usage)
    const usageCanvas = document.getElementById('usageChart');
    if (usageCanvas) {
        const ctxUsage = usageCanvas.getContext('2d');

        // Create Gradient for Line
        const gradientBlue = ctxUsage.createLinearGradient(0, 0, 0, 350);
        gradientBlue.addColorStop(0, 'rgba(45, 91, 255, 0.5)');
        gradientBlue.addColorStop(1, 'rgba(45, 91, 255, 0.0)');

        const gradientPurple = ctxUsage.createLinearGradient(0, 0, 0, 350);
        gradientPurple.addColorStop(0, 'rgba(143, 0, 255, 0.5)');
        gradientPurple.addColorStop(1, 'rgba(143, 0, 255, 0.0)');

        // Generate Initial Data
        const labels = Array.from({ length: 20 }, (_, i) => `-${20 - i}s`);
        const gpuData = Array.from({ length: 20 }, () => 60 + Math.random() * 20);
        const cpuData = Array.from({ length: 20 }, () => 40 + Math.random() * 15);

        usageChart = new Chart(ctxUsage, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'GPU Usage (%)',
                        data: gpuData,
                        borderColor: colors.blue,
                        backgroundColor: gradientBlue,
                        borderWidth: 2,
                        tension: 0.4,
                        fill: true,
                        pointRadius: 0,
                        pointHitRadius: 10,
                    },
                    {
                        label: 'CPU Usage (%)',
                        data: cpuData,
                        borderColor: colors.purple,
                        backgroundColor: gradientPurple,
                        borderWidth: 2,
                        borderDash: [5, 5],
                        tension: 0.4,
                        fill: true,
                        pointRadius: 0,
                        pointHitRadius: 10,
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: { position: 'top', align: 'end', labels: { boxWidth: 10, usePointStyle: true } }
                },
                scales: {
                    y: { min: 0, max: 100, grid: { color: colors.grid }, border: { display: false } },
                    x: { grid: { display: false }, border: { display: false } }
                }
            }
        });
    }
};

// --- Analytics helpers ---
const isToday = (dateObj) => {
    const now = new Date();
    return (
        dateObj.getFullYear() === now.getFullYear() &&
        dateObj.getMonth() === now.getMonth() &&
        dateObj.getDate() === now.getDate()
    );
};

const computeHourlyGpuAverages = (records) => {
    const buckets = Array.from({ length: 24 }, () => []);
    records.forEach((entry) => {
        const ts = entry.timestamp ?? (entry.time_readable ? Date.parse(entry.time_readable) / 1000 : null);
        if (!ts) return;
        const date = new Date(ts * 1000);
        if (!isToday(date)) return;
        const gpu = Number(entry.gpu_usage);
        if (!Number.isFinite(gpu)) return;
        buckets[date.getHours()].push(gpu);
    });

    return buckets.map((bucket) => {
        if (!bucket.length) return null;
        const sum = bucket.reduce((a, b) => a + b, 0);
        return Math.round((sum / bucket.length) * 10) / 10;
    });
};

const renderPowerChart = (records) => {
    const powerCanvas = document.getElementById('powerChart');
    if (!powerCanvas) return;

    const ctxPower = powerCanvas.getContext('2d');
    const labels = Array.from({ length: 24 }, (_, h) => `${String(h).padStart(2, '0')}:00`);
    const hourly = computeHourlyGpuAverages(records);

    if (!hourly.some((v) => v !== null)) {
        if (analyticsStatusEl) analyticsStatusEl.textContent = "No readings yet for today.";
        return;
    }

    if (powerChart) powerChart.destroy();

    powerChart = new Chart(ctxPower, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Avg GPU Usage (%) - Today',
                data: hourly,
                backgroundColor: 'rgba(45, 91, 255, 0.6)',
                borderRadius: 4,
                hoverBackgroundColor: colors.cyan
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                y: { grid: { color: colors.grid }, border: { display: false }, suggestedMax: 100 },
                x: { grid: { display: false }, border: { display: false } }
            }
        }
    });

    if (analyticsStatusEl) analyticsStatusEl.textContent = "Showing today's averages (auto-refreshing).";
};

const fetchHistoryForAnalytics = async () => {
    try {
        const response = await fetch(HISTORY_URL);
        if (!response.ok) throw new Error('Backend error');
        const history = await response.json();
        renderPowerChart(history);
    } catch (error) {
        if (analyticsStatusEl) analyticsStatusEl.textContent = "Unable to load history from backend.";
    }
};

const pushChartPoint = (newGpu, newCpu) => {
    if (!usageChart) return;

    const datasetGpu = usageChart.data.datasets[0].data;
    const datasetCpu = usageChart.data.datasets[1].data;
    const labels = usageChart.data.labels;

    datasetGpu.push(newGpu);
    datasetCpu.push(newCpu);
    labels.push(new Date().toLocaleTimeString());

    // Keep all series in lockstep to avoid misaligned points
    if (datasetGpu.length > MAX_POINTS) datasetGpu.shift();
    if (datasetCpu.length > MAX_POINTS) datasetCpu.shift();
    if (labels.length > MAX_POINTS) labels.shift();

    usageChart.update();
};

const normalizeModeToButton = (modeText) => {
    const normalized = (modeText || '').toLowerCase();
    if (normalized.includes('low')) return 'low';
    if (normalized.includes('high')) return 'high';
    return 'medium';
};

const syncLiveMetrics = (entry) => {
    const gpu = Math.round(entry.gpu_usage ?? 0);
    const cpu = Math.round(entry.cpu_usage ?? state.cpuUsage ?? 0);
    const temperature = entry.temperature;
    const vramUsage = entry.vram_usage;
    const vramUsed = entry.vram_used_gb;
    const vramTotal = entry.vram_total_gb;

    state.gpuUsage = gpu;
    state.cpuUsage = cpu;
    state.temperature = temperature;

    if (gpuValEl) gpuValEl.textContent = `${gpu}%`;
    if (cpuValEl) cpuValEl.textContent = `${cpu}%`;
    if (vramValEl) {
        if (vramUsage != null && vramUsed != null && vramTotal != null) {
            vramValEl.textContent = `${vramUsage}% • ${vramUsed}/${vramTotal} GB`;
        } else if (vramUsage != null) {
            vramValEl.textContent = `${vramUsage}%`;
        } else {
            vramValEl.textContent = '--';
        }
    }
    if (tempValEl) tempValEl.textContent = temperature == null ? '-- C' : `${temperature} C`;
    if (modeTextEl && entry.mode) modeTextEl.textContent = entry.mode;

    const mappedMode = normalizeModeToButton(entry.mode);
    state.mode = mappedMode;
    modeBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.mode === mappedMode);
    });
    if (modeIndicator) modeIndicator.className = 'indicator-dot ' + mappedMode;

    pushChartPoint(gpu, cpu);
};

const fetchLiveData = async () => {
    try {
        const response = await fetch(API_URL);
        if (!response.ok) {
            throw new Error('Backend error');
        }

        const data = await response.json();
        if (!Array.isArray(data) || data.length === 0) {
            if (liveStatusEl) liveStatusEl.textContent = 'Backend is running, waiting for GPU data...';
            return;
        }

        // Seed chart with real history on first load to avoid stale placeholder data
        if (usageChart && !hasSeededLiveData) {
            const recent = data.slice(-MAX_POINTS);
            usageChart.data.labels = recent.map((entry) => {
                const ts = entry.timestamp ?? Date.parse(entry.time_readable || '') / 1000;
                return ts ? new Date(ts * 1000).toLocaleTimeString() : '';
            });
            usageChart.data.datasets[0].data = recent.map((entry) => entry.gpu_usage ?? 0);
            usageChart.data.datasets[1].data = recent.map((entry) => entry.cpu_usage ?? 0);
            hasSeededLiveData = true;
            usageChart.update();
        }

        syncLiveMetrics(data[data.length - 1]);
        if (liveStatusEl) liveStatusEl.textContent = 'Live GPU data connected.';
    } catch (error) {
        if (liveStatusEl) liveStatusEl.textContent = 'Unable to reach local backend on port 5000.';
    }
};

// --- Mode Switching Logic ---
const updateMode = (mode) => {
    state.mode = mode;

    // Update active class on buttons
    modeBtns.forEach(btn => {
        if (btn.dataset.mode === mode) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });

    // Update indicator UI
    if (modeIndicator) modeIndicator.className = 'indicator-dot ' + mode;

    // Map mode to text
    const textMap = {
        'low': 'Low (Energy Saving)',
        'medium': 'Medium (Balanced)',
        'high': 'High (Performance Priority)'
    };
    if (modeTextEl) modeTextEl.textContent = textMap[mode];
};

// --- Auth Modal Logic ---
const authModal = document.getElementById('authModal');
const loginBtn = document.getElementById('loginBtn');
const signupBtn = document.getElementById('signupBtn');
const closeModal = document.getElementById('closeModal');
const authTabs = document.querySelectorAll('.auth-tab');
const submitBtn = document.getElementById('submitBtn');
const nameGroup = document.getElementById('nameGroup');

const openModal = (type) => {
    if (!authModal) return;
    authModal.classList.add('active');
    switchTab(type);
};

const switchTab = (type) => {
    authTabs.forEach(t => t.classList.remove('active'));
    document.querySelector(`.auth-tab[data-tab="${type}"]`).classList.add('active');

    if (type === 'signup') {
        nameGroup.style.display = 'block';
        submitBtn.textContent = 'Create Account';
    } else {
        nameGroup.style.display = 'none';
        submitBtn.textContent = 'Login To Dashboard';
    }
};

// --- Event Listeners Integration ---
document.addEventListener('DOMContentLoaded', () => {
    // Initialize Plugins
    initCharts();
    fetchLiveData();
    setInterval(fetchLiveData, 3000);
    if (document.getElementById('powerChart')) {
        fetchHistoryForAnalytics();
        setInterval(fetchHistoryForAnalytics, ANALYTICS_REFRESH_MS);
    }

    // Mode Buttons
    modeBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            updateMode(e.currentTarget.dataset.mode);
        });
    });

    // Modal Triggers
    if (loginBtn) loginBtn.addEventListener('click', () => openModal('login'));
    if (signupBtn) signupBtn.addEventListener('click', () => openModal('signup'));
    const heroSignupBtn = document.getElementById('heroSignupBtn');
    if (heroSignupBtn) heroSignupBtn.addEventListener('click', () => openModal('signup'));
    if (closeModal) closeModal.addEventListener('click', () => authModal.classList.remove('active'));

    // Close modal on outside click
    authModal.addEventListener('click', (e) => {
        if (e.target === authModal) authModal.classList.remove('active');
    });

    authTabs.forEach(tab => {
        tab.addEventListener('click', (e) => switchTab(e.target.dataset.tab));
    });

    // Scroll Reveal Animation (Intersection Observer)
    const revealElements = document.querySelectorAll('.reveal');
    const revealOptions = { threshold: 0.1, rootMargin: "0px 0px -50px 0px" };

    const revealObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('active');
                observer.unobserve(entry.target);
            }
        });
    }, revealOptions);

    revealElements.forEach(el => revealObserver.observe(el));

    // Fallback force reveal after 300ms for safety on very short pages
    setTimeout(() => {
        document.querySelectorAll('.reveal').forEach(el => el.classList.add('active'));
    }, 300);
});
