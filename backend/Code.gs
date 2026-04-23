/**
 * QR Attendance Tracker - Google Apps Script Backend
 * 
 * Desplegar como Web App en el Google Sheet del proyecto.
 * 
 * Endpoints (GET):
 *   ?action=register&person_id=UNAL-0001&event_id=EVT-001&type=entrada
 *   ?action=person&person_id=UNAL-0001
 *   ?action=event&event_id=EVT-001
 *   ?action=summary&event_id=EVT-001
 */

function doGet(e) {
  var params = e.parameter;
  var action = params.action || '';

  try {
    switch (action) {
      case 'register':
        return registerAttendance(params);
      case 'person':
        return getPerson(params);
      case 'event':
        return getEventInfo(params);
      case 'summary':
        return getEventSummary(params);
      default:
        return jsonResponse({ status: 'error', message: 'Accion no valida. Usa: register, person, event, summary' });
    }
  } catch (err) {
    return jsonResponse({ status: 'error', message: err.toString() });
  }
}


function registerAttendance(params) {
  var personId = params.person_id;
  var eventId = params.event_id;
  var type = params.type || 'entrada';

  if (!personId || !eventId) {
    return jsonResponse({ status: 'error', message: 'person_id y event_id son requeridos' });
  }

  // Buscar persona
  var personSheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Personas');
  var personData = personSheet.getDataRange().getValues();
  var person = null;

  for (var i = 1; i < personData.length; i++) {
    if (personData[i][0] == personId) {
      person = {
        person_id: personData[i][0],
        nombre: personData[i][1],
        correo: personData[i][2],
        documento: personData[i][3],
        programa: personData[i][4]
      };
      break;
    }
  }

  if (!person) {
    return jsonResponse({ status: 'error', message: 'Persona no encontrada: ' + personId });
  }

  // Verificar duplicado
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Asistencia');
  var data = sheet.getDataRange().getValues();

  for (var i = 1; i < data.length; i++) {
    if (data[i][1] == personId && data[i][2] == eventId && data[i][3] == type) {
      return jsonResponse({
        status: 'duplicate',
        message: person.nombre + ' ya tiene ' + type + ' registrada en este evento',
        nombre: person.nombre,
        timestamp: data[i][0]
      });
    }
  }

  // Registrar asistencia
  var timestamp = new Date().toLocaleString('es-CO', { timeZone: 'America/Bogota' });
  sheet.appendRow([timestamp, personId, eventId, type, person.nombre]);

  return jsonResponse({
    status: 'ok',
    message: person.nombre + ' - ' + type + ' registrada',
    timestamp: timestamp,
    person_id: personId,
    nombre: person.nombre,
    tipo: type
  });
}


function getPerson(params) {
  var personId = params.person_id;
  if (!personId) {
    return jsonResponse({ status: 'error', message: 'person_id requerido' });
  }

  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Personas');
  var data = sheet.getDataRange().getValues();

  for (var i = 1; i < data.length; i++) {
    if (data[i][0] == personId) {
      return jsonResponse({
        status: 'ok',
        person: {
          person_id: data[i][0],
          nombre: data[i][1],
          correo: data[i][2],
          documento: data[i][3],
          programa: data[i][4]
        }
      });
    }
  }

  return jsonResponse({ status: 'error', message: 'Persona no encontrada' });
}


function getEventInfo(params) {
  var eventId = params.event_id;
  if (!eventId) {
    return jsonResponse({ status: 'error', message: 'event_id requerido' });
  }

  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Eventos');
  var data = sheet.getDataRange().getValues();

  for (var i = 1; i < data.length; i++) {
    if (data[i][0] == eventId) {
      return jsonResponse({
        status: 'ok',
        event: {
          event_id: data[i][0],
          nombre: data[i][1],
          fecha: data[i][2],
          estado: data[i][3]
        }
      });
    }
  }

  return jsonResponse({ status: 'error', message: 'Evento no encontrado' });
}


function getEventSummary(params) {
  var eventId = params.event_id;
  if (!eventId) {
    return jsonResponse({ status: 'error', message: 'event_id requerido' });
  }

  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Asistencia');
  var data = sheet.getDataRange().getValues();

  var entradas = 0;
  var salidas = 0;
  var personas = {};

  for (var i = 1; i < data.length; i++) {
    if (data[i][2] == eventId) {
      if (data[i][3] == 'entrada') {
        entradas++;
        personas[data[i][1]] = true;
      } else if (data[i][3] == 'salida') {
        salidas++;
      }
    }
  }

  return jsonResponse({
    status: 'ok',
    summary: {
      event_id: eventId,
      total_registros: entradas + salidas,
      entradas: entradas,
      salidas: salidas,
      personas_unicas: Object.keys(personas).length
    }
  });
}


function jsonResponse(data) {
  return ContentService
    .createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}
