"""
Utilidades para generar codigos QR
"""
import qrcode
from PIL import Image
import json
import os


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    with open(config_path, 'r') as f:
        return json.load(f)


def generate_qr(data, output_path=None, size=300):
    """Genera un QR con el data dado. Retorna la imagen PIL."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color='black', back_color='white')
    img = img.resize((size, size))

    if output_path:
        img.save(output_path)

    return img


def generate_person_qr(person_id, output_path=None, size=300):
    """Genera QR para una persona. Formato: qrattn:UNAL-0001"""
    config = load_config()
    prefix = config.get('qr_prefix', 'qrattn')
    data = f"{prefix}:{person_id}"
    return generate_qr(data, output_path, size)


def generate_batch_qrs(people, output_dir='.', size=300):
    """Genera QRs para una lista de personas. Retorna lista de paths."""
    os.makedirs(output_dir, exist_ok=True)
    paths = []

    for person in people:
        person_id = person['person_id']
        filename = f"{person_id}.png"
        path = os.path.join(output_dir, filename)
        generate_person_qr(person_id, path, size)
        paths.append({
            'person_id': person_id,
            'nombre': person.get('nombre', ''),
            'path': path
        })

    return paths


def generate_pdf_badges(people, output_path='credenciales.pdf', size=200):
    """Genera un PDF con credenciales QR para imprimir."""
    from fpdf import FPDF

    pdf = FPDF('P', 'mm', 'Letter')
    pdf.set_auto_page_break(auto=True, margin=15)

    cols = 3
    rows_per_page = 4
    badges_per_page = cols * rows_per_page
    badge_w = 60
    badge_h = 50
    margin_x = 15
    margin_y = 20
    gap_x = 5
    gap_y = 5

    for i, person in enumerate(people):
        if i % badges_per_page == 0:
            pdf.add_page()

        pos = i % badges_per_page
        col = pos % cols
        row = pos // cols

        x = margin_x + col * (badge_w + gap_x)
        y = margin_y + row * (badge_h + gap_y)

        # Generar QR temporal
        qr_path = f'/tmp/qr_temp_{person["person_id"]}.png'
        generate_person_qr(person['person_id'], qr_path, size)

        # Dibujar credencial
        pdf.set_draw_color(0, 102, 204)
        pdf.rect(x, y, badge_w, badge_h)

        # QR
        qr_size_mm = 25
        pdf.image(qr_path, x + (badge_w - qr_size_mm) / 2, y + 3, qr_size_mm, qr_size_mm)

        # Nombre
        pdf.set_xy(x, y + 30)
        pdf.set_font('Helvetica', 'B', 8)
        pdf.cell(badge_w, 5, person.get('nombre', ''), align='C')

        # ID
        pdf.set_xy(x, y + 36)
        pdf.set_font('Helvetica', '', 7)
        pdf.cell(badge_w, 5, person['person_id'], align='C')

        # Limpiar temporal
        os.remove(qr_path)

    pdf.output(output_path)
    return output_path
