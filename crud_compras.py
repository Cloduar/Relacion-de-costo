import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import database
from datetime import date, datetime
from ttkbootstrap.dialogs import Messagebox
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import os

class VentanaCompras:
    def __init__(self, parent):
        self.win = ttk.Toplevel(parent)
        self.win.title("Registro y Consulta de Compras")
        try:
            self.win.state('zoomed')
        except Exception:
            self.win.geometry("1200x800")

        self.mapa_productos = {}
        self.id_seleccionado = None

        # --- Formulario de Registro ---
        reg_frame = ttk.Labelframe(self.win, text="Registrar Nueva Compra", padding=(20, 10))
        reg_frame.pack(pady=10, padx=10, fill=X)

        ttk.Label(reg_frame, text="Producto:").grid(row=0, column=0, sticky="w", pady=5, padx=5)
        self.combo_producto = ttk.Combobox(reg_frame, state="readonly", width=30)
        self.combo_producto.grid(row=0, column=1, sticky="we", pady=5, padx=5)
        self.cargar_productos()

        ttk.Label(reg_frame, text="Cantidad:").grid(row=0, column=2, sticky="w", pady=5, padx=5)
        self.entry_cantidad = ttk.Entry(reg_frame, width=15)
        self.entry_cantidad.grid(row=0, column=3, sticky="w", pady=5, padx=5)

        ttk.Label(reg_frame, text="Precio Total (Bs.):").grid(row=1, column=0, sticky="w", pady=5, padx=5)
        self.entry_precio = ttk.Entry(reg_frame, width=30)
        self.entry_precio.grid(row=1, column=1, sticky="we", pady=5, padx=5)

        ttk.Label(reg_frame, text="Fecha:").grid(row=1, column=2, sticky="w", pady=5, padx=5)
        self.entry_fecha = ttk.DateEntry(reg_frame, bootstyle="primary", dateformat="%d/%m/%Y")
        self.entry_fecha.grid(row=1, column=3, sticky="w", pady=5, padx=5)

        reg_frame.columnconfigure(1, weight=1)

        # Botones CRUD en el formulario
        btns_form = ttk.Frame(reg_frame)
        btns_form.grid(row=2, column=0, columnspan=4, sticky="e", pady=10)
        self.btn_registrar = ttk.Button(btns_form, text="Registrar Compra", command=self.registrar_compra, bootstyle="success")
        self.btn_registrar.pack(side=LEFT, padx=5)
        self.btn_actualizar = ttk.Button(btns_form, text="Actualizar", command=self.actualizar_compra, bootstyle="info", state=DISABLED)
        self.btn_actualizar.pack(side=LEFT, padx=5)
        self.btn_eliminar = ttk.Button(btns_form, text="Eliminar", command=self.eliminar_compra, bootstyle="danger", state=DISABLED)
        self.btn_eliminar.pack(side=LEFT, padx=5)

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
        
        btn_mostrar_todo = ttk.Button(filter_frame, text="Mostrar Todo", command=self.mostrar_todo, bootstyle="secondary")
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
            options = {
                'anchor': col.get('anchor', W)
            }
            if 'width' in col:
                options['width'] = col['width']
            if 'stretch' in col:
                options['stretch'] = col['stretch']
            self.tree.column(col['text'], **options)

        self.tree.pack(fill=BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.seleccionar_registro)

        # Botón Regresar y Total
        back_frame = ttk.Frame(self.win, padding=(20, 10))
        back_frame.pack(fill=X)
        
        btn_guardar_pdf = ttk.Button(back_frame, text="Guardar PDF", command=self.generar_pdf_reporte, bootstyle="success")
        btn_guardar_pdf.pack(side=LEFT)
        
        self.lbl_total_compras = ttk.Label(back_frame, text="Total Compras: 0.00 Bs.", font=("Helvetica", 14, "bold"))
        self.lbl_total_compras.pack(side=LEFT, padx=20)

        btn_back = ttk.Button(back_frame, text="Regresar", command=self.win.destroy, bootstyle="secondary")
        btn_back.pack(side=RIGHT)

        self.limpiar_tabla()

    def generar_pdf_reporte(self):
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

        pdf_filename = os.path.join(reports_dir, "Reporte_Compras.pdf")

        doc = SimpleDocTemplate(pdf_filename, pagesize=A4, topMargin=inch, bottomMargin=inch)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph("<b>Reporte de Compras</b>", styles['h1']))
        story.append(Spacer(1, 0.2 * inch))

        # Estilo de tabla limpio
        table_style = TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'), # Header en negrita
            ('LINEABOVE', (0,0), (-1,0), 1, colors.black),   # Línea sobre el header
            ('LINEBELOW', (0,0), (-1,0), 1, colors.black),   # Línea bajo el header
            ('LINEBELOW', (0,-1), (-1,-1), 1, colors.black), # Línea al final de la tabla
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),             # Alinear todo a la izquierda
            ('ALIGN', (3, 1), (5, -1), 'RIGHT'),            # Alinear columnas numéricas a la derecha
        ])

        table = Table(data, hAlign='LEFT')
        table.setStyle(table_style)
        story.append(table)
        story.append(Spacer(1, 0.4 * inch))

        # Añadir el total al PDF
        total_text = self.lbl_total_compras.cget("text")
        p_total = Paragraph(f"<b>{total_text}</b>", styles['h3'])
        p_total.style.alignment = 2 # 0=left, 1=center, 2=right
        story.append(p_total)

        try:
            doc.build(story)
            messagebox.showinfo("Guardar PDF", f"""Reporte PDF guardado exitosamente en:
{pdf_filename}""", parent=self.win)
            if os.name == 'nt':
                os.startfile(pdf_filename)
        except Exception as e:
            messagebox.showerror("Error al generar reporte", f"Ocurrió un error: {e}", parent=self.win)

    def cargar_productos(self):
        productos = database.obtener_productos()
        self.mapa_productos = {nombre: id_ for id_, nombre, _, _, _ in productos}
        self.combo_producto['values'] = list(self.mapa_productos.keys())

    def _populate_treeview(self, historial_db):
        """Helper function to populate the treeview and calculate total."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        historial = []
        for reg in historial_db:
            reg = list(reg)
            # Format date from YYYY-MM-DD to dd/mm/yyyy
            try:
                reg[1] = datetime.strptime(reg[1], '%Y-%m-%d').strftime('%d/%m/%Y')
            except (ValueError, TypeError):
                pass # Keep original string if format is different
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
        """Fetches all purchase records and populates the treeview."""
        historial_db = database.obtener_compras_producto_con_detalle()
        self._populate_treeview(historial_db)

    def consultar_por_rango_fecha(self, fecha_inicio_db=None, fecha_fin_db=None):
        if fecha_inicio_db is None or fecha_fin_db is None:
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

    def mostrar_todo(self):
        self.fecha_inicio_filtro.entry.delete(0, END)
        self.fecha_fin_filtro.entry.delete(0, END)
        self.refrescar_historial()

    def limpiar_tabla(self):
        self.fecha_inicio_filtro.entry.delete(0, END)
        self.fecha_fin_filtro.entry.delete(0, END)
        self._populate_treeview([])

    def validar_campos(self):
        if not self.combo_producto.get():
            Messagebox.show_warning("Debe seleccionar un producto.", "Campo Requerido", parent=self.win)
            return False
        try:
            float(self.entry_cantidad.get())
        except ValueError:
            Messagebox.show_warning("La cantidad debe ser un número.", "Valor Inválido", parent=self.win)
            return False
        try:
            float(self.entry_precio.get())
        except ValueError:
            Messagebox.show_warning("El precio total debe ser un número.", "Valor Inválido", parent=self.win)
            return False
        return True

   # def registrar_compra(self):
   #     if not self.validar_campos():
   #         return

    #    id_producto = self.mapa_productos[nombre_producto]
    #    cantidad = float(self.entry_cantidad.get())
    #    precio = float(self.entry_precio.get())
    #    fecha_ui = self.entry_fecha.entry.get()
    #    try:
    #        fecha_db = datetime.strptime(fecha_ui, '%d/%m/%Y').strftime('%Y-%m-%d')
    #    except ValueError:
    #        Messagebox.show_warning("La fecha debe ser DD/MM/YYYY.", "Formato Inválido", parent=self.win)
    #        return

    #    try:
    #        database.agregar_compra_producto(id_producto, cantidad, precio, fecha_db)
    #        Messagebox.show_info("Compra registrada exitosamente.", "Éxito", parent=self.win)
    #        # Al registrar, refrescamos todo el historial para mostrar la nueva compra
    #        self.refrescar_historial()
    #        self.limpiar_campos()
    #    except Exception as e:
    #        Messagebox.show_error(f"No se pudo registrar la compra: {e}", "Error", parent=self.win)

    def registrar_compra(self):
        if not self.validar_campos():
            return

        nombre_producto = self.combo_producto.get()
        id_producto = self.mapa_productos[nombre_producto]
        cantidad = float(self.entry_cantidad.get())
        precio = float(self.entry_precio.get())
        fecha_ui = self.entry_fecha.entry.get()
        try:
            fecha_db = datetime.strptime(fecha_ui, '%d/%m/%Y').strftime('%Y-%m-%d')
        except ValueError:
            Messagebox.show_warning("La fecha debe ser DD/MM/YYYY.", "Formato Inválido", parent=self.win)
            return

        try:
            database.agregar_compra_producto(id_producto, cantidad, precio, fecha_db)
            Messagebox.show_info("Compra registrada exitosamente.", "Éxito", parent=self.win)
            # Mostrar solo las compras del día registrado
            self.consultar_por_rango_fecha(fecha_db, fecha_db)
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo registrar la compra: {e}", "Error", parent=self.win)

    def seleccionar_registro(self, event):
        try:
            selected_item = self.tree.selection()[0]
            values = self.tree.item(selected_item, "values")
            self.id_seleccionado = values[0]
            self.entry_fecha.entry.delete(0, END)
            self.entry_fecha.entry.insert(0, values[1])
            self.combo_producto.set(values[2])
            self.entry_cantidad.delete(0, END)
            self.entry_cantidad.insert(0, values[3])
            self.entry_precio.delete(0, END)
            self.entry_precio.insert(0, values[5])
            self.btn_actualizar.config(state=NORMAL)
            self.btn_eliminar.config(state=NORMAL)
        except IndexError:
            pass

    def actualizar_compra(self):
        if self.id_seleccionado is None:
            return
        if not self.validar_campos():
            return
        nombre_producto = self.combo_producto.get()
        id_producto = self.mapa_productos[nombre_producto]
        cantidad = float(self.entry_cantidad.get())
        precio = float(self.entry_precio.get())
        fecha_ui = self.entry_fecha.entry.get()
        try:
            fecha_db = datetime.strptime(fecha_ui, '%d/%m/%Y').strftime('%Y-%m-%d')
        except ValueError:
            Messagebox.show_warning("La fecha debe ser DD/MM/YYYY.", "Formato Inválido", parent=self.win)
            return
        try:
            database.actualizar_compra_producto(self.id_seleccionado, id_producto, cantidad, precio, fecha_db)
            Messagebox.show_info("Compra actualizada.", "Éxito", parent=self.win)
            self.refrescar_historial()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo actualizar la compra: {e}", "Error", parent=self.win)

    def eliminar_compra(self):
        if self.id_seleccionado is None:
            return
        if Messagebox.okcancel("¿Eliminar la compra seleccionada?", "Confirmar", parent=self.win) == "OK":
            try:
                database.eliminar_compra_producto(self.id_seleccionado)
                Messagebox.show_info("Compra eliminada.", "Éxito", parent=self.win)
                self.refrescar_historial()
                self.limpiar_campos()
            except Exception as e:
                Messagebox.show_error(f"No se pudo eliminar la compra: {e}", "Error", parent=self.win)

    def limpiar_campos(self):
        self.combo_producto.set("")
        self.entry_cantidad.delete(0, END)
        self.entry_precio.delete(0, END)
        self.entry_fecha.entry.delete(0, END)
        self.entry_fecha.entry.insert(0, date.today().strftime('%d/%m/%Y'))
        self.combo_producto.focus()
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection()[0])
        self.btn_actualizar.config(state=DISABLED)
        self.btn_eliminar.config(state=DISABLED)

def abrir_ventana_compras(parent):
    if not hasattr(parent, "ventana_compras") or not parent.ventana_compras.win.winfo_exists():
        parent.ventana_compras = VentanaCompras(parent)
    else:
        parent.ventana_compras.win.deiconify()
        parent.ventana_compras.win.lift()
        parent.ventana_compras.win.focus_force()