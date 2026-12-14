from pathlib import Path
import re, zipfile
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from openpyxl import load_workbook
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape

# -------- SETTINGS: change these if you use a different certificate --------
TEMPLATE = Path("certificate.png")
EXCEL = Path("names.xlsx")
OUTPUT = Path("output")
NAME_COLUMN = "Name"

# Coordinates for the sample name and red circle in the supplied 1448x1024 image
NAME_REGION = (730, 740, 1345, 835)

NAME_CENTER_X = 1024
NAME_TOP_Y = 775

FONT_SIZE = 42
MAX_NAME_WIDTH = 1250
FONT_COLOR = (37, 69, 105)

FONT_OPTIONS = [
    Path("C:/Windows/Fonts/arialbd.ttf"),
    Path("C:/Windows/Fonts/timesbd.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
]

def get_font_path():
    for path in FONT_OPTIONS:
        if path.exists():
            return path
    raise FileNotFoundError("Install Arial or DejaVu Sans Bold, or update FONT_OPTIONS.")

def read_names():
    wb = load_workbook(EXCEL, data_only=True)
    ws = wb.active
    headers = [str(c.value).strip() if c.value is not None else "" for c in ws[1]]
    if NAME_COLUMN not in headers:
        raise ValueError(f"Excel must have a column heading: {NAME_COLUMN}")
    col = headers.index(NAME_COLUMN) + 1
    result = []
    for row in range(2, ws.max_row + 1):
        value = ws.cell(row, col).value
        if value is not None:
            name = " ".join(str(value).replace("\\xa0", " ").split())
            if name:
                result.append(name)
    if not result:
        raise ValueError("No names found in Excel.")
    return result



def clean_template(image):

    arr = np.array(image.convert("RGB"))
    h, w = arr.shape[:2]

    x1, y1, x2, y2 = NAME_REGION

    crop = arr[y1:y2, x1:x2]

    r = crop[:, :, 0].astype(int)
    g = crop[:, :, 1].astype(int)
    b = crop[:, :, 2].astype(int)

    # Detect red marker
    red_mask = (
        (r > 120) &
        (r > g * 1.3) &
        (r > b * 1.2) &
        ((r - g) > 40)
    )

    # Detect original blue name
    blue_text = (
        (b > r * 1.15) &
        (b > g * 1.05) &
        (r < 130) &
        (g < 160)
    )

    mask_crop = (
        red_mask | blue_text
    ).astype(np.uint8) * 255

    # Cover antialiased edges
    mask_crop = cv2.dilate(
        mask_crop,
        np.ones((5, 5), np.uint8),
        iterations=1
    )

    full_mask = np.zeros(
        (h, w),
        dtype=np.uint8
    )

    full_mask[y1:y2, x1:x2] = mask_crop

    cleaned = cv2.inpaint(
        cv2.cvtColor(arr, cv2.COLOR_RGB2BGR),
        full_mask,
        7,
        cv2.INPAINT_TELEA
    )

    cleaned = cv2.cvtColor(
        cleaned,
        cv2.COLOR_BGR2RGB
    )

    return Image.fromarray(cleaned)



def create_png(template, name, index, font_path):
    image = template.copy()
    draw = ImageDraw.Draw(image)
    size = FONT_SIZE
    while size >= 14:
        font = ImageFont.truetype(str(font_path), size)
        box = draw.textbbox((0, 0), name, font=font)
        if box[2] - box[0] <= MAX_NAME_WIDTH:
            break
        size -= 1
    box = draw.textbbox((0, 0), name, font=font)
    x = NAME_CENTER_X - (box[2] - box[0]) // 2
    draw.text((x, NAME_TOP_Y), name, font=font, fill=FONT_COLOR)
    safe = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
    path = OUTPUT / f"{index:03d}_{safe}.png"
    image.save(path, dpi=(300, 300))
    return path

def add_image_to_pdf(pdf, image_path, page_w, page_h):
    with Image.open(image_path) as im:
        iw, ih = im.size
    scale = min(page_w / iw, page_h / ih)
    w, h = iw * scale, ih * scale
    pdf.drawImage(str(image_path), (page_w-w)/2, (page_h-h)/2, width=w, height=h)
    pdf.showPage()

def main():
    if not TEMPLATE.exists():
        raise FileNotFoundError("Put your certificate PNG beside this script and name it certificate.png.")
    if not EXCEL.exists():
        raise FileNotFoundError("Put your Excel file beside this script and name it names.xlsx.")

    OUTPUT.mkdir(exist_ok=True)
    names = read_names()
    template = clean_template(Image.open(TEMPLATE).convert("RGB"))
    template.save(OUTPUT / "cleaned_template_preview.png")

    font_path = get_font_path()
    pngs = []
    for i, name in enumerate(names, 1):
        pngs.append(create_png(template, name, i, font_path))
        print(f"Created {i}/{len(names)}: {name}")

    page_w, page_h = landscape(A4)
    combined = OUTPUT / "All_Certificates.pdf"
    pdf = canvas.Canvas(str(combined), pagesize=(page_w, page_h))
    for path in pngs:
        add_image_to_pdf(pdf, path, page_w, page_h)
    pdf.save()

    archive_path = OUTPUT / "Individual_Certificates_PDF.zip"
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for png in pngs:
            one_pdf = png.with_suffix(".pdf")
            single = canvas.Canvas(str(one_pdf), pagesize=(page_w, page_h))
            add_image_to_pdf(single, png, page_w, page_h)
            single.save()
            archive.write(one_pdf, one_pdf.name)

    print(f"\\nFinished: {len(names)} certificates")
    print(f"Preview: {OUTPUT / 'cleaned_template_preview.png'}")
    print(f"Combined PDF: {combined}")
    print(f"Individual PDFs ZIP: {archive_path}")

if __name__ == "__main__":
    main()
