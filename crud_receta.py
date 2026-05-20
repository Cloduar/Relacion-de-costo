import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import database
from tkinter import simpledialog
from ttkbootstrap.dialogs import Messagebox
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import os

class VentanaReceta:
    def __init__(self, parent):
        self.win = ttk.Toplevel(parent)
        self.win.title("Gestión de Recetas")
        try:
            self.win.state('zoomed')
        except Exception:
            self.win.geometry("1200x800")

        self.mapa_elaborados = {}
        self.mapa_productos = {}
        self.id_elaborado_seleccionado = None

        # --- Selección de Producto a Elaborar ---
        sel_frame = ttk.Labelframe(self.win, text="Seleccionar Producto a Elaborar", padding=(20, 10))
        sel_frame.grid(row=0, column=0, pady=10, padx=10, sticky="ew")
        ttk.Label(sel_frame, text="Producto:").pack(side=LEFT, padx=5)
        self.combo_elaborado = ttk.Combobox(sel_frame, state="readonly", width=50)
        self.combo_elaborado.pack(side=LEFT, expand=True, fill=X, padx=5)
        self.cargar_productos_elaborar()

        # --- Visualización de la Receta ---
        receta_frame = ttk.Labelframe(self.win, text="Ingredientes Fijo", padding=(20, 10))
        receta_frame.grid(row=1, column=0, pady=10, padx=10, sticky="nsew")
        
        coldata_receta = [
            {"text": "ID", "stretch": False, "width": 0},
            {"text": "Ingrediente", "stretch": True},
            {"text": "Cantidad", "stretch": False, "width": 100, "anchor": E},
            {"text": "Costo", "stretch": False, "width": 100, "anchor": CENTER}
        ]
        self.tree = ttk.Treeview(receta_frame, columns=[c['text'] for c in coldata_receta], show="headings", bootstyle="primary")
        for col in coldata_receta:
            self.tree.heading(col['text'], text=col['text'], anchor=col.get('anchor', W))
            options = {
                'anchor': col.get('anchor', W)
            }
            if 'width' in col:
                options['width'] = col['width']
            if 'stretch' in col:
                options['stretch'] = col['stretch']
            self.tree.column(col['text'], **options)

        self.tree.grid(row=0, column=0, sticky="nsew", columnspan=8)
        receta_frame.grid_rowconfigure(0, weight=1)
        receta_frame.grid_columnconfigure(0, weight=1)

        # Frame para añadir ingredientes
        add_frame = ttk.Frame(receta_frame)
        add_frame.grid(row=1, column=0, pady=5, sticky="ew", columnspan=8)
        ttk.Label(add_frame, text="Producto:").grid(row=0, column=0, padx=5)
        self.combo_producto = ttk.Combobox(add_frame, state="readonly", width=30)
        self.combo_producto.grid(row=0, column=1, padx=5)
        self.cargar_productos()
        ttk.Label(add_frame, text="Cantidad:").grid(row=0, column=2, padx=5)
        self.entry_cantidad = ttk.Entry(add_frame, width=10)
        self.entry_cantidad.grid(row=0, column=3, padx=5)
        self.btn_add = ttk.Button(add_frame, text="Añadir Ingrediente", command=self.agregar_ingrediente, bootstyle="success")
        self.btn_add.grid(row=0, column=4, padx=5)
        self.btn_del = ttk.Button(add_frame, text="Quitar Seleccionado", command=self.quitar_ingrediente, bootstyle="danger")
        self.btn_del.grid(row=0, column=5, padx=5)
        self.btn_mod = ttk.Button(add_frame, text="Modificar Cantidad", command=self.modificar_cantidad_ingrediente, bootstyle="warning")
        self.btn_mod.grid(row=0, column=6, padx=5)
        self.btn_clone = ttk.Button(add_frame, text="Clonar Receta desde...", command=self.abrir_dialogo_clonar, bootstyle="info")
        self.btn_clone.grid(row=0, column=7, padx=5)

        # --- Acciones ---
        action_frame = ttk.Frame(self.win, padding=(20, 10))
        action_frame.grid(row=2, column=0, pady=10, padx=10, sticky="ew")

        # --- Extras/Sabores ---
        extras_frame = ttk.Labelframe(action_frame, text="Contornos / Sabores (no duplica receta base)", padding=(20, 10))
        extras_frame.grid(row=0, column=0, pady=10, sticky="nsew")
        action_frame.grid_columnconfigure(0, weight=1)
        action_frame.grid_rowconfigure(0, weight=1)

        #Tabla de extras
        coldata_extras = [
            {"text": "ID", "stretch": False, "width": 0},
            {"text": "Producto", "stretch": True},
            {"text": "Cantidad", "stretch": False, "width": 100, "anchor": E},
            {"text": "Costo", "stretch": False, "width": 100, "anchor": CENTER},
            {"text": "Costo Total", "stretch": False, "width": 120, "anchor": CENTER},
            {"text": "Precio Sugerido", "stretch": False, "width": 120, "anchor": CENTER}
        ]
        self.tree_extras = ttk.Treeview(extras_frame, columns=[c['text'] for c in coldata_extras], show="headings", bootstyle="info")
        for col in coldata_extras:
            self.tree_extras.heading(col['text'], text=col['text'], anchor=col.get('anchor', W))
            options = {
                'anchor': col.get('anchor', W)
            }
            if 'width' in col:
                options['width'] = col['width']
            if 'stretch' in col:
                options['stretch'] = col['stretch']
            self.tree_extras.column(col['text'], **options)
        self.tree_extras.grid(row=0, column=0, sticky="ew")

        # Formulario para agregar extra
        add_extra_frame = ttk.Frame(extras_frame)
        add_extra_frame.grid(row=1, column=0, pady=8, sticky="ew")
        extras_frame.grid_columnconfigure(0, weight=1)
        ttk.Label(add_extra_frame, text="Producto:").grid(row=0, column=0, padx=5)
        self.combo_extra_producto = ttk.Combobox(add_extra_frame, state="readonly", width=40)
        self.combo_extra_producto.grid(row=0, column=1, padx=5)
        self.combo_extra_producto['values'] = self.combo_producto['values']

        ttk.Label(add_extra_frame, text="Cantidad:").grid(row=0, column=2, padx=5)
        self.entry_extra_cantidad = ttk.Entry(add_extra_frame, width=12)
        self.entry_extra_cantidad.grid(row=0, column=3, padx=5)

        ttk.Button(add_extra_frame, text="Añadir Contorno", command=self.agregar_extra, bootstyle="success").grid(row=0, column=4, padx=5)
        ttk.Button(add_extra_frame, text="Quitar Contorno", command=self.quitar_extra, bootstyle="danger").grid(row=0, column=5, padx=5)
        ttk.Button(add_extra_frame, text="Modificar Cantidad", command=self.modificar_cantidad_extra, bootstyle="warning").grid(row=0, column=6, padx=5)

        # Costo total (base + extras)
        cost_frame = ttk.Frame(action_frame)
        cost_frame.grid(row=1, column=0, pady=8, sticky="ew")
        ttk.Label(cost_frame, text="Costo base:").pack(side=LEFT)
        self.lbl_costo_base = ttk.Label(cost_frame, text="0.00", font=("Helvetica", 10, "bold"))
        self.lbl_costo_base.pack(side=LEFT, padx=6)
        ttk.Label(cost_frame, text="Extras:").pack(side=LEFT, padx=(12, 0))
        self.lbl_costo_extras = ttk.Label(cost_frame, text="0.00", font=("Helvetica", 10, "bold"))
        self.lbl_costo_extras.pack(side=LEFT, padx=6)
        ttk.Label(cost_frame, text="Total:").pack(side=LEFT, padx=(12, 0))
        self.lbl_costo_total = ttk.Label(cost_frame, text="0.00", font=("Helvetica", 12, "bold"))
        self.lbl_costo_total.pack(side=LEFT, padx=6)

        # Botones finales (moved into cost_frame)
        btn_imprimir_guardar = ttk.Button(cost_frame, text="Imprimir / Guardar", command=self.imprimir_o_guardar, bootstyle="success")
        btn_imprimir_guardar.pack(side=RIGHT, padx=5)
        btn_back = ttk.Button(cost_frame, text="Regresar", command=self.win.destroy, bootstyle="secondary")
        btn_back.pack(side=RIGHT, padx=5)

        # Configure grid weights for the main window
        self.win.grid_columnconfigure(0, weight=1)
        self.win.grid_rowconfigure(1, weight=1)
        self.win.grid_rowconfigure(2, weight=1)

        # Bind event after all widgets are created
        self.combo_elaborado.bind("<<ComboboxSelected>>", self.on_producto_seleccionado)

    def imprimir_o_guardar(self):
        if self.id_elaborado_seleccionado is None:
            Messagebox.showwarning("Acción Requerida", "Por favor, selecciona un producto a elaborar primero.", parent=self.win)
            return

        dialog = Messagebox.yesnocancel(
            message="¿Qué deseas hacer con el reporte de la receta?",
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
        # Si es "Cancel", no hacer nada

    def generar_pdf_reporte(self, imprimir=False):
        if self.id_elaborado_seleccionado is None:
            messagebox.showwarning("Generar PDF", "Por favor, selecciona un producto a elaborar primero.", parent=self.win)
            return

        nombre_producto = self.combo_elaborado.get()

        data_receta = []
        headers_receta = ["Ingrediente", "Cantidad", "Costo"]
        data_receta.append(headers_receta)
        for item_id in self.tree.get_children():
            item_values = self.tree.item(item_id, "values")
            data_receta.append(item_values[1:])

        data_extras = []
        headers_extras = ["Producto", "Cantidad", "Costo", "Costo Total", "Precio Sugerido"]
        data_extras.append(headers_extras)
        for item_id in self.tree_extras.get_children():
            item_values = self.tree_extras.item(item_id, "values")
            data_extras.append(item_values[1:])

        if len(data_receta) <= 1 and len(data_extras) <= 1:
            messagebox.showwarning("Generar PDF", "No hay datos en la receta ni en los extras para generar el reporte.", parent=self.win)
            return

        reports_dir = os.path.join(os.getcwd(), "reports")
        os.makedirs(reports_dir, exist_ok=True)

        pdf_filename = os.path.join(reports_dir, f"Reporte_Receta_{nombre_producto.replace(' ', '_')}.pdf")

        doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph(f"<b>Reporte de Receta: {nombre_producto}</b>", styles['h1']))
        story.append(Spacer(1, 0.2 * inch))

        if len(data_receta) > 1:
            story.append(Paragraph("<b>Ingredientes de la Receta Base:</b>", styles['h2']))
            story.append(Spacer(1, 0.1 * inch))
            table_receta = Table(data_receta)
            table_receta.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, -0), 12),
                ('TOPPADDING', (0, 0), (-1, -1), 0),     # Sin espacio superior en todas las filas
                ('LINEABOVE', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,-1), (-1,-1), 2, colors.black),
                ('FONTSIZE', (0, 0), (-1, -1), 8),

            ]))
            story.append(table_receta)
            story.append(Spacer(1, 0.2 * inch))

        if len(data_extras) > 1:
            story.append(Paragraph("<b>Ingredientes Extras / Sabores:</b>", styles['h2']))
            story.append(Spacer(1, 0.1 * inch))
            table_extras = Table(data_extras)
            table_extras.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('LINEABOVE', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,-1), (-1,-1), 2, colors.black),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
            ]))
            story.append(table_extras)
            story.append(Spacer(1, 0.2 * inch))

        story.append(Paragraph("<b>Resumen de Costos:</b>", styles['h2']))
        story.append(Spacer(1, 0.1 * inch))
        story.append(Paragraph(f"Costo Base: {self.lbl_costo_base.cget('text')}", styles['Normal']))
        story.append(Paragraph(f"Costo Extras: {self.lbl_costo_extras.cget('text')}", styles['Normal']))
        story.append(Paragraph(f"<b>Costo Total: {self.lbl_costo_total.cget('text')}</b>", styles['BodyText']))
        story.append(Spacer(1, 0.2 * inch))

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

    def cargar_productos_elaborar(self):
        productos = database.obtener_productos_elaborar()
        self.mapa_elaborados = {nombre: id_ for id_, nombre, _, _ in productos}
        self.combo_elaborado['values'] = list(self.mapa_elaborados.keys())

    def cargar_productos(self):
        productos = database.obtener_productos()
        self.mapa_productos = {nombre: id_ for id_, nombre, _, _, _ in productos}
        self.combo_producto['values'] = list(self.mapa_productos.keys())
        if hasattr(self, 'combo_extra_producto'):
            self.combo_extra_producto['values'] = list(self.mapa_productos.keys())

    def on_producto_seleccionado(self, event):
        nombre_prod = self.combo_elaborado.get()
        self.id_elaborado_seleccionado = self.mapa_elaborados.get(nombre_prod)
        self.refrescar_receta()
        if hasattr(self, 'entry_cantidad'):
            self.entry_cantidad.delete(0, END)
        if hasattr(self, 'combo_producto'):
            self.combo_producto.set("")
        if hasattr(self, 'entry_extra_cantidad'):
            self.entry_extra_cantidad.delete(0, END)
        if hasattr(self, 'combo_extra_producto'):
            self.combo_extra_producto.set("")

    def refrescar_receta(self):
        costo_base_actual = 0.0
        for row in self.tree.get_children():
            self.tree.delete(row)
        if self.id_elaborado_seleccionado:
            # Usamos la nueva función optimizada que trae toda la información en una sola consulta
            full_recipe = database.get_full_recipe_details(self.id_elaborado_seleccionado)
            for ing in full_recipe:
                # Desempaquetamos todos los datos que ahora vienen en la consulta
                id_receta, nombre_producto, cantidad_receta, id_producto, precio_producto, cantidad_peso_producto = ing
                
                # Aseguramos que la cantidad sea un número flotante
                cantidad_receta = float(cantidad_receta)

                # Calculamos el costo directamente, sin necesidad de más consultas a la base de datos
                costo = (precio_producto / cantidad_peso_producto) * cantidad_receta if cantidad_peso_producto else 0
                costo_base_actual += costo
                self.tree.insert("", END, values=(id_receta, nombre_producto, cantidad_receta, f"{costo:.2f}"))
        
        self.lbl_costo_base.config(text=f"{costo_base_actual:.2f}")
        self.refrescar_extras() # Esto actualizará el costo de extras y el total

    def refrescar_extras(self):
        costo_extras_actual = 0.0
        for row in self.tree_extras.get_children():
            self.tree_extras.delete(row)

        try:
            costo_base = float(self.lbl_costo_base.cget("text"))
        except (ValueError, TypeError):
            costo_base = 0.0
        
        ganancia_porcentaje = 0.0
        if self.id_elaborado_seleccionado:
            producto_elaborar = database.obtener_producto_elaborar_por_id(self.id_elaborado_seleccionado)
            if producto_elaborar:
                ganancia_porcentaje = producto_elaborar[3] or 0.0

            # Usamos la nueva función optimizada
            full_extras = database.get_full_extras_details(self.id_elaborado_seleccionado)
            for ex in full_extras:
                try:
                    # Desempaquetamos todos los datos de la consulta
                    id_extra, nombre_producto, cantidad_extra, id_producto, precio_producto, cantidad_peso_producto = ex
                    cantidad_extra = float(cantidad_extra)
                    
                    # Calculamos el costo directamente
                    costo_extra_fila = (precio_producto / cantidad_peso_producto) * cantidad_extra if cantidad_peso_producto else 0
                    costo_extras_actual += costo_extra_fila
                    
                    costo_total_con_extra = costo_base + costo_extra_fila
                    # Evitar división por cero si la ganancia es 100%
                    denominador = (100 - ganancia_porcentaje) / 100
                    precio_sugerido = costo_total_con_extra / denominador if denominador > 0 else float('inf')

                    self.tree_extras.insert("", END, values=(
                        id_extra, 
                        nombre_producto, 
                        f"{cantidad_extra:.2f}", 
                        f"{costo_extra_fila:.2f}",
                        f"{costo_total_con_extra:.2f}",
                        f"{precio_sugerido:.2f}"
                    ))
                except (IndexError, ValueError) as e:
                    print(f"Error procesando extra: {ex} - {e}")

        self.lbl_costo_extras.config(text=f"{costo_extras_actual:.2f}")
        
        costo_total_general = costo_base + costo_extras_actual
        self.lbl_costo_total.config(text=f"{costo_total_general:.2f}")

    def agregar_ingrediente(self):
        if self.id_elaborado_seleccionado is None:
            Messagebox.show_warning("Seleccione un producto a elaborar.", "Falta selección", parent=self.win)
            return

        nombre_producto = self.combo_producto.get()
        if not nombre_producto:
            Messagebox.show_warning("Seleccione un ingrediente.", "Falta selección", parent=self.win)
            return

        try:
            cantidad_receta = float(self.entry_cantidad.get())
        except ValueError:
            Messagebox.show_warning("La cantidad debe ser numérica.", "Valor inválido", parent=self.win)
            return

        id_producto = self.mapa_productos.get(nombre_producto)

        if database.ingrediente_existe(self.id_elaborado_seleccionado, id_producto):
            Messagebox.show_warning("Este ingrediente ya está en la receta.", "Ingrediente Duplicado", parent=self.win)
            return

        try:
            database.agregar_ingrediente(self.id_elaborado_seleccionado, id_producto, cantidad_receta)
            self.refrescar_receta()
            self.entry_cantidad.delete(0, END)
            self.combo_producto.set("")
        except Exception as e:
            Messagebox.show_error(f"No se pudo agregar: {e}", "Error", parent=self.win)

    def quitar_ingrediente(self):
        selected_item = self.tree.selection()
        if not selected_item:
            Messagebox.show_warning("Debe seleccionar un ingrediente de la lista para quitarlo.", "Selección Requerida", parent=self.win)
            return

        if Messagebox.okcancel("¿Quitar el ingrediente seleccionado de la receta?", "Confirmar", parent=self.win) == "OK":
            id_receta_ingrediente = self.tree.item(selected_item, "values")[0]
            try:
                database.eliminar_ingrediente(id_receta_ingrediente)
                self.refrescar_receta()
            except Exception as e:
                Messagebox.show_error(f"No se pudo quitar el ingrediente: {e}", "Error", parent=self.win)

    def modificar_cantidad_ingrediente(self):
        selected_item = self.tree.selection()
        if not selected_item:
            Messagebox.show_warning("Debe seleccionar un ingrediente de la lista para modificarlo.", "Selección Requerida", parent=self.win)
            return

        item_values = self.tree.item(selected_item, "values")
        id_receta = item_values[0]
        nombre_ingrediente = item_values[1]
        cantidad_actual = item_values[2]

        nueva_cantidad_str = simpledialog.askstring(
            title="Modificar Cantidad de Ingrediente",
            prompt=f"Cantidad actual para '{nombre_ingrediente}': {cantidad_actual}",
            parent=self.win
        )
        
        if nueva_cantidad_str:
            try:
                nueva_cantidad = float(nueva_cantidad_str)
                if nueva_cantidad > 0:
                    database.actualizar_cantidad_ingrediente(id_receta, nueva_cantidad)
                    self.refrescar_receta()
                else:
                    Messagebox.show_warning("La cantidad debe ser un número positivo.", "Valor Inválido", parent=self.win)
            except (ValueError, TypeError):
                Messagebox.show_warning("Por favor, ingrese un valor numérico válido.", "Valor Inválido", parent=self.win)

    def agregar_extra(self):
        if self.id_elaborado_seleccionado is None:
            Messagebox.show_warning("Primero seleccione un producto a elaborar.", "Selección Requerida", parent=self.win)
            return
        nombre_producto = self.combo_extra_producto.get()
        if not nombre_producto:
            Messagebox.show_warning("Debe seleccionar un producto para el extra.", "Selección Requerida", parent=self.win)
            return
        try:
            cantidad = float(self.entry_extra_cantidad.get())
        except ValueError:
            Messagebox.show_warning("La cantidad debe ser un número.", "Valor Inválido", parent=self.win)
            return
        id_producto = self.mapa_productos.get(nombre_producto)

        if database.extra_existe(self.id_elaborado_seleccionado, id_producto):
            Messagebox.show_warning("Este extra ya está en la receta.", "Extra Duplicado", parent=self.win)
            return

        try:
            database.agregar_extra(self.id_elaborado_seleccionado, id_producto, cantidad)
            self.refrescar_extras()
            self.entry_extra_cantidad.delete(0, 'end')
            self.combo_extra_producto.set('')
            Messagebox.show_info("Extra añadido correctamente.", "Éxito", parent=self.win)
        except Exception as e:
            Messagebox.show_error(f"No se pudo añadir el extra: {e}", "Error", parent=self.win)

    def quitar_extra(self):
        selected_item = self.tree_extras.selection()
        if not selected_item:
            Messagebox.show_warning("Seleccione un extra para quitar.", "Selección Requerida", parent=self.win)
            return
        if Messagebox.okcancel("¿Quitar el extra seleccionado?", "Confirmar", parent=self.win) == "OK":
            id_extra = self.tree_extras.item(selected_item, "values")[0]
            try:
                database.eliminar_extra(id_extra)
                self.refrescar_extras()
                Messagebox.show_info("Extra eliminado.", "Éxito", parent=self.win)
            except Exception as e:
                Messagebox.show_error(f"No se pudo quitar el extra: {e}", "Error", parent=self.win)

    def modificar_cantidad_extra(self):
        selected_item = self.tree_extras.selection()
        if not selected_item:
            Messagebox.show_warning("Debe seleccionar un extra de la lista para modificarlo.", "Selección Requerida", parent=self.win)
            return

        item_values = self.tree_extras.item(selected_item, "values")
        id_extra = item_values[0]
        nombre_extra = item_values[1]
        cantidad_actual = item_values[2]

        nueva_cantidad_str = simpledialog.askstring(
            title="Modificar Cantidad de Extra",
            prompt=f"Cantidad actual para '{nombre_extra}': {cantidad_actual}",
            parent=self.win
        )

        if nueva_cantidad_str:
            try:
                nueva_cantidad = float(nueva_cantidad_str)
                if nueva_cantidad > 0:
                    database.actualizar_cantidad_extra(id_extra, nueva_cantidad)
                    self.refrescar_receta() # Refrescar todo para que los totales se actualicen
                else:
                    Messagebox.show_warning("La cantidad debe ser un número positivo.", "Valor Inválido", parent=self.win)
            except (ValueError, TypeError):
                Messagebox.show_warning("Por favor, ingrese un valor numérico válido.", "Valor Inválido", parent=self.win)

    def abrir_dialogo_clonar(self):
        self.cargar_productos_elaborar()

        dialog = ttk.Toplevel(self.win)
        dialog.title("Clonar / Ver Receta")
        dialog.geometry("500x240")
        dialog.grid_columnconfigure(0, weight=1)

        frame_destino = ttk.Labelframe(dialog, text="Seleccionar Producto DESTINO", padding=(10, 10))
        frame_destino.grid(row=0, column=0, pady=10, padx=10, sticky="ew")
        ttk.Label(frame_destino, text="Destino:").pack(side=LEFT)
        combo_destino = ttk.Combobox(frame_destino, state="readonly", width=40)
        combo_destino.pack(side=LEFT, padx=8, fill=X, expand=True)
        combo_destino['values'] = list(self.mapa_elaborados.keys())
        if self.combo_elaborado.get():
            combo_destino.set(self.combo_elaborado.get())

        frame_origen = ttk.Labelframe(dialog, text="Opcional: Clonar desde ORIGEN", padding=(10, 10))
        frame_origen.grid(row=1, column=0, pady=5, padx=10, sticky="ew")
        ttk.Label(frame_origen, text="Origen:").pack(side=LEFT)
        combo_origen = ttk.Combobox(frame_origen, state="readonly", width=40)
        combo_origen.pack(side=LEFT, padx=8, fill=X, expand=True)

        def refrescar_origen(event=None):
            nombre_destino = combo_destino.get()
            id_dest = self.mapa_elaborados.get(nombre_destino)
            opciones = [k for k, v in self.mapa_elaborados.items() if v != id_dest]
            combo_origen['values'] = opciones
            if combo_origen.get() and combo_origen.get() not in opciones:
                combo_origen.set("")

        combo_destino.bind("<<ComboboxSelected>>", refrescar_origen)
        refrescar_origen()

        btns = ttk.Frame(dialog)
        btns.grid(row=2, column=0, pady=10, sticky="ew")
        btns.grid_columnconfigure(0, weight=1)
        btns.grid_columnconfigure(1, weight=1)

        def ver_receta_destino():
            nombre_destino = combo_destino.get()
            if not nombre_destino:
                Messagebox.show_warning("Seleccione un producto DESTINO para ver su receta.", "Selección Requerida", parent=dialog)
                return
            self.combo_elaborado.set(nombre_destino)
            self.on_producto_seleccionado(None)
            dialog.destroy()

        def clonar_y_ver():
            nombre_destino = combo_destino.get()
            nombre_origen = combo_origen.get()
            if not nombre_destino or not nombre_origen:
                Messagebox.show_warning("Debe seleccionar un producto ORIGEN y uno DESTINO.", "Selección Requerida", parent=dialog)
                return

            id_destino = self.mapa_elaborados.get(nombre_destino)
            id_origen = self.mapa_elaborados.get(nombre_origen)
            try:
                database.clonar_receta(id_origen, id_destino)
                Messagebox.show_info(f"Receta de '{nombre_origen}' clonada al producto '{nombre_destino}'.", "Éxito", parent=self.win)
                self.combo_elaborado.set(nombre_destino)
                self.on_producto_seleccionado(None)
                dialog.destroy()
            except Exception as e:
                Messagebox.show_error(f"No se pudo clonar la receta: {e}", "Error", parent=dialog)

        ttk.Button(btns, text="Ver receta", command=ver_receta_destino, bootstyle="info").grid(row=0, column=0, padx=6, sticky="w")
        ttk.Button(btns, text="Clonar y ver", command=clonar_y_ver, bootstyle="success").grid(row=0, column=1, padx=6, sticky="e")

def abrir_ventana_receta(parent):
    if not hasattr(parent, "ventana_receta") or not parent.ventana_receta.win.winfo_exists():
        parent.ventana_receta = VentanaReceta(parent)
    else:
        parent.ventana_receta.win.deiconify()
        parent.ventana_receta.win.lift()
        parent.ventana_receta.win.focus_force()
