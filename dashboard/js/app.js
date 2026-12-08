
console.log("SMART_ENVIRONMENT APP.JS EXECUTED");

// ==========================================
// 1. AUTHENTICATION
// ==========================================

const API_URL = "";
let isLoading = false;

// Suppression de l'ancien token localStorage
// (ancienne méthode d'authentification)
localStorage.removeItem("access_token");

// ==========================================
// 2. CHARTS VARIABLES
// ==========================================

let temperatureChart = null;
let humidityChart = null;
let co2Chart = null;

let currentMeasurements = [];

// ==========================================
// 3. UTILITY FUNCTIONS
// ==========================================

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

function formatDate(value) {
    if (!value) return "--";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return "--";

    return date.toLocaleString("fr-FR");
}

// ==========================================
// 4. API REQUESTS - HTTPONLY COOKIE
// ==========================================

async function apiGet(endpoint) {

    const response = await fetch(API_URL + endpoint, {
        method: "GET",
        credentials: "same-origin",
        headers: {
            "Accept": "application/json"
        }
    });

    if (response.status === 401) {
        window.location.replace("/login-page");
        throw new Error("Session expirée. Veuillez vous reconnecter.");
    }

    if (!response.ok) {
        throw new Error(`Erreur API ${endpoint}: ${response.status}`);
    }

    return await response.json();
}

// ==========================================
// 5. OVERVIEW STATISTICS
// ==========================================

function updateOverview(rooms, measurements, alerts, actuators) {

    document.getElementById("totalRooms").textContent =
        rooms.length;

    document.getElementById("totalAlerts").textContent =
        alerts.length;

    const activeActuators = actuators.filter(
        actuator => actuator.state === "ON"
    ).length;

    document.getElementById("activeActuators").textContent =
        activeActuators;

    document.getElementById("totalMeasurements").textContent =
        measurements.length;
}

// ==========================================
// 6. LATEST MEASUREMENT PER ROOM
// ==========================================

function getLatestMeasurements(measurements) {

    const latest = new Map();

    measurements.forEach(measurement => {

        const existing = latest.get(measurement.room_id);

        if (
            !existing ||
            new Date(measurement.timestamp) >
            new Date(existing.timestamp)
        ) {
            latest.set(measurement.room_id, measurement);
        }
    });

    return latest;
}

// ==========================================
// 7. DISPLAY ROOMS
// ==========================================

function displayRooms(rooms, measurements, actuators) {

    const container = document.getElementById("roomsContainer");

    const latestMeasurements =
        getLatestMeasurements(measurements);

    container.innerHTML = "";

    if (rooms.length === 0) {
        container.textContent = "Aucune salle disponible.";
        return;
    }

    rooms.forEach(room => {

        const measurement = latestMeasurements.get(room.room_id);

        const actuator = actuators.find(
            item => item.room_id === room.room_id
        );

        const status = measurement?.status || "UNKNOWN";

        let statusClass = "status-normal";

        if (status === "ATTENTION") {
            statusClass = "status-attention";
        } else if (status === "CRITICAL") {
            statusClass = "status-critical";
        } else if (status !== "NORMAL") {
            statusClass = "";
        }

        const temperature = measurement
            ? Number(measurement.temperature).toFixed(1) + " °C"
            : "--";

        const humidity = measurement
            ? Number(measurement.humidity).toFixed(1) + " %"
            : "--";

        const co2 = measurement
            ? Number(measurement.co2).toFixed(0) + " ppm"
            : "--";

        const ventilation = actuator?.state || "UNKNOWN";

        const card = document.createElement("article");

        card.className = "room-card";

        card.innerHTML = `
            <h3>${escapeHTML(room.name)}</h3>

            <p>
                ${escapeHTML(room.room_id)}
                | ${escapeHTML(room.room_type)}
                | Capacity: ${escapeHTML(room.capacity)}
            </p>

            <div class="room-metrics">

                <div class="metric">
                    <span>Temperature</span>
                    <strong>${temperature}</strong>
                </div>

                <div class="metric">
                    <span>Humidity</span>
                    <strong>${humidity}</strong>
                </div>

                <div class="metric">
                    <span>CO₂</span>
                    <strong>${co2}</strong>
                </div>

                <div class="metric">
                    <span>Ventilation</span>
                    <strong>${escapeHTML(ventilation)}</strong>
                </div>

            </div>

            <span class="room-status ${statusClass}">
                ${escapeHTML(status)}
            </span>
        `;

        container.appendChild(card);
    });
}

// ==========================================
// 8. DISPLAY ALERTS
// ==========================================

function displayAlerts(alerts) {

    const table = document.getElementById("alertsTable");

    table.innerHTML = "";

    if (alerts.length === 0) {
        table.innerHTML = `
            <tr>
                <td colspan="4">Aucune alerte enregistrée.</td>
            </tr>
        `;
        return;
    }

    alerts.slice(0, 20).forEach(alert => {

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${escapeHTML(alert.room_id)}</td>
            <td>${escapeHTML(alert.message)}</td>
            <td>${escapeHTML(alert.severity)}</td>
            <td>${escapeHTML(formatDate(alert.timestamp))}</td>
        `;

        table.appendChild(row);
    });
}

// ==========================================
// 9. DISPLAY COMMAND HISTORY
// ==========================================

function displayCommands(commands) {

    const table = document.getElementById("commandsTable");

    table.innerHTML = "";

    if (commands.length === 0) {
        table.innerHTML = `
            <tr>
                <td colspan="5">Aucune commande enregistrée.</td>
            </tr>
        `;
        return;
    }

    commands.slice(0, 20).forEach(command => {

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${escapeHTML(command.room_id)}</td>
            <td>${escapeHTML(command.actuator_id)}</td>
            <td>${escapeHTML(command.action)}</td>
            <td>${escapeHTML(command.mode)}</td>
            <td>${escapeHTML(formatDate(command.timestamp))}</td>
        `;

        table.appendChild(row);
    });
}

// ==========================================
// 10. ENVIRONMENTAL HISTORY - CHARTS
// ==========================================

function getRoomHistory(roomId) {

    return currentMeasurements
        .filter(item => item.room_id === roomId)
        .sort((a, b) =>
            new Date(a.timestamp) - new Date(b.timestamp)
        );
}

function createChart(canvasId, label, values, labels, color, unit) {

    const canvas = document.getElementById(canvasId);

    if (!canvas || typeof Chart === "undefined") {
        console.error("Canvas ou Chart.js introuvable:", canvasId);
        return null;
    }

    return new Chart(canvas, {

        type: "line",

        data: {
            labels: labels,

            datasets: [{
                label: label,
                data: values,
                borderColor: color,
                backgroundColor: color + "22",
                borderWidth: 2,
                fill: true,
                tension: 0.3,
                pointRadius: 2,
                pointHoverRadius: 5
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            interaction: {
                intersect: false,
                mode: "index"
            },

            plugins: {
                legend: {
                    display: true
                }
            },

            scales: {
                y: {
                    beginAtZero: false,
                    title: {
                        display: true,
                        text: unit
                    }
                },

                x: {
                    title: {
                        display: true,
                        text: "Time"
                    }
                }
            }
        }
    });
}

function updateCharts() {

    const roomSelector = document.getElementById("historyRoom");

    if (!roomSelector) return;

    if (typeof Chart === "undefined") {
        console.error("Chart.js n'est pas chargé.");
        return;
    }

    const roomId = roomSelector.value;

    const history = getRoomHistory(roomId);

    const labels = history.map(item =>
        new Date(item.timestamp).toLocaleTimeString("fr-FR")
    );

    const temperatures = history.map(item =>
        Number(item.temperature)
    );

    const humidities = history.map(item =>
        Number(item.humidity)
    );

    const co2Values = history.map(item =>
        Number(item.co2)
    );

    if (temperatureChart) temperatureChart.destroy();
    if (humidityChart) humidityChart.destroy();
    if (co2Chart) co2Chart.destroy();

    temperatureChart = createChart(
        "temperatureChart",
        "Temperature",
        temperatures,
        labels,
        "#ff6384",
        "°C"
    );

    humidityChart = createChart(
        "humidityChart",
        "Humidity",
        humidities,
        labels,
        "#36a2eb",
        "%"
    );

    co2Chart = createChart(
        "co2Chart",
        "CO₂",
        co2Values,
        labels,
        "#9966ff",
        "ppm"
    );

    if (history.length === 0) {
        console.warn("Aucune mesure disponible pour", roomId);
    }
}

const historyRoom = document.getElementById("historyRoom");

if (historyRoom) {
    historyRoom.addEventListener("change", updateCharts);
}

// ==========================================
// 11. LOAD DASHBOARD
// ==========================================

async function loadDashboard() {

    if (isLoading) return;

    isLoading = true;

    try {

        const [
            rooms,
            measurements,
            alerts,
            actuators,
            commands
        ] = await Promise.all([

            apiGet("/rooms"),
            apiGet("/measurements"),
            apiGet("/alerts"),
            apiGet("/actuators"),
            apiGet("/commands")

        ]);

        currentMeasurements = measurements;

        updateOverview(
            rooms,
            measurements,
            alerts,
            actuators
        );

        displayRooms(
            rooms,
            measurements,
            actuators
        );

        displayAlerts(alerts);

        displayCommands(commands);

        updateCharts();

        document.getElementById("lastUpdate").textContent =
            "Last update: " +
            new Date().toLocaleTimeString("fr-FR");

    } catch (error) {

        console.error("Dashboard error:", error);

        document.getElementById("lastUpdate").textContent =
            "Erreur de chargement des données";

    } finally {

        isLoading = false;
    }
}

// ==========================================
// 12. LOGOUT
// ==========================================

const logoutButton = document.getElementById("logoutButton");

if (logoutButton) {

    logoutButton.addEventListener("click", async () => {

        logoutButton.disabled = true;

        try {

            await fetch("/logout", {
                method: "POST",
                credentials: "same-origin"
            });

        } catch (error) {

            console.error("Erreur de déconnexion:", error);

        } finally {

            window.location.replace("/login-page");

        }

    });

}

// ==========================================
// 13. INITIALIZATION
// ==========================================

loadDashboard();

// Actualisation automatique toutes les 5 secondes
setInterval(loadDashboard, 5000);
