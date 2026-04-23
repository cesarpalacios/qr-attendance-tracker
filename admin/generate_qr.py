#!/usr/bin/env python3
"""
Generar codigos QR para personas registradas

Uso:
    python generate_qr.py --all --output credenciales.pdf
    python generate_qr.py --id UNAL-0001 --output juan.png
    python generate_qr.py --id UNAL-0001 UNAL-0002 --output-dir ./qrs/
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.sheets_client import list_people
from utils.qr_utils import generate_person_qr, generate_batch_qrs, generate_pdf_badges


def main():
    parser = argparse.ArgumentParser(description='Generar codigos QR de asistencia')
    parser.add_argument('--all', action='store_true', help='Generar QR para todas las personas')
    parser.add_argument('--id', nargs='+', help='ID(s) de persona(s) especificas')
    parser.add_argument('--output', '-o', help='Archivo de salida (PDF o PNG)')
    parser.add_argument('--output-dir', help='Directorio para QRs individuales')
    parser.add_argument('--size', type=int, default=300, help='Tamano del QR en pixels')

    args = parser.parse_args()

    if not args.all and not args.id:
        parser.print_help()
        return

    if args.all:
        people = list_people()
        if not people:
            print("No hay personas registradas. Usa manage_people.py add primero.")
            return

        if args.output and args.output.endswith('.pdf'):
            path = generate_pdf_badges(people, args.output)
            print(f"PDF generado: {path}")
            print(f"  {len(people)} credenciales listas para imprimir")
        elif args.output_dir:
            paths = generate_batch_qrs(people, args.output_dir, args.size)
            print(f"QRs generados: {len(paths)}")
            for p in paths:
                print(f"  {p['person_id']} - {p['nombre']} -> {p['path']}")
        else:
            # Default: PDF
            path = generate_pdf_badges(people, 'credenciales.pdf')
            print(f"PDF generado: {path}")

    elif args.id:
        for pid in args.id:
            output = args.output or f"{pid}.png"
            generate_person_qr(pid, output, args.size)
            print(f"QR generado: {output} -> qrattn:{pid}")


if __name__ == '__main__':
    main()
