"""
Cliente de Google Sheets para QR Attendance Tracker
"""
import json
import os
from datetime import datetime

import gspread
from google.oauth2.service_account import Credentials


SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive.metadata.readonly'
]


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    with open(config_path, 'r') as f:
        return json.load(f)


def get_client():
    """Retorna un cliente de gspread autenticado."""
    config = load_config()
    creds_path = os.path.join(os.path.dirname(__file__), '..', config['credentials_file'])

    creds = Credentials.from_service_account_file(creds_path, scopes=SCOPES)
    client = gspread.authorize(creds)
    return client


def get_sheet(sheet_name):
    """Retorna una hoja especifica del spreadsheet."""
    config = load_config()
    client = get_client()
    spreadsheet = client.open_by_key(config['sheet_id'])
    return spreadsheet.worksheet(sheet_name)


# === PERSONAS ===

def add_person(nombre, correo, documento, programa):
    """Agrega una persona al Sheet y retorna su person_id."""
    config = load_config()
    prefix = config.get('id_prefix', 'UNAL')
    qr_prefix = config.get('qr_prefix', 'qrattn')

    sheet = get_sheet('Personas')

    # Obtener el siguiente ID
    records = sheet.get_all_records()
    if records:
        last_id = max(int(r['person_id'].split('-')[1]) for r in records)
        next_num = last_id + 1
    else:
        next_num = 1

    person_id = f"{prefix}-{next_num:04d}"
    qr_data = f"{qr_prefix}:{person_id}"

    row = [person_id, nombre, correo, documento, programa, qr_data, datetime.now().strftime('%Y-%m-%d')]
    sheet.append_row(row)

    return {
        'person_id': person_id,
        'qr_code': qr_data
    }


def list_people():
    """Lista todas las personas registradas."""
    sheet = get_sheet('Personas')
    return sheet.get_all_records()


def find_person(person_id):
    """Busca una persona por su person_id."""
    sheet = get_sheet('Personas')
    records = sheet.get_all_records()
    for r in records:
        if r['person_id'] == person_id:
            return r
    return None


# === EVENTOS ===

def create_event(nombre, fecha):
    """Crea un nuevo evento."""
    sheet = get_sheet('Eventos')
    records = sheet.get_all_records()

    if records:
        last_id = max(int(r['event_id'].split('-')[1]) for r in records)
        next_num = last_id + 1
    else:
        next_num = 1

    event_id = f"EVT-{next_num:03d}"

    # Desactivar eventos anteriores
    cell_list = sheet.findall('activo')
    for cell in cell_list:
        sheet.update_cell(cell.row, cell.col, 'inactivo')

    row = [event_id, nombre, fecha, 'activo', datetime.now().strftime('%Y-%m-%d')]
    sheet.append_row(row)

    return {'event_id': event_id, 'nombre': nombre, 'fecha': fecha}


def get_active_event():
    """Retorna el evento activo."""
    sheet = get_sheet('Eventos')
    records = sheet.get_all_records()
    for r in records:
        if r['estado'] == 'activo':
            return r
    return None


def list_events():
    """Lista todos los eventos."""
    sheet = get_sheet('Eventos')
    return sheet.get_all_records()


# === ASISTENCIA ===

def record_attendance(person_id, event_id, tipo='entrada'):
    """Registra una asistencia. Retorna dict con resultado."""
    person = find_person(person_id)
    if not person:
        return {'status': 'error', 'message': f'Persona {person_id} no encontrada'}

    sheet = get_sheet('Asistencia')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    row = [timestamp, person_id, event_id, tipo, person.get('nombre', '')]
    sheet.append_row(row)

    return {
        'status': 'ok',
        'message': f'{person.get("nombre", person_id)} - {tipo} registrada',
        'timestamp': timestamp,
        'person_id': person_id,
        'nombre': person.get('nombre', ''),
        'tipo': tipo
    }


def check_duplicate(person_id, event_id, tipo):
    """Verifica si ya existe un registro para esta persona+evento+tipo."""
    sheet = get_sheet('Asistencia')
    records = sheet.get_all_records()

    for r in records:
        if (r['person_id'] == person_id and
            r['event_id'] == event_id and
            r['tipo'] == tipo):
            return True
    return False


def get_event_summary(event_id):
    """Retorna resumen de asistencia de un evento."""
    sheet = get_sheet('Asistencia')
    records = sheet.get_all_records()

    event_records = [r for r in records if r['event_id'] == event_id]

    entradas = [r for r in event_records if r['tipo'] == 'entrada']
    salidas = [r for r in event_records if r['tipo'] == 'salida']

    return {
        'event_id': event_id,
        'total_registros': len(event_records),
        'entradas': len(entradas),
        'salidas': len(salidas),
        'personas_entrada': list(set(r['person_id'] for r in entradas)),
        'personas_salida': list(set(r['person_id'] for r in salidas))
    }
