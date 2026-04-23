# Setup Guide - QR Attendance Tracker

## Paso 1: Crear el Google Sheet

1. Ir a [Google Sheets](https://sheets.google.com) y crear una nueva hoja
2. Crear 3 hojas (tabs):

### Hoja "Personas"
| person_id | nombre | correo | documento | programa | qr_code | creado |
|-----------|--------|--------|-----------|----------|---------|--------|
| UNAL-0001 | Juan Perez | jp@unal.edu.co | 1001234 | Ing. Sistemas | qrattn:UNAL-0001 | 2026-04-23 |

### Hoja "Eventos"
| event_id | nombre | fecha | estado | creado |
|----------|--------|-------|--------|--------|
| EVT-001 | AWS Community Day | 2026-05-23 | activo | 2026-04-23 |

### Hoja "Asistencia"
| timestamp | person_id | event_id | tipo | nombre |
|-----------|-----------|----------|------|--------|
| 2026-05-23 06:45:00 | UNAL-0001 | EVT-001 | entrada | Juan Perez |

3. Copiar el **Sheet ID** de la URL: `https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit`

---

## Paso 2: Configurar Google Cloud

1. Ir a [Google Cloud Console](https://console.cloud.google.com)
2. Crear un proyecto nuevo (ej: "QR Attendance Tracker")
3. Habilitar APIs:
   - Google Sheets API
   - Google Apps Script API
4. Crear credenciales:
   - Ir a "Credenciales" > "Crear credenciales" > "Cuenta de servicio"
   - Descargar el archivo JSON
   - Renombrar a `credentials.json` y ponerlo en la raiz del proyecto
5. Compartir el Google Sheet con el email de la cuenta de servicio

---

## Paso 3: Configurar el proyecto

```bash
# Clonar
git clone https://github.com/cesarpalacios/qr-attendance-tracker.git
cd qr-attendance-tracker

# Instalar dependencias
pip install -r requirements.txt

# Configurar
cp config.example.json config.json
# Editar config.json con tu Sheet ID y URLs
```

### config.json

```json
{
    "sheet_id": "TU_SHEET_ID_AQUI",
    "credentials_file": "credentials.json",
    "scanner_url": "https://script.google.com/macros/s/TU_DEPLOYMENT_ID/exec",
    "id_prefix": "UNAL",
    "qr_prefix": "qrattn"
}
```

---

## Paso 4: Desplegar el Backend (Apps Script)

1. Abrir el Google Sheet
2. Menu: Extensiones > Apps Script
3. Borrar el contenido por defecto
4. Pegar el contenido de `backend/Code.gs`
5. Click en "Implementar" > "Nueva implementacion"
6. Tipo: "Aplicacion web"
7. Ejecutar como: "Yo"
8. Quien tiene acceso: "Cualquier persona"
9. Click en "Implementar"
10. Copiar la URL generada
11. Pegar la URL en `config.json` del scanner (`scanner/config.js`)

---

## Paso 5: Generar QRs

```bash
# Agregar personas
python admin/manage_people.py add "Juan Perez" "jp@unal.edu.co" "1001234" "Ing. Sistemas"
python admin/manage_people.py add "Maria Garcia" "mg@unal.edu.co" "1005678" "Ing. Industrial"

# Ver personas registradas
python admin/manage_people.py list

# Generar todos los QRs en un PDF
python admin/generate_qr.py --all --output credenciales.pdf

# Generar QR individual
python admin/generate_qr.py --id UNAL-0001 --output juan.png
```

---

## Paso 6: Usar el Scanner

### Opcion A: Abrir localmente
Abrir `scanner/index.html` en un navegador.

### Opcion B: GitHub Pages
1. Subir el proyecto a GitHub
2. Ir a Settings > Pages
3. Seleccionar branch `main` y carpeta `/scanner`
4. Acceder a `https://tusuario.github.io/qr-attendance-tracker/`

### Opcion C: Netlify
Arrastrar la carpeta `scanner/` a [Netlify Drop](https://app.netlify.com/drop).

---

## Uso diario

### Antes del evento
```bash
# Crear el evento
python admin/manage_events.py create "AWS Community Day Bogota" "2026-05-23"
```

### Durante el evento
1. Abrir el scanner en el celular
2. Configurar la URL del backend y el event_id
3. Seleccionar "Entrada" o "Salida"
4. Escanear el QR de cada asistente
5. Verde = OK, Rojo = Error/Duplicado

### Despues del evento
```bash
# Ver resumen de asistencia
python admin/manage_events.py summary EVT-001

# Exportar asistencia a CSV
python admin/manage_events.py export EVT-001 --output asistencia.csv
```

---

## Solucion de problemas

| Problema | Solucion |
|----------|----------|
| "No se puede acceder al Sheet" | Verificar que compartiste el Sheet con la cuenta de servicio |
| "QR no reconocido" | Verificar que el formato sea `qrattn:UNAL-XXXX` |
| "Duplicado" | La persona ya fue registrada en este evento con este tipo (entrada/salida) |
| Scanner no abre camara | Usar HTTPS (requerido para acceder a la camara en navegadores) |
| Apps Script da error 403 | Verificar permisos en la implementacion |
