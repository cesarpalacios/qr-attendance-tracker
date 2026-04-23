// QR Attendance Tracker - Scanner Web App
// Deploy this as index.html

const CONFIG = {
  appsScriptUrl: 'TU_APPS_SCRIPT_URL_AQUI',  // Reemplazar al desplegar
  defaultEventId: '',  // Se puede configurar por defecto
};

let currentEvent = CONFIG.defaultEventId;
let currentType = 'entrada';
let isScanning = false;
let scanner = null;

// ========== SCANNER ==========

function startScanner() {
  const videoContainer = document.getElementById('video-container');
  videoContainer.style.display = 'block';

  const resultDiv = document.getElementById('result');
  resultDiv.style.display = 'none';

  scanner = new Html5Qrcode("qr-video");

  scanner.start(
    { facingMode: "environment" },
    { fps: 10, qrbox: { width: 250, height: 250 } },
    onScanSuccess,
    onScanFailure
  ).catch(err => {
    showError('No se pudo acceder a la camara: ' + err);
  });

  isScanning = true;
  document.getElementById('btn-start').style.display = 'none';
  document.getElementById('btn-stop').style.display = 'inline-block';
}

function stopScanner() {
  if (scanner) {
    scanner.stop().then(() => {
      scanner.clear();
      document.getElementById('video-container').style.display = 'none';
      isScanning = false;
      document.getElementById('btn-start').style.display = 'inline-block';
      document.getElementById('btn-stop').style.display = 'none';
    });
  }
}

async function onScanSuccess(decodedText) {
  // Detener scanner temporalmente
  stopScanner();

  // Validar formato: qrattn:UNAL-0001
  const prefix = 'qrattn:';
  if (!decodedText.startsWith(prefix)) {
    showError('QR no valido. Formato esperado: qrattn:ID');
    return;
  }

  const personId = decodedText.replace(prefix, '');
  await registerAttendance(personId);
}

function onScanFailure(error) {
  // Silencioso - escaneando...
}

// ========== API ==========

async function registerAttendance(personId) {
  const eventId = document.getElementById('event-id').value || currentEvent;
  const type = document.getElementById('scan-type').value;

  if (!eventId) {
    showError('Configura un Event ID antes de escanear');
    return;
  }

  const resultDiv = document.getElementById('result');
  const btnContainer = document.getElementById('btn-container');

  try {
    const url = `${CONFIG.appsScriptUrl}?action=register&person_id=${encodeURIComponent(personId)}&event_id=${encodeURIComponent(eventId)}&type=${encodeURIComponent(type)}`;
    
    const response = await fetch(url);
    const data = await response.json();

    if (data.status === 'ok') {
      showSuccess(data.message, data.nombre, personId);
    } else if (data.status === 'duplicate') {
      showWarning(data.message, data.nombre || personId);
    } else {
      showError(data.message || 'Error desconocido');
    }
  } catch (err) {
    showError('Error de conexion: ' + err.message);
  }
}

// ========== UI ==========

function showSuccess(message, nombre, personId) {
  const resultDiv = document.getElementById('result');
  resultDiv.className = 'result success';
  resultDiv.innerHTML = `
    <div class="result-icon">&#10003;</div>
    <div class="result-text">
      <strong>${nombre}</strong><br>
      ${message}<br>
      <small>${new Date().toLocaleTimeString()}</small>
    </div>
  `;
  resultDiv.style.display = 'flex';

  // Vibrar si es posible
  if (navigator.vibrate) navigator.vibrate(200);

  // Auto-restart scanner despues de 2 segundos
  setTimeout(() => startScanner(), 2000);
}

function showWarning(message, nombre) {
  const resultDiv = document.getElementById('result');
  resultDiv.className = 'result warning';
  resultDiv.innerHTML = `
    <div class="result-icon">&#9888;</div>
    <div class="result-text">
      <strong>${nombre}</strong><br>
      ${message}
    </div>
  `;
  resultDiv.style.display = 'flex';

  setTimeout(() => startScanner(), 3000);
}

function showError(message) {
  const resultDiv = document.getElementById('result');
  resultDiv.className = 'result error';
  resultDiv.innerHTML = `
    <div class="result-icon">&#10007;</div>
    <div class="result-text">${message}</div>
  `;
  resultDiv.style.display = 'flex';

  setTimeout(() => startScanner(), 3000);
}

// ========== MANUAL ENTRY ==========

async function manualEntry() {
  const personId = document.getElementById('manual-id').value.trim();
  if (!personId) {
    showError('Ingresa un ID de persona');
    return;
  }
  await registerAttendance(personId);
  document.getElementById('manual-id').value = '';
}

// ========== INIT ==========

window.onload = function() {
  // Cargar configuracion guardada
  const savedEvent = localStorage.getItem('qr_event_id');
  if (savedEvent) {
    document.getElementById('event-id').value = savedEvent;
    currentEvent = savedEvent;
  }

  // Guardar configuracion al cambiar
  document.getElementById('event-id').addEventListener('change', (e) => {
    localStorage.setItem('qr_event_id', e.target.value);
    currentEvent = e.target.value;
  });
};
