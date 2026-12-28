
from pathlib import Path
import re

import pytesseract
from PIL import Image, ImageOps, ImageEnhance, ImageFilter

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

IMAGE_PATH = Path(__file__).parent / "supplier_bill.jpeg"

ROW_POSITIONS = [
    574, 618, 658, 700, 740, 781,
    821, 859, 900, 941, 982, 1022,
    1062, 1100, 1141, 1181, 1218
]


def clean_number(text):

    text = text.strip()
    text = text.replace(",", ".")

    # Accept only clear decimal numbers.
    if re.fullmatch(r"\d{1,5}\.\d{1,2}", text):
        try:
            return float(text)
        except ValueError:
            pass

    return None


def process_bill():

    if not IMAGE_PATH.exists():
        print("Supplier bill image not found.")
        return

    image = Image.open(IMAGE_PATH).convert("RGB")

    print("\n========== STRUCTURED OCR RESULTS ==========\n")

    for row_number, y in enumerate(ROW_POSITIONS, start=1):

        crop = image.crop((
            45,
            y - 17,
            580,
            y + 18
        ))

        crop = crop.resize(
            (crop.width * 3, crop.height * 3),
            Image.Resampling.LANCZOS
        )

        crop = ImageOps.grayscale(crop)
        crop = ImageEnhance.Contrast(crop).enhance(1.8)
        crop = crop.filter(ImageFilter.SHARPEN)

        data = pytesseract.image_to_data(
            crop,
            lang="eng",
            output_type=pytesseract.Output.DICT,
            config="--psm 7"
        )

        product_words = []
        quantity_candidates = []
        rate_candidates = []
        amount_candidates = []

        for i, text in enumerate(data["text"]):

            text = text.strip()

            if not text:
                continue

            x = data["left"][i] / 3 + 45

            try:
                confidence = float(data["conf"][i])
            except ValueError:
                confidence = -1

            # Product name column
            if x < 250:
                if not text.isdigit():
                    product_words.append(text)

            # Quantity column
            elif 335 <= x < 440:
                quantity_candidates.append(text)

            # Purchase rate column
            elif 440 <= x < 510:
                rate_candidates.append(text)

            # Gross amount column
            elif 510 <= x <= 580:
                amount_candidates.append(text)

        def find_number(candidates):

            for candidate in candidates:
                value = clean_number(candidate)

                if value is not None:
                    return candidate, value

            return "Not recognised", None

        quantity_raw, quantity = find_number(quantity_candidates)
        rate_raw, rate = find_number(rate_candidates)
        amount_raw, amount = find_number(amount_candidates)

        product_name = " ".join(product_words)

        print(f"\nPRODUCT {row_number:02d}")
        print("Name:", product_name)
        print("Quantity OCR:", quantity_raw)
        print("Rate OCR:", rate_raw)
        print("Amount OCR:", amount_raw)

        if quantity is None or rate is None or amount is None:
            print("STATUS: MANUAL REVIEW - Missing or unclear number")
            continue

        calculated = quantity * rate

        print(f"Calculated amount: {calculated:.2f}")

        if abs(calculated - amount) <= 0.10:
            print("STATUS: MATCH")
        else:
            print("STATUS: CHECK - Amount does not match")


if __name__ == "__main__":
    process_bill()
