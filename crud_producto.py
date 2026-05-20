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

class VentanaProducto:
    def __init__(self, parent):
        try:
            self.win = ttk.Toplevel(parent)
            self.win.title("Gestión de Productos")
            try:
                self.win.state('zoomed')
            except Exception:
                self.win.geometry("1024x700")

            self.id_seleccionado = None

            # --- Widgets ---
            form_frame = ttk.Frame(self.win, padding=(20, 10))
            form_frame.pack(fill=X)

            # Labels and Entries
            ttk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky="w", pady=5, padx=5)
            self.entry_nombre = ttk.Entry(form_frame, width=60)
            self.entry_nombre.grid(row=0, column=1, sticky="we", pady=5, padx=5)

            ttk.Label(form_frame, text="Precio (Bs.):").grid(row=1, column=0, sticky="w", pady=5, padx=5)
            self.entry_precio = ttk.Entry(form_frame)
            self.entry_precio.grid(row=1, column=1, sticky="we", pady=5, padx=5)

            ttk.Label(form_frame, text="Cant. o Peso Gr.:").grid(row=2, column=0, sticky="w", pady=5, padx=5)
            self.entry_cantidad = ttk.Entry(form_frame)
            self.entry_cantidad.grid(row=2, column=1, sticky="we", pady=5, padx=5)

            ttk.Label(form_frame, text="Fecha:").grid(row=3, column=0, sticky="w", pady=5, padx=5)
            self.entry_fecha = ttk.DateEntry(form_frame, bootstyle="primary", dateformat="%d-%m-%Y")
            self.entry_fecha.grid(row=3, column=1, sticky="we", pady=5, padx=5)

            form_frame.columnconfigure(1, weight=1)

            # Botones
            btn_frame = ttk.Frame(self.win, padding=(20, 10))
            btn_frame.pack(fill=X)
            
            self.btn_guardar = ttk.Button(btn_frame, text="Guardar", command=self.guardar, bootstyle="success")
            self.btn_guardar.pack(side=LEFT, expand=True, fill=X, padx=5)
            
            self.btn_actualizar = ttk.Button(btn_frame, text="Actualizar", command=self.actualizar, bootstyle="info", state=DISABLED)
            self.btn_actualizar.pack(side=LEFT, expand=True, fill=X, padx=5)
            
            self.btn_eliminar = ttk.Button(btn_frame, text="Eliminar", command=self.eliminar, bootstyle="danger", state=DISABLED)
            self.btn_eliminar.pack(side=LEFT, expand=True, fill=X, padx=5)
            
            self.btn_limpiar = ttk.Button(btn_frame, text="Limpiar Campos", command=self.limpiar_campos, bootstyle="warning")
            self.btn_limpiar.pack(side=LEFT, expand=True, fill=X, padx=5)
            
            self.btn_regresar = ttk.Button(btn_frame, text="Regresar", command=self.win.destroy, bootstyle="secondary")
            self.btn_regresar.pack(side=LEFT, expand=True, fill=X, padx=5)

            self.btn_imprimir_guardar = ttk.Button(btn_frame, text="Imprimir / Guardar", command=self.imprimir_o_guardar, bootstyle="primary")
            self.btn_imprimir_guardar.pack(side=LEFT, expand=True, fill=X, padx=5)

            #Tabla
            tree_frame = ttk.Frame(self.win, padding=(20, 10))
            tree_frame.pack(fill=BOTH, expand=True)
            
            coldata = [
                {"text": "ID", "stretch": False, "width": 50, "anchor": CENTER},
                {"text": "Nombre", "stretch": True},
                {"text": "Precio (Bs.)", "stretch": False, "width": 100, "anchor": E},
                {"text": "Cant/Peso Gr.", "stretch": False, "width": 100, "anchor": E},
                {"text": "Fecha", "stretch": False, "width": 120, "anchor": CENTER}
            ]
            self.tree = ttk.Treeview(tree_frame, columns=[c['text'] for c in coldata], show="headings", bootstyle="primary")
            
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

            self.limpiar_campos()
            self.refrescar_tabla()
        except Exception as e:
            print(f"Error in VentanaProducto.__init__: {e}")
            messagebox.showerror("Error", f"Error al abrir la ventana de productos: {e}")

    def abrir_calendario(self):
        top = ttk.Toplevel(self.win)
        top.title("Seleccionar Fecha")

        cal = Calendar(top, bootstyle="primary")
        cal.pack(expand=True, fill=BOTH, padx=10, pady=10)

        def on_date_select():
            selected_date = cal.selection
            if selected_date:
                self.entry_fecha.delete(0, END)
                self.entry_fecha.insert(0, selected_date.strftime('%d-%m-%Y'))
            top.destroy()

        ok_button = ttk.Button(top, text="OK", command=on_date_select, bootstyle="success")
        ok_button.pack(pady=(0, 10))

        self.win.update_idletasks()
        btn_x = self.btn_calendario.winfo_rootx()
        btn_y = self.btn_calendario.winfo_rooty()
        btn_height = self.btn_calendario.winfo_height()
        
        top.geometry(f'+{btn_x}+{btn_y + btn_height}')

        top.grab_set()
        self.win.wait_window(top)

    def refrescar_tabla(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        registros = database.obtener_productos()
        for reg in registros:
            reg = list(reg)
            reg[2] = f"{reg[2]:.2f}"
            try:
                fecha_obj = datetime.strptime(reg[4], '%Y-%m-%d').date()
                reg[4] = fecha_obj.strftime('%d-%m-%Y')
            except (ValueError, TypeError):
                pass
            self.tree.insert("", END, values=reg)

    def validar_campos(self, id_actual=None):
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            Messagebox.show_warning("El campo 'Nombre' es obligatorio.", "Campo Requerido", parent=self.win)
            return False
        
        if database.producto_nombre_existe(nombre, id_actual):
            Messagebox.show_warning(f"Ya existe un producto con el nombre '{nombre}'.", "Nombre Duplicado", parent=self.win)
            return False

        try:
            float(self.entry_precio.get())
        except ValueError:
            Messagebox.show_warning("El 'Precio' debe ser un número.", "Valor Inválido", parent=self.win)
            return False
        try:
            float(self.entry_cantidad.get())
        except ValueError:
            Messagebox.show_warning("'Cantidad o Peso' debe ser un número.", "Valor Inválido", parent=self.win)
            return False
        return True

    def guardar(self):
        if not self.validar_campos():
            return
        
        fecha_ui = self.entry_fecha.entry.get()
        fecha_db = datetime.strptime(fecha_ui, '%d-%m-%Y').strftime('%Y-%m-%d')
        nombre = self.entry_nombre.get().strip()
        precio = float(self.entry_precio.get())
        cantidad = float(self.entry_cantidad.get())

        try:
            database.agregar_producto(nombre, precio, cantidad, fecha_db)
            Messagebox.show_info("Producto guardado.", "Éxito", parent=self.win)
            self.refrescar_tabla()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo guardar: {e}", "Error", parent=self.win)

    def actualizar(self):
        if self.id_seleccionado is None: return
        if not self.validar_campos(self.id_seleccionado):
            return

        fecha_ui = self.entry_fecha.entry.get()
        fecha_db = datetime.strptime(fecha_ui, '%d-%m-%Y').strftime('%Y-%m-%d')
        nombre = self.entry_nombre.get().strip()
        precio = float(self.entry_precio.get())
        cantidad = float(self.entry_cantidad.get())

        try:
            database.actualizar_producto(self.id_seleccionado, nombre, precio, cantidad, fecha_db)
            Messagebox.show_info("Producto actualizado.", "Éxito", parent=self.win)
            self.refrescar_tabla()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo actualizar: {e}", "Error", parent=self.win)

    def eliminar(self):
        if self.id_seleccionado is None: return
        if Messagebox.okcancel("¿Eliminar este producto?", "Confirmar", parent=self.win) == "OK":
            try:
                database.eliminar_producto(self.id_seleccionado)
                Messagebox.show_info("Producto eliminado.", "Éxito", parent=self.win)
                self.refrescar_tabla()
                self.limpiar_campos()
            except Exception as e:
                if "FOREIGN KEY constraint failed" in str(e):
                    Messagebox.show_error("No se puede eliminar. El producto está en uso en Ventas.", "Error", parent=self.win)
                else:
                    Messagebox.show_error(f"No se pudo eliminar: {e}", "Error", parent=self.win)

    def limpiar_campos(self):
        self.id_seleccionado = None
        self.entry_nombre.delete(0, END)
        self.entry_precio.delete(0, END)
        self.entry_cantidad.delete(0, END)
        self.entry_fecha.entry.delete(0, END)
        self.entry_fecha.entry.insert(0, datetime.now().strftime('%d-%m-%Y'))
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection()[0])
        self.btn_actualizar.config(state=DISABLED)
        self.btn_eliminar.config(state=DISABLED)
        self.btn_guardar.config(state=NORMAL)
        self.entry_nombre.focus()

    def seleccionar_registro(self, event):
        try:
            selected_item = self.tree.selection()[0]
            values = self.tree.item(selected_item, "values")
            self.id_seleccionado = values[0]
            
            self.entry_nombre.delete(0, END)
            self.entry_nombre.insert(0, values[1])
            self.entry_precio.delete(0, END)
            self.entry_precio.insert(0, values[2])
            self.entry_cantidad.delete(0, END)
            self.entry_cantidad.insert(0, values[3])
            self.entry_fecha.entry.delete(0, END)
            self.entry_fecha.entry.insert(0, values[4])

            self.btn_actualizar.config(state=NORMAL)
            self.btn_eliminar.config(state=NORMAL)
            self.btn_guardar.config(state=DISABLED)
        except IndexError:
            pass

    def imprimir_o_guardar(self):
        dialog = Messagebox.yesnocancel(
            message="¿Qué deseas hacer con el reporte de productos?",
            title="Imprimir / Guardar Reporte",
            yes_text="Imprimir",
            no_text="Guardar como PDF",
            cancel_text="Cancelar",
            parent=self.win
        )

        if dialog == "Yes":  # Imprimir
            self.generar_pdf_reporte(imprimir=True)
        elif dialog == "No":  # Guardar como PDF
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

        pdf_filename = os.path.join(reports_dir, "Reporte_Productos.pdf")

        doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph("<b>Reporte de Productos</b>", styles['h1']))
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

        try:
            doc.build(story)
            if imprimir:
                if os.name == 'nt':
                    os.startfile(pdf_filename, "print")
                    messagebox.showinfo("Imprimir Reporte", "El reporte se ha enviado a la impresora.", parent=self.win)
                else:
                    messagebox.showwarning("Imprimir no Soportado", "La impresión directa solo está soportada en Windows.", parent=self.win)
            else:
                messagebox.showinfo("Guardar PDF", f"Reporte PDF guardado exitosamente en:\n{pdf_filename}", parent=self.win)
                if os.name == 'nt':
                    os.startfile(pdf_filename)
        except Exception as e:
            messagebox.showerror("Error al generar reporte", f"Ocurrió un error: {e}", parent=self.win)

def abrir_ventana_producto(parent):
    if not hasattr(parent, "ventana_producto") or not parent.ventana_producto.win.winfo_exists():
        parent.ventana_producto = VentanaProducto(parent)
    else:
        parent.ventana_producto.win.deiconify()
        parent.ventana_producto.win.lift()
        parent.ventana_producto.win.focus_force()
