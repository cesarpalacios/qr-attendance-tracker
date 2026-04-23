# QR Attendance Tracker

Sistema de registro de asistencia mediante codigos QR unicos y permanentes. Cada persona tiene un QR que funciona para multiples eventos. Los datos se almacenan en Google Sheets.

## Como funciona

1. **Generas personas** con QRs unicos (se imprimen una vez)
2. **Creas eventos** en el sistema (AWS Community Day, taller, charla, etc.)
3. **El dia del evento**, abres el scanner web en tu celular
4. **Cada persona escanea su QR** y se registra la asistencia
5. **Los mismos QRs sirven para el siguiente evento**

## Stack

- **Generador QR:** Python + qrcode + fpdf2
- **Scanner:** HTML/JS (funciona en cualquier navegador, sin instalar nada)
- **Backend:** Google Apps Script (API sin servidor)
- **Base de datos:** Google Sheets (3 hojas: Personas, Eventos, Asistencia)

## Estructura

```
qr-attendance-tracker/
├── admin/                    # Generador de QRs (Python)
│   ├── generate_qr.py        # Genera QRs individuales o en lote
│   ├── manage_people.py      # CRUD de personas en Google Sheet
│   └── manage_events.py      # CRUD de eventos
│
├── scanner/                  # Scanner web (HTML/JS)
│   ├── index.html            # App completa: escaneo + registro
│   └── style.css             # Estilos
│
├── backend/                  # Google Apps Script
│   └── Code.gs               # API: registrar asistencia, CRUD
│
├── utils/
│   ├── sheets_client.py      # Cliente de Google Sheets API
│   └── qr_utils.py           # Generador de QRs
│
├── config.example.json       # Template de configuracion
├── requirements.txt
├── SETUP.md                  # Guia de instalacion paso a paso
└── README.md
```

## Setup rapido

Ver [SETUP.md](SETUP.md) para instrucciones completas.

### 1. Configurar Google Sheets

1. Crear un Google Sheet con 3 hojas: `Personas`, `Eventos`, `Asistencia`
2. Crear un proyecto en Google Cloud Console
3. Habilitar Google Sheets API y Google Apps Script API
4. Crear credenciales (OAuth 2.0 o Service Account)
5. Copiar `config.example.json` a `config.json` y llenar los datos

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Generar QRs

```bash
# Agregar persona
python admin/manage_people.py add "Juan Perez" "jp@unal.edu.co" "1001234" "Ing. Sistemas"

# Generar QRs en lote (PDF para imprimir)
python admin/generate_qr.py --all --output credenciales.pdf

# Generar QR individual
python admin/generate_qr.py --id UNAL-0001 --output juan_perez.png
```

### 4. Desplegar el scanner

Subir el contenido de `scanner/` a cualquier hosting estatico (GitHub Pages, Netlify, etc.) o abrir `index.html` directamente.

### 5. Desplegar el backend (Google Apps Script)

1. Abrir el Google Sheet
2. Extensions > Apps Script
3. Pegar el contenido de `backend/Code.gs`
4. Desplegar como Web App
5. Copiar la URL al `config.json` del scanner

## Uso

### Crear un evento

```bash
python admin/manage_events.py create "AWS Community Day Bogota" "2026-05-23"
```

### Activar evento para escaneo

En el scanner web, seleccionar el evento activo antes de empezar a escanear.

### Registrar asistencia

1. Abrir el scanner en el celular
2. Seleccionar evento y tipo (entrada/salida)
3. Apuntar la camara al QR de cada persona
4. Verde = registrado, rojo = error

## Formato del QR

El QR contiene un string simple: `qrattn:UNAL-0001`

Esto permite:
- Identificar rapidamente que es de este sistema
- Buscar la persona en el Sheet por ID
- Reutilizar el mismo QR en multiples eventos

## Licencia

MIT
