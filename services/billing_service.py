from database import connect
from datetime import datetime
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    HRFlowable
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
import os


class BillingService:

    # =========================
    # SAVE BILL
    # =========================
    @staticmethod
    def save_bill(customer_name, customer_phone, cart, pdf_path):

        conn = connect()
        cursor = conn.cursor()

        # CART FORMAT:
        # barcode, batch, name, price, qty

        total = sum(item[3] * item[4] for item in cart)

        cursor.execute("""
        INSERT INTO bills (customer_name, customer_phone, total, date, pdf_path)
        VALUES (?, ?, ?, ?, ?)
        """, (
            customer_name,
            customer_phone,
            total,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            pdf_path
        ))

        bill_id = cursor.lastrowid

        # SAVE BILL ITEMS
        for item in cart:

            barcode, batch, name, price, qty = item

            cursor.execute("""
            INSERT INTO bill_items
            (bill_id, product_name, price, quantity, total)
            VALUES (?, ?, ?, ?, ?)
            """, (
                bill_id,
                name,
                price,
                qty,
                price * qty
            ))

        conn.commit()
        conn.close()

        return bill_id, total

    # =========================
    # GENERATE HALF PAGE PDF
    # =========================
    @staticmethod
    def generate_invoice(
            bill_id,
            customer_name,
            customer_phone,
            cart,
            total
    ):

        base_dir = os.path.dirname(os.path.abspath(__file__))

        invoice_dir = os.path.join(
            base_dir,
            "..",
            "invoices"
        )

        os.makedirs(invoice_dir, exist_ok=True)

        file_path = os.path.join(
            invoice_dir,
            f"invoice_{bill_id}.pdf"
        )

        # =========================
        # HALF A4 SIZE
        # =========================

        HALF_A4 = (595, 421)

        doc = SimpleDocTemplate(
            file_path,
            pagesize=HALF_A4,
            rightMargin=18,
            leftMargin=18,
            topMargin=15,
            bottomMargin=15
        )

        styles = getSampleStyleSheet()
        elements = []

        # =========================
        # STYLES
        # =========================

        title_style = ParagraphStyle(
            name='TitleStyle',
            parent=styles['Heading1'],
            fontSize=18,
            leading=22,
            alignment=TA_CENTER,
            textColor=colors.black
        )

        sub_title = ParagraphStyle(
            name='SubTitle',
            parent=styles['Normal'],
            fontSize=8.5,
            alignment=TA_CENTER,
            leading=12,
            textColor=colors.black
        )

        normal_style = ParagraphStyle(
            name='NormalStyle',
            parent=styles['Normal'],
            fontSize=8.5,
            leading=12,
            textColor=colors.black
        )

        right_style = ParagraphStyle(
            name='RightStyle',
            parent=styles['Normal'],
            fontSize=8.5,
            alignment=TA_RIGHT,
            textColor=colors.black
        )

        invoice_style = ParagraphStyle(
            name='InvoiceStyle',
            parent=styles['Heading2'],
            fontSize=12,
            alignment=TA_CENTER,
            textColor=colors.black
        )

        # =========================
        # HEADER
        # =========================

        elements.append(
            Paragraph(
                "MADHU MEDICAL STORE",
                title_style
            )
        )

        elements.append(
            Paragraph(
                """
                Indira Market, Dindori, Madhya Pradesh<br/>
                Mob: +91 9425165650<br/>
                Drug License No: 20/19/49/06/11/2016 | GSTIN: 23ACOPJ3858RIZT
                """,
                sub_title
            )
        )

        elements.append(Spacer(1, 5))

        elements.append(
            HRFlowable(
                width="100%",
                thickness=1,
                color=colors.black
            )
        )

        elements.append(Spacer(1, 6))

        elements.append(
            Paragraph(
                "<b>TAX INVOICE / CASH MEMO</b>",
                invoice_style
            )
        )

        elements.append(Spacer(1, 8))

        # =========================
        # CUSTOMER + BILL INFO
        # =========================

        left_info = f"""
        <b>Bill To:</b><br/>
        {customer_name}<br/>
        Mobile: {customer_phone}
        """

        right_info = f"""
        <b>Invoice No:</b> INV-{bill_id:05d}<br/>
        <b>Date:</b> {datetime.now().strftime("%d-%m-%Y")}<br/>
        <b>Time:</b> {datetime.now().strftime("%I:%M %p")}
        """

        info_table = Table(
            [
                [
                    Paragraph(left_info, normal_style),
                    Paragraph(right_info, right_style)
                ]
            ],
            colWidths=[260, 260]
        )

        info_table.setStyle(TableStyle([

            ('BOX', (0, 0), (-1, -1), 0.8, colors.black),

            ('VALIGN', (0, 0), (-1, -1), 'TOP'),

            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),

            ('TOPPADDING', (0, 0), (-1, -1), 6),

            ('LEFTPADDING', (0, 0), (-1, -1), 8),

            ('RIGHTPADDING', (0, 0), (-1, -1), 8),

        ]))

        elements.append(info_table)

        elements.append(Spacer(1, 10))

        # =========================
        # ITEMS TABLE
        # =========================

        data = [[
            "S.No",
            "Medicine Name",
            "Batch",
            "MRP",
            "Qty",
            "Amount"
        ]]

        grand_total = 0

        for index, item in enumerate(cart, start=1):

            barcode, batch, name, price, qty = item

            item_total = price * qty
            grand_total += item_total

            data.append([
                str(index),
                name,
                batch,
                f"Rs. {price:.2f}",
                str(qty),
                f"Rs. {item_total:.2f}"
            ])

        # TOTAL ROW
        data.append([
            "",
            "",
            "",
            "",
            "Total",
            f"Rs. {grand_total:.2f}"
        ])

        table = Table(
            data,
            colWidths=[40, 200, 70, 70, 45, 90]
        )

        table.setStyle(TableStyle([

            # HEADER
            ('BACKGROUND', (0, 0), (-1, 0),
             colors.lightgrey),

            ('TEXTCOLOR', (0, 0), (-1, 0),
             colors.black),

            ('FONTNAME', (0, 0), (-1, 0),
             'Helvetica-Bold'),

            ('FONTSIZE', (0, 0), (-1, 0),
             9),

            # BODY
            ('FONTNAME', (0, 1), (-1, -1),
             'Helvetica'),

            ('FONTSIZE', (0, 1), (-1, -1),
             8.5),

            # ALIGNMENT
            ('ALIGN', (0, 0), (-1, -1),
             'CENTER'),

            ('ALIGN', (1, 1), (1, -2),
             'LEFT'),

            # GRID
            ('GRID', (0, 0), (-1, -1),
             0.7, colors.black),

            # TOTAL ROW
            ('BACKGROUND', (0, -1), (-1, -1),
             colors.HexColor("#EAEAEA")),

            ('FONTNAME', (0, -1), (-1, -1),
             'Helvetica-Bold'),

            # PADDING
            ('TOPPADDING', (0, 0), (-1, -1),
             6),

            ('BOTTOMPADDING', (0, 0), (-1, -1),
             6),
        ]))

        elements.append(table)

        elements.append(Spacer(1, 12))

        # =========================
        # FOOTER
        # =========================

        elements.append(
            Paragraph(
                """
                <b>Terms & Conditions:</b><br/>
                • Goods once sold will not be taken back.<br/>
                • Please check medicines before leaving counter.<br/>
                • Keep invoice for future reference.<br/>
                • E.& O.E.
                """,
                normal_style
            )
        )

        elements.append(Spacer(1, 15))

        elements.append(
            Paragraph(
                "Authorized Signature",
                right_style
            )
        )

        # =========================
        # BUILD PDF
        # =========================

        doc.build(elements)

        return os.path.abspath(file_path)

    # =========================
    # BILL HISTORY FILTER
    # =========================
    @staticmethod
    def get_bills_by_filters(phone=None, date=None):

        conn = connect()
        cursor = conn.cursor()

        query = """
        SELECT
            id,
            customer_name,
            customer_phone,
            total,
            date
        FROM bills
        WHERE 1=1
        """

        params = []

        if phone:
            query += " AND customer_phone LIKE ?"
            params.append(f"%{phone}%")

        if date:
            query += " AND date LIKE ?"
            params.append(f"{date}%")

        query += " ORDER BY id DESC"

        cursor.execute(query, params)

        rows = cursor.fetchall()

        conn.close()

        return rows