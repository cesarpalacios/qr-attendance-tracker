#!/usr/bin/env python3
"""
Gestionar eventos en el sistema de asistencia

Uso:
    python manage_events.py create "AWS Community Day" "2026-05-23"
    python manage_events.py list
    python manage_events.py summary EVT-001
    python manage_events.py export EVT-001 --output asistencia.csv
"""
import argparse
import csv
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.sheets_client import create_event, list_events, get_active_event, get_event_summary, get_sheet


def cmd_create(args):
    result = create_event(args.nombre, args.fecha)
    print(f"Evento creado:")
    print(f"  ID: {result['event_id']}")
    print(f"  Nombre: {result['nombre']}")
    print(f"  Fecha: {result['fecha']}")
    print(f"  Estado: activo")


def cmd_list(args):
    events = list_events()
    if not events:
        print("No hay eventos registrados.")
        return

    print(f"Eventos: {len(events)}\n")
    for e in events:
        status = "ACTIVO" if e['estado'] == 'activo' else e['estado']
        print(f"  {e['event_id']} | {e['nombre']} | {e['fecha']} | {status}")


def cmd_active(args):
    event = get_active_event()
    if not event:
        print("No hay evento activo.")
        return
    print(f"Evento activo: {event['event_id']} - {event['nombre']} ({event['fecha']})")


def cmd_summary(args):
    summary = get_event_summary(args.event_id)
    print(f"Resumen del evento {args.event_id}:")
    print(f"  Total registros: {summary['total_registros']}")
    print(f"  Entradas: {summary['entradas']}")
    print(f"  Salidas: {summary['salidas']}")
    print(f"  Personas con entrada: {len(summary['personas_entrada'])}")
    print(f"  Personas con salida: {len(summary['personas_salida'])}")


def cmd_export(args):
    sheet = get_sheet('Asistencia')
    records = sheet.get_all_records()
    event_records = [r for r in records if r['event_id'] == args.event_id]

    if not event_records:
        print(f"No hay registros para el evento {args.event_id}")
        return

    output = args.output or f"asistencia_{args.event_id}.csv"
    with open(output, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=event_records[0].keys())
        writer.writeheader()
        writer.writerows(event_records)

    print(f"Exportados {len(event_records)} registros a {output}")


def main():
    parser = argparse.ArgumentParser(description='Gestionar eventos')
    subparsers = parser.add_subparsers(dest='command')

    p_create = subparsers.add_parser('create', help='Crear evento')
    p_create.add_argument('nombre', help='Nombre del evento')
    p_create.add_argument('fecha', help='Fecha del evento (YYYY-MM-DD)')
    p_create.set_defaults(func=cmd_create)

    p_list = subparsers.add_parser('list', help='Listar eventos')
    p_list.set_defaults(func=cmd_list)

    p_active = subparsers.add_parser('active', help='Ver evento activo')
    p_active.set_defaults(func=cmd_active)

    p_summary = subparsers.add_parser('summary', help='Resumen de asistencia')
    p_summary.add_argument('event_id', help='ID del evento')
    p_summary.set_defaults(func=cmd_summary)

    p_export = subparsers.add_parser('export', help='Exportar asistencia a CSV')
    p_export.add_argument('event_id', help='ID del evento')
    p_export.add_argument('--output', '-o', help='Archivo de salida')
    p_export.set_defaults(func=cmd_export)

    args = parser.parse_args()
    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
