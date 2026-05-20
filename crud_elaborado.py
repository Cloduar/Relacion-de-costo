import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import database
from ttkbootstrap.dialogs import Messagebox
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import os

class VentanaProductoAElaborar:
    def __init__(self, parent):
        self.win = ttk.Toplevel(parent)
        self.win.title("Gestión de Productos a Elaborar")
        try:
            self.win.state('zoomed')
        except Exception:
            self.win.geometry("1024x700")

        self.id_seleccionado = None

        # --- Widgets ---
        form_frame = ttk.Frame(self.win, padding=(20, 10))
        form_frame.pack(fill=X)

        ttk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky="w", pady=5, padx=5)
        self.entry_nombre = ttk.Entry(form_frame, width=50)
        self.entry_nombre.grid(row=0, column=1, sticky="we", pady=5, padx=5)

        ttk.Label(form_frame, text="Descripción:").grid(row=1, column=0, sticky="w", pady=5, padx=5)
        self.entry_desc = ttk.Entry(form_frame, width=50)
        self.entry_desc.grid(row=1, column=1, sticky="we", pady=5, padx=5)

        ttk.Label(form_frame, text="Ganancia (%):").grid(row=2, column=0, sticky="w", pady=5, padx=5)
        self.entry_ganancia = ttk.Entry(form_frame, width=20)
        self.entry_ganancia.grid(row=2, column=1, sticky="w", pady=5, padx=5)
        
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

        # Tabla
        tree_frame = ttk.Frame(self.win, padding=(20, 10))
        tree_frame.pack(fill=BOTH, expand=True)
        
        coldata = [
            {"text": "ID", "stretch": False, "width": 50, "anchor": CENTER},
            {"text": "Nombre", "stretch": True},
            {"text": "Descripción", "stretch": True},
            {"text": "Ganancia %", "stretch": False, "width": 100, "anchor": E}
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

        self.refrescar_tabla()

    def refrescar_tabla(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        registros = database.obtener_productos_elaborar()
        for reg in registros:
            self.tree.insert("", END, values=reg)

    def validar_campos(self):
        if not self.entry_nombre.get().strip():
            Messagebox.show_warning("El campo 'Nombre' es obligatorio.", "Campo Requerido", parent=self.win)
            return False
        try:
            float(self.entry_ganancia.get())
        except ValueError:
            Messagebox.show_warning("La 'Ganancia' debe ser un número.", "Valor Inválido", parent=self.win)
            return False
        return True

    def guardar(self):
        if not self.validar_campos():
            return
        
        nombre = self.entry_nombre.get().strip()
        desc = self.entry_desc.get().strip()
        ganancia = float(self.entry_ganancia.get())

        try:
            database.agregar_producto_elaborar(nombre, desc, ganancia)
            Messagebox.show_info("Producto guardado.", "Éxito", parent=self.win)
            self.refrescar_tabla()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo guardar: {e}", "Error", parent=self.win)

    def actualizar(self):
        if self.id_seleccionado is None: return
        if not self.validar_campos(): return

        nombre = self.entry_nombre.get().strip()
        desc = self.entry_desc.get().strip()
        ganancia = float(self.entry_ganancia.get())

        try:
            database.actualizar_producto_elaborar(self.id_seleccionado, nombre, desc, ganancia)
            Messagebox.show_info("Producto actualizado.", "Éxito", parent=self.win)
            self.refrescar_tabla()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo actualizar: {e}", "Error", parent=self.win)

    def eliminar(self):
        if self.id_seleccionado is None: return
        if Messagebox.okcancel("¿Eliminar este producto? Se borrará también su receta asociada.", "Confirmar", parent=self.win) == "OK":
            try:
                database.eliminar_producto_elaborar(self.id_seleccionado)
                Messagebox.show_info("Producto eliminado.", "Éxito", parent=self.win)
                self.refrescar_tabla()
                self.limpiar_campos()
            except Exception as e:
                Messagebox.show_error(f"No se pudo eliminar: {e}", "Error", parent=self.win)

    def limpiar_campos(self):
        self.id_seleccionado = None
        self.entry_nombre.delete(0, END)
        self.entry_desc.delete(0, END)
        self.entry_ganancia.delete(0, END)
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
            self.entry_desc.delete(0, END)
            self.entry_desc.insert(0, values[2])
            self.entry_ganancia.delete(0, END)
            self.entry_ganancia.insert(0, values[3])

            self.btn_actualizar.config(state=NORMAL)
            self.btn_eliminar.config(state=NORMAL)
            self.btn_guardar.config(state=DISABLED)
        except IndexError:
            pass

    def imprimir_o_guardar(self):
        dialog = Messagebox.yesnocancel(
            message="¿Qué deseas hacer con el reporte de productos a elaborar?",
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
        # Get data from Treeview
        data = []
        # Add headers
        headers = [self.tree.heading(col, 'text') for col in self.tree['columns']]
        data.append(headers)
        # Add rows
        for item_id in self.tree.get_children():
            data.append(self.tree.item(item_id, "values"))

        if not data or len(data) <= 1: # Only headers, no data
            messagebox.showwarning("Generar PDF", "No hay datos para generar el reporte.", parent=self.win)
            return

        # Create reports directory if it doesn't exist
        reports_dir = os.path.join(os.getcwd(), "reports")
        os.makedirs(reports_dir, exist_ok=True)

        # PDF filename
        pdf_filename = os.path.join(reports_dir, "Reporte_Productos_Elaborar.pdf")

        doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        # Title
        story.append(Paragraph("<b>Reporte de Productos a Elaborar</b>", styles['h1']))
        story.append(Spacer(1, 0.2 * inch))

        # Table style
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

def abrir_ventana_elaborado(parent):
    if not hasattr(parent, "ventana_elaborado") or not parent.ventana_elaborado.win.winfo_exists():
        parent.ventana_elaborado = VentanaProductoAElaborar(parent)
    else:
        parent.ventana_elaborado.win.deiconify()
        parent.ventana_elaborado.win.lift()
        parent.ventana_elaborado.win.focus_force()

