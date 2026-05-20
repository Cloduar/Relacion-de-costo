import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import database
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import os
from tkinter import messagebox
from ttkbootstrap.dialogs import Messagebox

class VentanaRelacionCosto:
    def __init__(self, parent):
        self.win = ttk.Toplevel(parent)
        self.win.title("Relación Costo-Ganancia")
        try:
            self.win.state('zoomed')
        except Exception:
            self.win.geometry("1200x800")

        self.mapa_elaborados = {}
        self.id_elaborado_seleccionado = None

        # --- Frame superior para selección y acción ---
        top_frame = ttk.Frame(self.win, padding=(10, 10))
        top_frame.pack(fill=X, side=TOP)

        sel_frame = ttk.Labelframe(top_frame, text="Seleccionar Producto a Elaborar", padding=(20, 10))
        sel_frame.pack(side=LEFT, pady=10, padx=10, fill=X, expand=True)
        
        ttk.Label(sel_frame, text="Producto:").pack(side=LEFT, padx=5)
        self.combo_elaborado = ttk.Combobox(sel_frame, state="readonly", width=50)
        self.combo_elaborado.pack(side=LEFT, expand=True, fill=X, padx=5)
        
        action_frame = ttk.Frame(top_frame)
        action_frame.pack(side=RIGHT, pady=10, padx=10)

        btn_imprimir_guardar = ttk.Button(action_frame, text="Imprimir / Guardar PDF", command=self.imprimir_o_guardar, bootstyle="primary")
        btn_imprimir_guardar.pack(side=LEFT, padx=(0, 5))
        
        btn_back = ttk.Button(action_frame, text="Regresar", command=self.win.destroy, bootstyle="secondary")
        btn_back.pack(side=LEFT)

        self.cargar_productos_elaborar()
        self.combo_elaborado.bind("<<ComboboxSelected>>", self.on_producto_seleccionado)

        # --- Contenedor principal para las tablas ---
        main_container = ttk.Frame(self.win)
        main_container.pack(fill=BOTH, expand=True, padx=10, pady=10)
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)

        # --- Receta Base ---
        receta_frame = ttk.Labelframe(main_container, text="Ingredientes de la Receta Base", padding=(10, 5))
        receta_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 5))
        receta_frame.grid_rowconfigure(0, weight=1)
        receta_frame.grid_columnconfigure(0, weight=1)
        
        coldata_receta = [
            {"text": "ID", "stretch": False, "width": 0},
            {"text": "Ingrediente", "stretch": True},
            {"text": "Cantidad", "stretch": False, "width": 100, "anchor": E},
            {"text": "Costo", "stretch": False, "width": 100, "anchor": CENTER}
        ]
        self.tree_receta = ttk.Treeview(receta_frame, columns=[c['text'] for c in coldata_receta], show="headings", bootstyle="primary")
        for col in coldata_receta:
            self.tree_receta.heading(col['text'], text=col['text'], anchor=col.get('anchor', W))
            self.tree_receta.column(col['text'], width=col.get('width', 100), stretch=col.get('stretch', False), anchor=col.get('anchor', W))
        self.tree_receta.pack(fill=BOTH, expand=True)

        # --- Extras ---
        extras_frame = ttk.Labelframe(main_container, text="Contornos / Sabores Adicionales", padding=(10, 5))
        extras_frame.grid(row=1, column=0, sticky="nsew", pady=(5, 0))
        extras_frame.grid_rowconfigure(0, weight=1)
        extras_frame.grid_columnconfigure(0, weight=1)

        coldata_extras = [
            {"text": "ID", "stretch": False, "width": 0},
            {"text": "Producto", "stretch": True},
            {"text": "Cantidad", "stretch": False, "width": 100, "anchor": E},
            {"text": "Costo Adicional", "stretch": False, "width": 120, "anchor": CENTER},
            {"text": "Costo Total (Base+Extra)", "stretch": False, "width": 180, "anchor": CENTER},
            {"text": "Precio Venta Sugerido", "stretch": False, "width": 180, "anchor": CENTER}
        ]
        self.tree_extras = ttk.Treeview(extras_frame, columns=[c['text'] for c in coldata_extras], show="headings", bootstyle="info")
        for col in coldata_extras:
            self.tree_extras.heading(col['text'], text=col['text'], anchor=col.get('anchor', W))
            self.tree_extras.column(col['text'], width=col.get('width', 100), stretch=col.get('stretch', False), anchor=col.get('anchor', W))
        self.tree_extras.pack(fill=BOTH, expand=True)

        # --- Costos y Precios ---
        costos_frame = ttk.Labelframe(self.win, text="Resumen de Costos y Precios", padding=(20, 10))
        costos_frame.pack(pady=10, padx=10, fill=X)

        ttk.Label(costos_frame, text="Costo Receta Base:", font="-weight bold").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.lbl_costo_receta = ttk.Label(costos_frame, text="0.00", font="-weight bold")
        self.lbl_costo_receta.grid(row=0, column=1, sticky="w", padx=5, pady=2)

        ttk.Label(costos_frame, text="Costo Extras:", font="-weight bold").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.lbl_costo_extras = ttk.Label(costos_frame, text="0.00", font="-weight bold")
        self.lbl_costo_extras.grid(row=1, column=1, sticky="w", padx=5, pady=2)

        ttk.Label(costos_frame, text="Costo Total General:", font="-size 12 -weight bold").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.lbl_costo_total = ttk.Label(costos_frame, text="0.00", font="-size 12 -weight bold")
        self.lbl_costo_total.grid(row=2, column=1, sticky="w", padx=5, pady=2)

        ttk.Label(costos_frame, text="Margen de Ganancia Aplicado:", font="-weight bold").grid(row=0, column=2, sticky="w", padx=20, pady=2)
        self.lbl_margen_ganancia = ttk.Label(costos_frame, text="0.00 %", font="-weight bold")
        self.lbl_margen_ganancia.grid(row=0, column=3, sticky="w", padx=5, pady=2)

        ttk.Label(costos_frame, text="Precio Venta (Base):", font="-size 12 -weight bold").grid(row=1, column=2, sticky="w", padx=20, pady=2)
        self.lbl_precio_sugerido = ttk.Label(costos_frame, text="0.00", font="-size 12 -weight bold")
        self.lbl_precio_sugerido.grid(row=1, column=3, sticky="w", padx=5, pady=2)

    def cargar_productos_elaborar(self):
        productos = database.obtener_productos_elaborar()
        self.mapa_elaborados = {nombre: id_ for id_, nombre, _, _ in productos}
        self.combo_elaborado['values'] = list(self.mapa_elaborados.keys())

    def on_producto_seleccionado(self, event):
        nombre_prod = self.combo_elaborado.get()
        self.id_elaborado_seleccionado = self.mapa_elaborados.get(nombre_prod)
        self.actualizar_vista()

    def actualizar_vista(self):
        # Limpiar vistas
        for i in self.tree_receta.get_children():
            self.tree_receta.delete(i)
        for i in self.tree_extras.get_children():
            self.tree_extras.delete(i)

        if self.id_elaborado_seleccionado is None:
            return

        # --- Cargar y mostrar datos de la receta base ---
        costo_base_actual = 0.0
        full_recipe = database.get_full_recipe_details(self.id_elaborado_seleccionado)
        for ing in full_recipe:
            id_receta, nombre_producto, cantidad_receta, id_producto, precio_producto, cantidad_peso_producto = ing
            cantidad_receta = float(cantidad_receta)
            costo = (precio_producto / cantidad_peso_producto) * cantidad_receta if cantidad_peso_producto else 0
            costo_base_actual += costo
            self.tree_receta.insert("", END, values=(id_receta, nombre_producto, f"{cantidad_receta:.2f}", f"{costo:.2f}"))
        
        self.lbl_costo_receta.config(text=f"{costo_base_actual:.2f}")

        # --- Cargar y mostrar datos de los extras ---
        costo_extras_actual = 0.0
        ganancia_porcentaje = 0.0
        producto_elaborar = database.obtener_producto_elaborar_por_id(self.id_elaborado_seleccionado)
        if producto_elaborar:
            ganancia_porcentaje = producto_elaborar[3] or 0.0
        
        self.lbl_margen_ganancia.config(text=f"{ganancia_porcentaje:.2f} %")

        full_extras = database.get_full_extras_details(self.id_elaborado_seleccionado)
        for ex in full_extras:
            id_extra, nombre_producto, cantidad_extra, id_producto, precio_producto, cantidad_peso_producto = ex
            cantidad_extra = float(cantidad_extra)
            
            costo_extra_fila = (precio_producto / cantidad_peso_producto) * cantidad_extra if cantidad_peso_producto else 0
            costo_extras_actual += costo_extra_fila
            
            costo_total_con_extra = costo_base_actual + costo_extra_fila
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

        self.lbl_costo_extras.config(text=f"{costo_extras_actual:.2f}")
        
        # --- Actualizar totales ---
        costo_total_general = costo_base_actual + costo_extras_actual
        self.lbl_costo_total.config(text=f"{costo_total_general:.2f}")

        denominador_base = (100 - ganancia_porcentaje) / 100
        precio_sugerido_base = costo_base_actual / denominador_base if denominador_base > 0 else float('inf')
        self.lbl_precio_sugerido.config(text=f"{precio_sugerido_base:.2f}")

    def imprimir_o_guardar(self):
        if self.id_elaborado_seleccionado is None:
            Messagebox.showwarning("Acción Requerida", "Por favor, selecciona un producto a elaborar primero.", parent=self.win)
            return

        dialog = Messagebox.yesnocancel(
            message="¿Qué deseas hacer con el reporte de costos?",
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
        nombre_producto = self.combo_elaborado.get()

        # Datos de la tabla de receta base
        headers_receta = [self.tree_receta.heading(c)['text'] for c in self.tree_receta['columns'] if self.tree_receta.heading(c)['text'] != 'ID']
        data_receta = [headers_receta]
        for item_id in self.tree_receta.get_children():
            item_values = self.tree_receta.item(item_id, "values")
            data_receta.append(list(item_values)[1:])

        # Datos de la tabla de extras
        headers_extras = [self.tree_extras.heading(c)['text'] for c in self.tree_extras['columns'] if self.tree_extras.heading(c)['text'] != 'ID']
        data_extras = [headers_extras]
        for item_id in self.tree_extras.get_children():
            item_values = self.tree_extras.item(item_id, "values")
            data_extras.append(list(item_values)[1:])

        if len(data_receta) <= 1 and len(data_extras) <= 1:
            messagebox.showwarning("Generar PDF", "No hay datos para generar el reporte.", parent=self.win)
            return

        reports_dir = os.path.join(os.getcwd(), "reports")
        os.makedirs(reports_dir, exist_ok=True)
        pdf_filename = os.path.join(reports_dir, f"Reporte_Costo_{nombre_producto.replace(' ', '_')}.pdf")

        doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph(f"<b>Reporte de Costos: {nombre_producto}</b>", styles['h1']))
        story.append(Spacer(1, 0.2 * inch))

        # Tabla de Receta Base
        if len(data_receta) > 1:
            story.append(Paragraph("<b>Detalle de Receta Base:</b>", styles['h2']))
            table_receta = Table(data_receta)
            style = TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('LINEABOVE', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,-1), (-1,-1), 2, colors.black),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
            ])
            table_receta.setStyle(style)
            story.append(table_receta)
            story.append(Spacer(1, 0.2 * inch))

        # Tabla de Extras
        if len(data_extras) > 1:
            story.append(Paragraph("<b>Detalle de Contornos / Sabores Adicionales:</b>", styles['h2']))
            table_extras = Table(data_extras)
            style = TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('LINEABOVE', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,0), (-1,0), 2, colors.black),
                ('LINEBELOW', (0,-1), (-1,-1), 2, colors.black),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
            ])
            table_extras.setStyle(style)
            story.append(table_extras)

        # Resumen de costos (al final)
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph("<b>Resumen General:</b>", styles['h2']))
        story.append(Paragraph(f"Costo Receta Base: {self.lbl_costo_receta.cget('text')}", styles['Normal']))
        story.append(Paragraph(f"Costo Total Extras: {self.lbl_costo_extras.cget('text')}", styles['Normal']))
        story.append(Paragraph(f"<b>Costo Total General: {self.lbl_costo_total.cget('text')}</b>", styles['BodyText']))
        story.append(Paragraph(f"Margen de Ganancia: {self.lbl_margen_ganancia.cget('text')}", styles['Normal']))
        story.append(Paragraph(f"<b>Precio de Venta Sugerido (Base): {self.lbl_precio_sugerido.cget('text')}</b>", styles['BodyText']))

        try:
            doc.build(story)
            if imprimir:
                if os.name == 'nt':
                    os.startfile(pdf_filename, "print")
                    messagebox.showinfo("Imprimir Reporte", "El reporte se ha enviado a la impresora.", parent=self.win)
                else:
                    messagebox.showwarning("Imprimir no Soportado", "La impresión directa solo está soportada en Windows.", parent=self.win)
            else:
                messagebox.showinfo("Guardar PDF", f"""Reporte PDF guardado exitosamente en:
{pdf_filename}""", parent=self.win)
                if os.name == 'nt':
                    os.startfile(pdf_filename)
        except Exception as e:
            messagebox.showerror("Error al generar reporte", f"Ocurrió un error: {e}", parent=self.win)

def abrir_ventana_relacion_costo(parent):
    if not hasattr(parent, "ventana_relacion_costo") or not parent.ventana_relacion_costo.win.winfo_exists():
        parent.ventana_relacion_costo = VentanaRelacionCosto(parent)
    else:
        parent.ventana_relacion_costo.win.deiconify()
        parent.ventana_relacion_costo.win.lift()
        parent.ventana_relacion_costo.win.focus_force()