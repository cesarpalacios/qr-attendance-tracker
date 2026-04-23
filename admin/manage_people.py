#!/usr/bin/env python3
"""
Gestionar personas en el sistema de asistencia

Uso:
    python manage_people.py add "Juan Perez" "jp@unal.edu.co" "1001234" "Ing. Sistemas"
    python manage_people.py list
    python manage_people.py find UNAL-0001
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.sheets_client import add_person, list_people, find_person


def cmd_add(args):
    result = add_person(args.nombre, args.correo, args.documento, args.programa)
    print(f"Persona agregada:")
    print(f"  ID: {result['person_id']}")
    print(f"  QR: {result['qr_code']}")
    print(f"\nGenera el QR con:")
    print(f"  python admin/generate_qr.py --id {result['person_id']}")


def cmd_list(args):
    people = list_people()
    if not people:
        print("No hay personas registradas.")
        return

    print(f"Personas registradas: {len(people)}\n")
    print(f"{'ID':<12} {'Nombre':<25} {'Correo':<30} {'Documento':<12}")
    print("-" * 79)
    for p in people:
        print(f"{p['person_id']:<12} {p['nombre']:<25} {p['correo']:<30} {p['documento']:<12}")


def cmd_find(args):
    person = find_person(args.person_id)
    if not person:
        print(f"Persona {args.person_id} no encontrada.")
        return

    print(f"Persona encontrada:")
    for k, v in person.items():
        print(f"  {k}: {v}")


def main():
    parser = argparse.ArgumentParser(description='Gestionar personas')
    subparsers = parser.add_subparsers(dest='command')

    # add
    p_add = subparsers.add_parser('add', help='Agregar persona')
    p_add.add_argument('nombre', help='Nombre completo')
    p_add.add_argument('correo', help='Correo electronico')
    p_add.add_argument('documento', help='Numero de documento')
    p_add.add_argument('programa', help='Programa academico')
    p_add.set_defaults(func=cmd_add)

    # list
    p_list = subparsers.add_parser('list', help='Listar personas')
    p_list.set_defaults(func=cmd_list)

    # find
    p_find = subparsers.add_parser('find', help='Buscar persona')
    p_find.add_argument('person_id', help='ID de la persona')
    p_find.set_defaults(func=cmd_find)

    args = parser.parse_args()
    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
