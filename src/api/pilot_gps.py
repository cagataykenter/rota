"""GPS tracking component for the pilot app.

Renders a JavaScript-based geolocation tracker using
st.components.v1.html() with navigator.geolocation.watchPosition().
Points are batched and POSTed to the FastAPI GPS ingest endpoint.
"""

from __future__ import annotations

import streamlit.components.v1 as components

_GPS_TRACKER_HTML = """
<div id="gps-tracker" style="
    font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    padding: 12px; background: #f8f9fa; border-radius: 8px;
    max-width: 400px; margin: 0 auto;
">
    <div id="status" style="
        padding: 8px; margin-bottom: 8px; border-radius: 4px;
        background: #e9ecef; text-align: center; font-size: 14px;
    ">GPS hazirlanıyor...</div>

    <div id="stats" style="display:none; margin-bottom: 8px;">
        <div style="display:flex; justify-content:space-around; text-align:center;">
            <div>
                <div style="font-size:20px; font-weight:bold;" id="duration">0:00</div>
                <div style="font-size:11px; color:#666;">Sure</div>
            </div>
            <div>
                <div style="font-size:20px; font-weight:bold;" id="points">0</div>
                <div style="font-size:11px; color:#666;">Nokta</div>
            </div>
            <div>
                <div style="font-size:20px; font-weight:bold;" id="accuracy">--</div>
                <div style="font-size:11px; color:#666;">Hassasiyet (m)</div>
            </div>
        </div>
    </div>

    <div style="display:flex; gap:8px;">
        <button id="startBtn" onclick="startTracking()" style="
            flex:1; padding:10px; border:none; border-radius:6px;
            background:#28a745; color:white; font-size:14px; cursor:pointer;
        ">Takibi Baslat</button>
        <button id="stopBtn" onclick="stopTracking()" style="
            flex:1; padding:10px; border:none; border-radius:6px;
            background:#dc3545; color:white; font-size:14px; cursor:pointer;
            display:none;
        ">Takibi Durdur</button>
    </div>
</div>

<script>
let watchId = null;
let points = [];
let startTime = null;
let timerInterval = null;
const PARTICIPANT_ID = "{{participant_id}}";
const ROUTE_CHOICE_ID = "{{route_choice_id}}";
const API_URL = "{{api_base_url}}/api/v1/gps/ingest";
const BATCH_SIZE = 10;

function startTracking() {
    if (!navigator.geolocation) {
        setStatus('GPS bu tarayicida desteklenmiyor', '#f8d7da');
        return;
    }
    startTime = Date.now();
    points = [];

    watchId = navigator.geolocation.watchPosition(
        onPosition, onError,
        {enableHighAccuracy: true, maximumAge: 5000, timeout: 10000}
    );

    document.getElementById('startBtn').style.display = 'none';
    document.getElementById('stopBtn').style.display = 'inline-block';
    document.getElementById('stats').style.display = 'block';
    setStatus('Takip ediliyor...', '#d4edda');

    timerInterval = setInterval(updateTimer, 1000);
}

function onPosition(pos) {
    points.push({
        lat: pos.coords.latitude,
        lon: pos.coords.longitude,
        timestamp: pos.timestamp / 1000,
        accuracy_m: pos.coords.accuracy
    });
    document.getElementById('points').textContent = points.length;
    document.getElementById('accuracy').textContent =
        Math.round(pos.coords.accuracy);

    if (points.length % BATCH_SIZE === 0) {
        flushPoints();
    }
}

function updateTimer() {
    if (!startTime) return;
    let elapsed = Math.floor((Date.now() - startTime) / 1000);
    let min = Math.floor(elapsed / 60);
    let sec = elapsed % 60;
    document.getElementById('duration').textContent =
        min + ':' + (sec < 10 ? '0' : '') + sec;
}

async function flushPoints() {
    if (points.length === 0) return;
    let batch = points.splice(0);
    try {
        await fetch(API_URL, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                participant_id: PARTICIPANT_ID,
                route_choice_id: ROUTE_CHOICE_ID || null,
                points: batch
            })
        });
    } catch(e) {
        // Re-queue on failure
        points = batch.concat(points);
        setStatus('Gonderme hatasi, tekrar deneniyor...', '#fff3cd');
        setTimeout(() => {
            if (watchId) setStatus('Takip ediliyor...', '#d4edda');
        }, 2000);
    }
}

function stopTracking() {
    if (watchId) {
        navigator.geolocation.clearWatch(watchId);
        watchId = null;
    }
    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    }
    flushPoints();
    setStatus('Takip durduruldu. ' +
        document.getElementById('points').textContent + ' nokta kaydedildi.',
        '#cce5ff');
    document.getElementById('stopBtn').style.display = 'none';
}

function onError(err) {
    const msgs = {
        1: 'GPS izni reddedildi. Tarayici ayarlarindan izin verin.',
        2: 'GPS sinyali alinamiyor. Acik alanda deneyin.',
        3: 'GPS zaman asimi. Tekrar deneyin.'
    };
    setStatus(msgs[err.code] || ('GPS hatasi: ' + err.message), '#f8d7da');
}

function setStatus(text, bg) {
    let el = document.getElementById('status');
    el.textContent = text;
    el.style.background = bg;
}
</script>
"""


def render_gps_tracker(
    participant_id: str,
    route_choice_id: str | None,
    api_base_url: str,
    height: int = 220,
) -> None:
    """Render the GPS tracking HTML/JS component in Streamlit."""
    html = _GPS_TRACKER_HTML.replace(
        "{{participant_id}}", participant_id
    ).replace(
        "{{route_choice_id}}", route_choice_id or ""
    ).replace(
        "{{api_base_url}}", api_base_url
    )
    components.html(html, height=height)
