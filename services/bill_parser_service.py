# =========================
# services/bill_parser_service.py
# =========================

import re


class BillParserService:

    @staticmethod
    def parse(lines):

        medicines = []

        seen = set()

        for item in lines:

            try:

                text = item.get("text", "").strip()

                confidence = item.get("confidence", 0)

                if not text:
                    continue

                # =========================
                # CLEAN TEXT
                # =========================

                cleaned = text.upper()

                cleaned = re.sub(
                    r'[^A-Z0-9\.\-\/\s]',
                    ' ',
                    cleaned
                )

                cleaned = re.sub(
                    r'\s+',
                    ' ',
                    cleaned
                ).strip()

                if len(cleaned) < 4:
                    continue

                # =========================
                # SKIP COMMON BILL WORDS
                # =========================

                skip_words = [
                    "TOTAL",
                    "CGST",
                    "SGST",
                    "GST",
                    "DISC",
                    "AMOUNT",
                    "BILL",
                    "INVOICE",
                    "PHONE",
                    "ADDRESS",
                    "HSN",
                    "SUBTOTAL",
                    "CASH",
                    "CARD",
                    "CHANGE"
                ]

                if any(word in cleaned for word in skip_words):
                    continue

                # =========================
                # EXTRACT PRICE / MRP
                # =========================

                prices = re.findall(
                    r'\d+\.\d+|\d+',
                    cleaned
                )

                price = 0

                if prices:

                    numeric_prices = []

                    for p in prices:

                        try:

                            val = float(p)

                            if 1 <= val <= 50000:
                                numeric_prices.append(val)

                        except:
                            continue

                    if numeric_prices:
                        price = max(numeric_prices)

                # =========================
                # EXTRACT QUANTITY
                # =========================

                quantity = 1

                qty_patterns = [
                    r'QTY[\s\:]*([0-9]+)',
                    r'([0-9]+)\s*X',
                    r'X\s*([0-9]+)',
                    r'([0-9]+)\s*TAB',
                    r'([0-9]+)\s*CAP',
                    r'([0-9]+)\s*PCS'
                ]

                for pattern in qty_patterns:

                    qty_match = re.search(
                        pattern,
                        cleaned
                    )

                    if qty_match:

                        try:

                            quantity = int(
                                qty_match.group(1)
                            )

                            break

                        except:
                            pass

                # =========================
                # EXTRACT BATCH
                # =========================

                batch = ""

                batch_patterns = [
                    r'(?:BATCH|B NO|BNO|LOT)[\s\:]*([A-Z0-9\-]+)',
                    r'B[\s\-]*NO[\s\:]*([A-Z0-9\-]+)'
                ]

                for pattern in batch_patterns:

                    batch_match = re.search(
                        pattern,
                        cleaned
                    )

                    if batch_match:

                        batch = batch_match.group(1)
                        break

                # =========================
                # EXTRACT BARCODE
                # =========================

                barcode = ""

                barcode_patterns = [
                    r'BARCODE[\s\:]*([A-Z0-9]+)',
                    r'CODE[\s\:]*([A-Z0-9]+)',
                    r'\b([0-9]{8,15})\b'
                ]

                for pattern in barcode_patterns:

                    barcode_match = re.search(
                        pattern,
                        cleaned
                    )

                    if barcode_match:

                        barcode = barcode_match.group(1)
                        break

                # =========================
                # EXTRACT EXPIRY DATE
                # =========================

                expiry = ""

                expiry_patterns = [

                    # EXP 12/25
                    r'(?:EXP|EXPIRY|EXP DATE)[\s\:]*([0-9]{1,2}[\/\-][0-9]{2,4})',

                    # 12/25
                    r'([0-9]{1,2}[\/\-][0-9]{2,4})',

                    # DEC/25
                    r'([A-Z]{3}[\/\-][0-9]{2,4})'
                ]

                for pattern in expiry_patterns:

                    expiry_match = re.search(
                        pattern,
                        cleaned
                    )

                    if expiry_match:

                        expiry = expiry_match.group(1)
                        break

                # =========================
                # EXTRACT MEDICINE NAME
                # =========================

                name = cleaned

                # REMOVE DECIMAL PRICES
                name = re.sub(
                    r'\d+\.\d+',
                    '',
                    name
                )

                # REMOVE STANDALONE NUMBERS
                name = re.sub(
                    r'\b\d+\b',
                    '',
                    name
                )

                # REMOVE COMMON WORDS
                remove_words = [
                    "QTY",
                    "TAB",
                    "CAP",
                    "PCS",
                    "RS",
                    "MRP",
                    "BATCH",
                    "LOT",
                    "EXP",
                    "EXPIRY",
                    "EXPDATE",
                    "BARCODE",
                    "CODE"
                ]

                for word in remove_words:
                    name = name.replace(word, "")

                # REMOVE EXTRA SPACES
                name = re.sub(
                    r'\s+',
                    ' ',
                    name
                ).strip()

                # =========================
                # SKIP INVALID NAMES
                # =========================

                if len(name) < 3:
                    continue

                # =========================
                # REMOVE DUPLICATES
                # =========================

                if barcode:
                    unique_key = barcode

                elif batch:
                    unique_key = f"{name}_{batch}"

                else:
                    unique_key = f"{name}_{price}"

                if unique_key in seen:
                    continue

                seen.add(unique_key)

                # =========================
                # FINAL OUTPUT
                # =========================

                medicines.append({
                    "name": name,
                    "quantity": quantity,
                    "mrp": price,
                    "batch": batch,
                    "expiry": expiry,
                    "barcode": barcode,
                    "confidence": confidence
                })

            except Exception as e:
                print("Parser Error:", e)
                continue

        return medicines