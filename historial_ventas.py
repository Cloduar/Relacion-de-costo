import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, filedialog
import database
from datetime import date, datetime
from ttkbootstrap.dialogs import Messagebox
import webbrowser
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

class VentanaHistorialVentas:
    def __init__(self, parent):
        self.win = ttk.Toplevel(parent)
        self.win.title("Historial y Gestión de Ventas")
        try:
            self.win.state('zoomed')
        except Exception:
            self.win.geometry("1280x720")

        # --- Controles de Fecha ---
        filter_frame = ttk.Labelframe(self.win, text="Filtrar por Fecha", padding=10)
        filter_frame.pack(padx=10, pady=10, fill=X)

        ttk.Label(filter_frame, text="Desde:").pack(side=LEFT, padx=(0, 5))
        self.fecha_inicio_entry = ttk.DateEntry(filter_frame, bootstyle="primary", dateformat="%d-%m-%Y")
        self.fecha_inicio_entry.pack(side=LEFT, padx=5)

        ttk.Label(filter_frame, text="Hasta:").pack(side=LEFT, padx=(10, 5))
        self.fecha_fin_entry = ttk.DateEntry(filter_frame, bootstyle="primary", dateformat="%d-%m-%Y")
        self.fecha_fin_entry.pack(side=LEFT, padx=5)

        self.btn_buscar = ttk.Button(filter_frame, text="Buscar", command=self.buscar_ventas, bootstyle="info")
        self.btn_buscar.pack(side=LEFT, padx=10)

        self.btn_mostrar_todo = ttk.Button(filter_frame, text="Mostrar Todo", command=self.mostrar_todo, bootstyle="secondary")
        self.btn_mostrar_todo.pack(side=LEFT, padx=5)

        self.btn_limpiar = ttk.Button(filter_frame, text="Limpiar", command=self.limpiar_vista, bootstyle="warning")
        self.btn_limpiar.pack(side=LEFT, padx=5)

        # Separador
        ttk.Separator(filter_frame, orient=VERTICAL).pack(side=LEFT, fill=Y, padx=20)

        self.btn_eliminar = ttk.Button(filter_frame, text="Eliminar Ventas Mostradas", command=self.eliminar_ventas, bootstyle="danger")
        self.btn_eliminar.pack(side=LEFT, padx=10)

        self.btn_guardar = ttk.Button(filter_frame, text="Guardar como PDF", command=self.guardar_informe, bootstyle="success")
        self.btn_guardar.pack(side=LEFT, padx=10)

        # --- Paned Window para dividir la vista ---
        main_pane = ttk.PanedWindow(self.win, orient=VERTICAL)
        main_pane.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # --- Frame Superior (Detalle de ventas) ---
        top_frame = ttk.Frame(main_pane, padding=0)
        main_pane.add(top_frame, weight=3) # Más peso para la tabla principal

        # --- Tabla de Resultados ---
        result_frame = ttk.Frame(top_frame)
        result_frame.pack(fill=BOTH, expand=True)

        coldata = ["ID Venta", "Fecha", "Producto Vendido", "Cant.", "Costo Unit.", "Precio Unit.", "Total", "Ganancia"]
        self.tree = ttk.Treeview(result_frame, columns=coldata, show="headings", bootstyle="secondary")
        for col in coldata:
            self.tree.heading(col, text=col)
        
        self.tree.column("ID Venta", width=80, anchor=CENTER)
        self.tree.column("Fecha", width=100, anchor=CENTER)
        self.tree.column("Producto Vendido", width=300)
        self.tree.column("Cant.", width=60, anchor=E)
        self.tree.column("Costo Unit.", width=100, anchor=E)
        self.tree.column("Precio Unit.", width=100, anchor=E)
        self.tree.column("Total", width=100, anchor=E)
        self.tree.column("Ganancia", width=100, anchor=E)

        self.tree.pack(fill=BOTH, expand=True)

        # --- Frame Inferior (Resúmenes) ---
        bottom_frame = ttk.Frame(main_pane, padding=0)
        main_pane.add(bottom_frame, weight=2) # Menos peso para los resúmenes

        # --- Resumen Total (Grid) ---
        summary_frame = ttk.Labelframe(bottom_frame, text="Resumen de Totales", padding=10)
        summary_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 5))
        
        # Fila 1 de totales
        ttk.Label(summary_frame, text="PRODUCTOS VENDIDOS:", font="-weight bold").grid(row=0, column=0, sticky="w", padx=5)
        self.lbl_total_cantidad = ttk.Label(summary_frame, text="0", font="-weight bold")
        self.lbl_total_cantidad.grid(row=0, column=1, sticky="e", padx=5)

        ttk.Label(summary_frame, text="TOTAL EFECTIVO:", font="-weight bold").grid(row=0, column=2, sticky="w", padx=20)
        self.lbl_total_efectivo = ttk.Label(summary_frame, text="0.00 Bs.", font="-weight bold", bootstyle="success")
        self.lbl_total_efectivo.grid(row=0, column=3, sticky="e", padx=5)

        # Fila 2 de totales
        ttk.Label(summary_frame, text="TOTAL VENTA:", font="-weight bold").grid(row=1, column=0, sticky="w", padx=5, pady=(5,0))
        self.lbl_total_venta = ttk.Label(summary_frame, text="0.00 Bs.", font="-weight bold", bootstyle="info")
        self.lbl_total_venta.grid(row=1, column=1, sticky="e", padx=5, pady=(5,0))

        ttk.Label(summary_frame, text="TOTAL PUNTO:", font="-weight bold").grid(row=1, column=2, sticky="w", padx=20, pady=(5,0))
        self.lbl_total_punto = ttk.Label(summary_frame, text="0.00 Bs.", font="-weight bold", bootstyle="success")
        self.lbl_total_punto.grid(row=1, column=3, sticky="e", padx=5, pady=(5,0))

        # Fila 3 de totales
        ttk.Label(summary_frame, text="GANANCIA TOTAL:", font="-weight bold").grid(row=2, column=0, sticky="w", padx=5, pady=(5,0))
        self.lbl_total_ganancia = ttk.Label(summary_frame, text="0.00 Bs.", font="-weight bold", bootstyle="success")
        self.lbl_total_ganancia.grid(row=2, column=1, sticky="e", padx=5, pady=(5,0))

        ttk.Label(summary_frame, text="TOTAL PAGO MÓVIL:", font="-weight bold").grid(row=2, column=2, sticky="w", padx=20, pady=(5,0))
        self.lbl_total_pagomovil = ttk.Label(summary_frame, text="0.00 Bs.", font="-weight bold", bootstyle="success")
        self.lbl_total_pagomovil.grid(row=2, column=3, sticky="e", padx=5, pady=(5,0))

        summary_frame.columnconfigure(1, weight=1)
        summary_frame.columnconfigure(3, weight=1)

        # --- Resumen por Producto (Nueva Tabla) ---
        summary_product_frame = ttk.Labelframe(bottom_frame, text="Resumen por Producto", padding=10)
        summary_product_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=(5, 0))

        coldata_summary = ["Producto", "Cantidad Total", "Monto Total Vendido"]
        self.tree_summary = ttk.Treeview(summary_product_frame, columns=coldata_summary, show="headings", bootstyle="primary")
        for col in coldata_summary:
            self.tree_summary.heading(col, text=col)
        
        self.tree_summary.column("Producto", width=250)
        self.tree_summary.column("Cantidad Total", width=100, anchor=E)
        self.tree_summary.column("Monto Total Vendido", width=150, anchor=E)
        
        self.tree_summary.pack(fill=BOTH, expand=True)

        # Cargar ventas del día por defecto
        self.buscar_ventas()

    def _populate_treeview(self, ventas, resumen_productos=None):
        # Limpiar tablas
        for i in self.tree.get_children():
            self.tree.delete(i)
        for i in self.tree_summary.get_children():
            self.tree_summary.delete(i)

        # Si no hay ventas, no hacer nada más
        if not ventas:
            self.lbl_total_cantidad.config(text="0")
            self.lbl_total_venta.config(text="0.00 Bs.")
            self.lbl_total_ganancia.config(text="0.00 Bs.")
            self.lbl_total_efectivo.config(text="0.00 Bs.")
            self.lbl_total_punto.config(text="0.00 Bs.")
            self.lbl_total_pagomovil.config(text="0.00 Bs.")
            return

        total_venta = 0
        total_ganancia = 0
        total_cantidad = 0
        total_efectivo = 0
        total_punto = 0
        total_pagomovil = 0

        for venta in ventas:
            id_v, fecha_v, prod_v, cant_v, costo_v, precio_v_total, ganancia_v, efectivo, punto, pagomovil = venta
            
            total_cantidad += cant_v
            total_venta += precio_v_total
            total_ganancia += ganancia_v
            total_efectivo += efectivo or 0
            total_punto += punto or 0
            total_pagomovil += pagomovil or 0

            precio_unitario = precio_v_total / cant_v if cant_v > 0 else 0

            venta_formateada = (
                id_v,
                datetime.strptime(fecha_v, '%Y-%m-%d').strftime('%d-%m-%Y'),
                prod_v,
                cant_v,
                f"{costo_v:.2f}",
                f"{precio_unitario:.2f}",
                f"{precio_v_total:.2f}",
                f"{ganancia_v:.2f}"
            )
            self.tree.insert("", "end", values=venta_formateada)

        # Actualizar etiquetas de resumen general
        self.lbl_total_cantidad.config(text=f"{total_cantidad}")
        self.lbl_total_venta.config(text=f"{total_venta:.2f} Bs.")
        self.lbl_total_ganancia.config(text=f"{total_ganancia:.2f} Bs.")
        self.lbl_total_efectivo.config(text=f"{total_efectivo:.2f} Bs.")
        self.lbl_total_punto.config(text=f"{total_punto:.2f} Bs.")
        self.lbl_total_pagomovil.config(text=f"{total_pagomovil:.2f} Bs.")

        # Poblar tabla de resumen por producto
        if resumen_productos:
            for producto, cant_total, monto_total in resumen_productos:
                resumen_formateado = (
                    producto,
                    cant_total,
                    f"{monto_total:.2f} Bs."
                )
                self.tree_summary.insert("", "end", values=resumen_formateado)

    def buscar_ventas(self):
        try:
            fecha_inicio_str = self.fecha_inicio_entry.entry.get()
            fecha_fin_str = self.fecha_fin_entry.entry.get()
            fecha_inicio_db = datetime.strptime(fecha_inicio_str, '%d-%m-%Y').strftime('%Y-%m-%d')
            fecha_fin_db = datetime.strptime(fecha_fin_str, '%d-%m-%Y').strftime('%Y-%m-%d')
        except ValueError:
            Messagebox.show_error("El formato de fecha debe ser DD-MM-YYYY.", "Error de Fecha", parent=self.win)
            return

        ventas = database.obtener_ventas_por_rango_fecha(fecha_inicio_db, fecha_fin_db)
        resumen = database.obtener_resumen_productos_vendidos(fecha_inicio_db, fecha_fin_db)
        self._populate_treeview(ventas, resumen)

    def mostrar_todo(self):
        fecha_inicio_db = '2000-01-01'
        fecha_fin_db = '2999-12-31'
        
        self.fecha_inicio_entry.entry.delete(0, END)
        self.fecha_fin_entry.entry.delete(0, END)

        ventas = database.obtener_ventas_por_rango_fecha(fecha_inicio_db, fecha_fin_db)
        resumen = database.obtener_resumen_productos_vendidos(fecha_inicio_db, fecha_fin_db)
        self._populate_treeview(ventas, resumen)

    def limpiar_vista(self):
        self.fecha_inicio_entry.entry.delete(0, END)
        self.fecha_fin_entry.entry.delete(0, END)
        self._populate_treeview([], [])

    def eliminar_ventas(self):
        items_en_tabla = self.tree.get_children()
        if not items_en_tabla:
            Messagebox.show_warning("No hay ventas en la tabla para eliminar.", "Operación Vacía", parent=self.win)
            return

        fecha_inicio_str = self.fecha_inicio_entry.entry.get()
        fecha_fin_str = self.fecha_fin_entry.entry.get()

        msg = f"""¿Está TOTALMENTE SEGURO de que desea eliminar todas las ventas entre el {fecha_inicio_str} y el {fecha_fin_str}?

ESTA ACCIÓN ES IRREVERSIBLE."""
        
        if Messagebox.okcancel(message=msg, title="CONFIRMAR ELIMINACIÓN PERMANENTE", alert=True, parent=self.win) != "OK":
            return

        try:
            fecha_inicio_db = datetime.strptime(fecha_inicio_str, '%d-%m-%Y').strftime('%Y-%m-%d')
            fecha_fin_db = datetime.strptime(fecha_fin_str, '%d-%m-%Y').strftime('%Y-%m-%d')
        except ValueError:
            Messagebox.show_error("El formato de fecha es incorrecto.", "Error de Fecha", parent=self.win)
            return

        filas_eliminadas = database.eliminar_ventas_por_rango_fecha(fecha_inicio_db, fecha_fin_db)

        if filas_eliminadas > 0:
            Messagebox.show_info(f"Se han eliminado {filas_eliminadas} registros de venta.", "Eliminación Exitosa", parent=self.win)
        else:
            Messagebox.show_warning("No se eliminó ninguna venta.", "Sin Cambios", parent=self.win)

        self.buscar_ventas()

    def guardar_informe(self):
        if not self.tree.get_children():
            Messagebox.show_warning("No hay datos para generar un informe.", "Datos Vacíos", parent=self.win)
            return

        filepath = filedialog.asksaveasfilename(
            title="Guardar Informe como PDF",
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf"), ("All files", "*.*")],
            initialfile=f"Historial_Ventas_{self.fecha_inicio_entry.entry.get()}_a_{self.fecha_fin_entry.entry.get()}.pdf"
        )

        if not filepath:
            return

        try:
            self.generar_pdf_historial(filepath)
            Messagebox.show_info(f"""Informe PDF guardado exitosamente en:
{filepath}""", "Informe Generado", parent=self.win)
            if os.name == 'nt':
                os.startfile(filepath)
        except Exception as e:
            Messagebox.show_error(f"No se pudo generar el PDF: {e}", "Error de Guardado", parent=self.win)

    def generar_pdf_historial(self, filepath):
        doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        styles = getSampleStyleSheet()
        story = []

        # Title
        story.append(Paragraph("Historial de Ventas", styles['h1']))
        periodo_str = f"Periodo del {self.fecha_inicio_entry.entry.get()} al {self.fecha_fin_entry.entry.get()}"
        story.append(Paragraph(periodo_str, styles['h3']))
        story.append(Spacer(1, 0.2 * inch))

        # Table Data
        columnas = [self.tree.heading(col)["text"] for col in self.tree["columns"]]
        datos_tabla = [columnas] + [self.tree.item(item_id)["values"] for item_id in self.tree.get_children()]

        table = Table(datos_tabla)
        style = TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('LINEABOVE', (0,0), (-1,0), 2, colors.black),
            ('LINEBELOW', (0,0), (-1,0), 2, colors.black),
            ('LINEBELOW', (0,-1), (-1,-1), 2, colors.black),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
        ])
        table.setStyle(style)
        story.append(table)
        story.append(Spacer(1, 0.4 * inch))

        # Product Summary Table (First)
        if self.tree_summary.get_children():
            story.append(Paragraph("<b>Resumen por Producto</b>", styles['h2']))
            story.append(Spacer(1, 0.1 * inch))
            
            columnas_resumen = [self.tree_summary.heading(col)["text"] for col in self.tree_summary["columns"]]
            datos_resumen = [columnas_resumen] + [self.tree_summary.item(item_id)["values"] for item_id in self.tree_summary.get_children()]

            table_resumen = Table(datos_resumen)
            style_resumen = TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'), # Align numbers to the right
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('LINEABOVE', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,-1), (-1,-1), 2, colors.black),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
            ])
            table_resumen.setStyle(style_resumen)
            story.append(table_resumen)
            story.append(Spacer(1, 0.4 * inch))

        # General Summary (Second)
        story.append(Paragraph("<b>Resumen de Totales</b>", styles['h2']))
        story.append(Spacer(1, 0.1 * inch))

        summary_text = f"""
        <b>Productos Vendidos:</b> {self.lbl_total_cantidad.cget('text')}<br/>
        <br/>
        <b>Venta Total:</b> {self.lbl_total_venta.cget('text')}<br/>
        <b>Ganancia Total:</b> {self.lbl_total_ganancia.cget('text')}<br/>
        <br/>
        <b>Total Efectivo:</b> {self.lbl_total_efectivo.cget('text')}<br/>
        <b>Total Punto:</b> {self.lbl_total_punto.cget('text')}<br/>
        <b>Total Pago Móvil:</b> {self.lbl_total_pagomovil.cget('text')}<br/>
        """
        story.append(Paragraph(summary_text, styles['BodyText']))

        doc.build(story)

def abrir_ventana_historial(parent):
    if not hasattr(parent, "ventana_historial") or not parent.ventana_historial.win.winfo_exists():
        parent.ventana_historial = VentanaHistorialVentas(parent)
    else:
        parent.ventana_historial.win.deiconify()
        parent.ventana_historial.win.lift()
        parent.ventana_historial.win.focus_force()