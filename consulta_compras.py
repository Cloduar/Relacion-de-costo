import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import database
from datetime import datetime
from ttkbootstrap.dialogs import Messagebox
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import os

class VentanaConsultaCompras:
    def __init__(self, parent):
        self.win = ttk.Toplevel(parent)
        self.win.title("Consulta de Compras por Fecha")
        try:
            self.win.state('zoomed')
        except Exception:
            self.win.geometry("1200x700")

        # --- Historial de Compras ---
        hist_frame = ttk.Labelframe(self.win, text="Historial de Compras", padding=(20, 10))
        hist_frame.pack(pady=10, padx=10, fill=BOTH, expand=True)

        # --- Filtros ---
        filter_frame = ttk.Frame(hist_frame)
        filter_frame.pack(fill=X, pady=5)
        
        ttk.Label(filter_frame, text="Desde:").pack(side=LEFT, padx=(0, 5))
        self.fecha_inicio_filtro = ttk.DateEntry(filter_frame, bootstyle="primary", dateformat="%d/%m/%Y")
        self.fecha_inicio_filtro.pack(side=LEFT, padx=5)

        ttk.Label(filter_frame, text="Hasta:").pack(side=LEFT, padx=(10, 5))
        self.fecha_fin_filtro = ttk.DateEntry(filter_frame, bootstyle="primary", dateformat="%d/%m/%Y")
        self.fecha_fin_filtro.pack(side=LEFT, padx=5)
        
        btn_consultar = ttk.Button(filter_frame, text="Consultar por Fecha", command=self.consultar_por_rango_fecha, bootstyle="info")
        btn_consultar.pack(side=LEFT, padx=5)
        
        btn_mostrar_todo = ttk.Button(filter_frame, text="Mostrar Todo", command=self.refrescar_historial, bootstyle="secondary")
        btn_mostrar_todo.pack(side=LEFT, padx=5)

        btn_limpiar_tabla = ttk.Button(filter_frame, text="Limpiar Tabla", command=self.limpiar_tabla, bootstyle="warning")
        btn_limpiar_tabla.pack(side=LEFT, padx=5)

        coldata = [
            {"text": "ID", "stretch": False, "width": 50, "anchor": CENTER},
            {"text": "Fecha", "stretch": False, "width": 100, "anchor": CENTER},
            {"text": "Producto", "stretch": True},
            {"text": "Cantidad", "stretch": False, "width": 80, "anchor": E},
            {"text": "Unidad", "stretch": False, "width": 80, "anchor": CENTER},
            {"text": "Precio Total (Bs.)", "stretch": False, "width": 120, "anchor": E}
        ]
        self.tree = ttk.Treeview(hist_frame, columns=[c['text'] for c in coldata], show="headings", bootstyle="primary")

        for col in coldata:
            self.tree.heading(col['text'], text=col['text'], anchor=col.get('anchor', W))
            self.tree.column(col['text'], width=col.get('width', 100), stretch=col.get('stretch', False), anchor=col.get('anchor', W))

        self.tree.pack(fill=BOTH, expand=True, pady=(5, 0))

        # Frame para el total (debajo de la tabla)
        summary_frame = ttk.Frame(hist_frame)
        summary_frame.pack(fill=X, pady=(10, 0))
        self.lbl_total_compras = ttk.Label(summary_frame, text="Total Compras: 0.00 Bs.", font=("Helvetica", 14, "bold"), bootstyle="info")
        self.lbl_total_compras.pack(side=RIGHT)

        # --- Botones ---
        btn_frame = ttk.Frame(self.win, padding=(20, 10))
        btn_frame.pack(fill=X, side=BOTTOM)

        btn_imprimir_guardar = ttk.Button(btn_frame, text="Imprimir / Guardar PDF", command=self.imprimir_o_guardar, bootstyle="primary")
        btn_imprimir_guardar.pack(side=LEFT, expand=True, fill=X, padx=(0,5))
        btn_back = ttk.Button(btn_frame, text="Regresar", command=self.win.destroy, bootstyle="secondary")
        btn_back.pack(side=LEFT, expand=True, fill=X, padx=(5,0))

        self.refrescar_historial()

    def _populate_treeview(self, historial_db):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        historial = []
        for reg in historial_db:
            reg = list(reg)
            try:
                reg[1] = datetime.strptime(reg[1], '%Y-%m-%d').strftime('%d/%m/%Y')
            except (ValueError, TypeError):
                pass
            historial.append(reg)

        total_compras = 0
        for reg in historial:
            try:
                precio = float(reg[5])
                total_compras += precio
                reg[5] = f"{precio:.2f}"
                self.tree.insert("", END, values=reg)
            except (ValueError, IndexError):
                pass
        
        self.lbl_total_compras.config(text=f"Total Compras: {total_compras:.2f} Bs.")

    def refrescar_historial(self):
        self.fecha_inicio_filtro.entry.delete(0, END)
        self.fecha_fin_filtro.entry.delete(0, END)
        historial_db = database.obtener_compras_producto_con_detalle()
        self._populate_treeview(historial_db)

    def consultar_por_rango_fecha(self):
        fecha_inicio_ui = self.fecha_inicio_filtro.entry.get()
        fecha_fin_ui = self.fecha_fin_filtro.entry.get()

        if not fecha_inicio_ui or not fecha_fin_ui:
            Messagebox.show_warning("Debe seleccionar una fecha de inicio y una de fin.", "Campos Vacíos", parent=self.win)
            return
        
        try:
            fecha_inicio_db = datetime.strptime(fecha_inicio_ui, '%d/%m/%Y').strftime('%Y-%m-%d')
            fecha_fin_db = datetime.strptime(fecha_fin_ui, '%d/%m/%Y').strftime('%Y-%m-%d')
        except ValueError:
            Messagebox.show_warning("La fecha debe tener el formato DD/MM/YYYY.", "Formato Inválido", parent=self.win)
            return

        historial_filtrado = database.obtener_compras_por_rango_fecha(fecha_inicio_db, fecha_fin_db)
        self._populate_treeview(historial_filtrado)

    def limpiar_tabla(self):
        self.fecha_inicio_filtro.entry.delete(0, END)
        self.fecha_fin_filtro.entry.delete(0, END)
        self._populate_treeview([])

    def imprimir_o_guardar(self):
        dialog = Messagebox.yesnocancel(
            message="¿Qué deseas hacer con el reporte de compras?",
            title="Imprimir / Guardar Reporte",
            yes_text="Imprimir",
            no_text="Guardar como PDF",
            cancel_text="Cancelar",
            parent=self.win
        )

        if dialog == "Yes":
            self.generar_pdf_reporte(imprimir=True)
        elif dialog == "No":
            self.generar_pdf_reporte(imprimir=False)

    def generar_pdf_reporte(self, imprimir=False):
        data = []
        headers = [self.tree.heading(col, 'text') for col in self.tree['columns']]
        data.append(headers)
        for item_id in self.tree.get_children():
            data.append(self.tree.item(item_id, "values"))

        if not data or len(data) <= 1:
            messagebox.showwarning("Generar PDF", "No hay datos para generar el reporte.", parent=self.win)
            return

        reports_dir = os.path.join(os.getcwd(), "reports")
        os.makedirs(reports_dir, exist_ok=True)

        pdf_filename = os.path.join(reports_dir, "Reporte_Consulta_Compras.pdf")

        doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph("<b>Reporte de Consulta de Compras</b>", styles['h1']))
        story.append(Spacer(1, 0.2 * inch))

        table = Table(data)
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

        # Añadir el total al PDF
        total_text = self.lbl_total_compras.cget("text")
        p = Paragraph(f"<b>{total_text}</b>", styles['h3'])
        p.style.alignment = 2 # 0=left, 1=center, 2=right
        story.append(p)

        try:
            doc.build(story)
            if imprimir:
                if os.name == 'nt':
                    os.startfile(pdf_filename, "print")
                else:
                    messagebox.showwarning("Imprimir no Soportado", "La impresión directa solo está soportada en Windows.", parent=self.win)
            else:
                messagebox.showinfo("Guardar PDF", f"Reporte PDF guardado en: {pdf_filename}", parent=self.win)
                if os.name == 'nt':
                    os.startfile(pdf_filename)
        except Exception as e:
            messagebox.showerror("Error al generar reporte", f"Ocurrió un error: {e}", parent=self.win)

def abrir_ventana_consulta_compras(parent):
    if not hasattr(parent, "ventana_consulta_compras") or not parent.ventana_consulta_compras.win.winfo_exists():
        parent.ventana_consulta_compras = VentanaConsultaCompras(parent)
    else:
        parent.ventana_consulta_compras.win.deiconify()
        parent.ventana_consulta_compras.win.lift()
        parent.ventana_consulta_compras.win.focus_force()