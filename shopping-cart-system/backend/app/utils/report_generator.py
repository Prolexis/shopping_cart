from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import cm
from io import BytesIO
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import cast, Date, func
from .. import models


def _base_doc(title: str):
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        topMargin=2*cm, bottomMargin=2*cm,
        leftMargin=2*cm, rightMargin=2*cm,
    )
    styles = getSampleStyleSheet()
    titulo_style = ParagraphStyle(
        'titulo', fontSize=18, spaceAfter=12,
        textColor=colors.HexColor('#1F4E79'),
        fontName='Helvetica-Bold',
    )
    return buf, doc, styles, titulo_style


def generar_reporte_operacional(db: Session, fecha_inicio: date, fecha_fin: date) -> bytes:
    buf, doc, styles, titulo_style = _base_doc("Reporte Operacional")
    elements = []

    elements.append(Paragraph("Reporte Operacional de Pedidos", titulo_style))
    elements.append(Paragraph(f"Periodo: {fecha_inicio} al {fecha_fin}", styles["Normal"]))
    elements.append(Spacer(1, 0.5*cm))

    pedidos = (
        db.query(models.Pedido)
        .filter(
            cast(models.Pedido.creado_en, Date) >= fecha_inicio,
            cast(models.Pedido.creado_en, Date) <= fecha_fin,
        )
        .order_by(models.Pedido.creado_en.desc())
        .all()
    )

    total_general = sum(p.total for p in pedidos)

    resumen = [
        ["Total pedidos", str(len(pedidos))],
        ["Ingresos en periodo", f"${total_general:,.2f}"],
        ["Promedio por pedido", f"${(total_general / len(pedidos)):,.2f}" if pedidos else "$0.00"],
    ]
    t_res = Table(resumen, colWidths=[8*cm, 8*cm])
    t_res.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#EBF3FB')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1F4E79')),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#AED6F1')),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.HexColor('#EBF3FB'), colors.HexColor('#D6EAF8')]),
    ]))
    elements.append(t_res)
    elements.append(Spacer(1, 0.5*cm))

    header = ["ID", "Fecha", "Usuario", "Items", "Total"]
    data = [header]
    for p in pedidos:
        data.append([
            str(p.id),
            p.creado_en.strftime("%Y-%m-%d %H:%M") if p.creado_en else "-",
            p.usuario.email if p.usuario else "-",
            str(len(p.items)),
            f"${p.total:,.2f}",
        ])
    data.append(["", "", "", "TOTAL", f"${total_general:,.2f}"])

    t = Table(data, colWidths=[1.5*cm, 4*cm, 5*cm, 2*cm, 3.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#F2F3F4')]),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#2E75B6')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))
    elements.append(t)

    doc.build(elements)
    return buf.getvalue()


def generar_reporte_gestion(db: Session) -> bytes:
    buf, doc, styles, titulo_style = _base_doc("Reporte de Gestion")
    elements = []

    elements.append(Paragraph("Reporte de Gestion - KPIs", titulo_style))
    elements.append(Paragraph(f"Generado: {date.today()}", styles["Normal"]))
    elements.append(Spacer(1, 0.5*cm))

    ingresos = float(db.query(func.coalesce(func.sum(models.Pedido.total), 0)).scalar())
    total_pedidos = db.query(func.count(models.Pedido.id)).scalar()
    total_clientes = db.query(func.count(models.Usuario.id)).filter(models.Usuario.rol == "cliente").scalar()
    total_productos = db.query(func.count(models.Producto.id)).filter(models.Producto.activo == True).scalar()
    promedio = ingresos / total_clientes if total_clientes else 0

    top = (
        db.query(models.Producto.nombre, func.sum(models.PedidoItem.cantidad).label("qty"))
        .join(models.PedidoItem, models.PedidoItem.producto_id == models.Producto.id)
        .group_by(models.Producto.nombre)
        .order_by(func.sum(models.PedidoItem.cantidad).desc())
        .first()
    )

    kpis = [
        ["KPI", "Valor"],
        ["Ingresos Totales", f"${ingresos:,.2f}"],
        ["Total Pedidos", str(total_pedidos)],
        ["Total Clientes", str(total_clientes)],
        ["Productos Activos", str(total_productos)],
        ["Promedio por Cliente", f"${promedio:,.2f}"],
        ["Producto Mas Vendido", top[0] if top else "N/A"],
    ]
    t = Table(kpis, colWidths=[9*cm, 7*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E79')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#EBF3FB')]),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 0.8*cm))

    cats = (
        db.query(models.Producto.categoria, func.sum(models.PedidoItem.cantidad).label("qty"))
        .join(models.PedidoItem, models.PedidoItem.producto_id == models.Producto.id)
        .group_by(models.Producto.categoria)
        .all()
    )
    if cats:
        elements.append(Paragraph("Distribucion por Categoria", titulo_style))
        elements.append(Spacer(1, 0.3*cm))
        cat_data = [["Categoria", "Unidades Vendidas"]]
        for c, q in cats:
            cat_data.append([c or "Sin categoria", str(int(q))])
        t2 = Table(cat_data, colWidths=[9*cm, 7*cm])
        t2.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E75B6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#EBF3FB')]),
        ]))
        elements.append(t2)

    doc.build(elements)
    return buf.getvalue()