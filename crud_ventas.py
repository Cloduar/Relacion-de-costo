import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import database
from datetime import date, datetime
from ttkbootstrap.dialogs import Messagebox

# Constante para la opción sin extra
SIN_EXTRA = "--- Sin Extra ---"

class VentanaVentas:
    def __init__(self, parent):
        self.parent = parent
        self.win = ttk.Toplevel(parent)
        self.win.title("Registro de Ventas (POS)")
        try:
            self.win.state('zoomed')
        except Exception:
            self.win.geometry("1366x768")

        self.mapa_elaborados = {}
        self.mapa_extras_disponibles = {}
        self.carrito = []

        main_frame = ttk.Frame(self.win)
        main_frame.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        main_frame.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=4)
        main_frame.columnconfigure(1, weight=5)

        left_panel = ttk.Frame(main_frame, padding=10)
        left_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 5))

        right_panel = ttk.Frame(main_frame, padding=10)
        right_panel.grid(row=0, column=1, sticky='nsew', padx=(5, 0))

        self.setup_left_panel(left_panel)
        self.setup_right_panel(right_panel)

        self.cargar_productos_elaborar()

    def setup_left_panel(self, parent):
        parent.columnconfigure(0, weight=1)

        fecha_frame = ttk.Labelframe(parent, text="Fecha de Venta", padding=10)
        fecha_frame.grid(row=0, column=0, sticky='new', pady=(0, 10))
        fecha_frame.columnconfigure(0, weight=1)
        self.entry_fecha = ttk.DateEntry(fecha_frame, bootstyle="primary", dateformat="%d-%m-%Y")
        self.entry_fecha.grid(row=0, column=0, sticky='ew')

        prod_frame = ttk.Labelframe(parent, text="1. Seleccionar Producto", padding=10)
        prod_frame.grid(row=1, column=0, sticky='new', pady=(0, 10))
        prod_frame.columnconfigure(1, weight=1)
        ttk.Label(prod_frame, text="Producto:").grid(row=0, column=0, padx=5, pady=5)
        self.combo_elaborado = ttk.Combobox(prod_frame, state="readonly")
        self.combo_elaborado.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        self.combo_elaborado.bind("<<ComboboxSelected>>", self.on_producto_seleccionado)

        extras_frame = ttk.Labelframe(parent, text="2. Seleccionar Extra (Opcional)", padding=10)
        extras_frame.grid(row=2, column=0, sticky='new', pady=(0, 10))
        extras_frame.columnconfigure(1, weight=1)
        ttk.Label(extras_frame, text="Extra:").grid(row=0, column=0, padx=5, pady=5)
        self.combo_extra = ttk.Combobox(extras_frame, state="readonly")
        self.combo_extra.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        action_frame = ttk.Labelframe(parent, text="3. Cantidad y Precio", padding=10)
        action_frame.grid(row=3, column=0, sticky='new', pady=(0, 10))
        action_frame.columnconfigure(1, weight=1)
        ttk.Label(action_frame, text="Cantidad:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_cantidad = ttk.Entry(action_frame, width=10)
        self.entry_cantidad.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        self.entry_cantidad.insert(0, "1")
        ttk.Label(action_frame, text="Precio Venta (Bs.):").grid(row=1, column=0, padx=5, pady=5)
        self.entry_precio_venta = ttk.Entry(action_frame, width=15)
        self.entry_precio_venta.grid(row=1, column=1, padx=5, pady=5, sticky='w')

        add_btn_frame = ttk.Frame(parent)
        add_btn_frame.grid(row=4, column=0, sticky='ew', pady=10)
        self.btn_add_carrito = ttk.Button(add_btn_frame, text="Añadir a la Venta >>", command=self.anadir_al_carrito, bootstyle="success")
        self.btn_add_carrito.pack(fill=X, expand=YES, ipady=10)

    def setup_right_panel(self, parent):
        parent.rowconfigure(0, weight=1)
        parent.columnconfigure(0, weight=1)
        cart_frame = ttk.Labelframe(parent, text="Venta Actual", padding=10)
        cart_frame.grid(row=0, column=0, sticky='nsew')
        cart_frame.rowconfigure(0, weight=1)
        cart_frame.columnconfigure(0, weight=1)
        coldata = ["Producto Vendido", "Cant.", "Costo Unit.", "Venta Unit.", "Subtotal", "Ganancia"]
        self.tree_carrito = ttk.Treeview(cart_frame, columns=coldata, show="headings", bootstyle="primary")
        for col in coldata:
            self.tree_carrito.heading(col, text=col)
        self.tree_carrito.column("Producto Vendido", width=250)
        self.tree_carrito.column("Cant.", width=50, anchor=E)
        self.tree_carrito.column("Costo Unit.", width=100, anchor=E)
        self.tree_carrito.column("Venta Unit.", width=100, anchor=E)
        self.tree_carrito.column("Subtotal", width=100, anchor=E)
        self.tree_carrito.column("Ganancia", width=100, anchor=E)
        self.tree_carrito.grid(row=0, column=0, sticky='nsew')
        
        summary_payment_frame = ttk.Frame(parent)
        summary_payment_frame.grid(row=1, column=0, sticky='ew', pady=(10,0))
        summary_payment_frame.columnconfigure(1, weight=1)

        summary_frame = ttk.Labelframe(summary_payment_frame, text="Totales", padding=10)
        summary_frame.pack(side=LEFT, fill=X, expand=True, padx=(0,5))
        summary_frame.columnconfigure(1, weight=1)

        ttk.Label(summary_frame, text="Total Productos:", font="-size 12").grid(row=0, column=0, sticky='w')
        self.lbl_total_cantidad = ttk.Label(summary_frame, text="0", font="-size 12", anchor=E)
        self.lbl_total_cantidad.grid(row=0, column=1, sticky='ew', padx=5)

        ttk.Label(summary_frame, text="Ganancia Total:", font="-size 12").grid(row=1, column=0, sticky='w')
        self.lbl_total_ganancia = ttk.Label(summary_frame, text="0.00 Bs.", font="-size 12", anchor=E, bootstyle="success")
        self.lbl_total_ganancia.grid(row=1, column=1, sticky='ew', padx=5)

        ttk.Label(summary_frame, text="TOTAL VENTA:", font="-weight bold -size 16").grid(row=2, column=0, sticky='w', pady=(10,0))
        self.lbl_total_venta = ttk.Label(summary_frame, text="0.00 Bs.", font="-weight bold -size 16", anchor=E)
        self.lbl_total_venta.grid(row=2, column=1, sticky='ew', padx=5, pady=(10,0))

        pago_frame = ttk.Labelframe(summary_payment_frame, text="Forma de Pago", padding=10)
        pago_frame.pack(side=RIGHT, fill=X, expand=True, padx=(5,0))
        pago_frame.columnconfigure(1, weight=1)

        ttk.Label(pago_frame, text="Efectivo (Bs.):").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.efectivo_entry = ttk.Entry(pago_frame)
        self.efectivo_entry.grid(row=0, column=1, sticky='ew', padx=5, pady=2)
        self.efectivo_entry.insert(0, "0.0")
        self.efectivo_entry.bind("<KeyRelease>", self.actualizar_total_pagado)

        ttk.Label(pago_frame, text="Punto de Venta (Bs.):").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.punto_entry = ttk.Entry(pago_frame)
        self.punto_entry.grid(row=1, column=1, sticky='ew', padx=5, pady=2)
        self.punto_entry.insert(0, "0.0")
        self.punto_entry.bind("<KeyRelease>", self.actualizar_total_pagado)

        ttk.Label(pago_frame, text="Pago Móvil (Bs.):").grid(row=2, column=0, sticky='w', padx=5, pady=2)
        self.movil_entry = ttk.Entry(pago_frame)
        self.movil_entry.grid(row=2, column=1, sticky='ew', padx=5, pady=2)
        self.movil_entry.insert(0, "0.0")
        self.movil_entry.bind("<KeyRelease>", self.actualizar_total_pagado)

        ttk.Label(pago_frame, text="Total Pagado (Bs.):", font="-weight bold").grid(row=3, column=0, sticky='w', padx=5, pady=(8,2))
        self.lbl_total_pagado = ttk.Label(pago_frame, text="0.00 Bs.", font="-weight bold", bootstyle="info")
        self.lbl_total_pagado.grid(row=3, column=1, sticky='ew', padx=5, pady=(8,2))

        action_buttons_frame = ttk.Frame(parent)
        action_buttons_frame.grid(row=2, column=0, sticky='ew', pady=10)
        action_buttons_frame.columnconfigure(0, weight=1)
        action_buttons_frame.columnconfigure(1, weight=1)
        self.btn_del_item = ttk.Button(action_buttons_frame, text="Quitar Item", command=self.quitar_del_carrito, bootstyle="warning")
        self.btn_del_item.grid(row=0, column=0, sticky='ew', padx=(0,5))
        self.btn_clear_cart = ttk.Button(action_buttons_frame, text="Cancelar Venta", command=self.limpiar_carrito, bootstyle="danger")
        self.btn_clear_cart.grid(row=0, column=1, sticky='ew', padx=(5,0))
        
        self.btn_finish = ttk.Button(parent, text="Finalizar Registro de Venta", command=self.finalizar_venta, bootstyle="success", padding=15)
        self.btn_finish.grid(row=3, column=0, sticky='ew', pady=10)

    def cargar_productos_elaborar(self):
        productos = database.obtener_productos_elaborar()
        self.mapa_elaborados = {p[1]: {'id': p[0], 'costo_base': database.calcular_costo_receta(p[0])[0]} for p in productos}
        self.combo_elaborado['values'] = list(self.mapa_elaborados.keys())

    def on_producto_seleccionado(self, event=None):
        nombre_prod_base = self.combo_elaborado.get()
        if not nombre_prod_base: return
        id_elaborado = self.mapa_elaborados[nombre_prod_base]['id']
        self.mapa_extras_disponibles = {}
        extras_db = database.obtener_detalle_extras(id_elaborado)
        for nombre, precio, cant_peso, cant_receta in extras_db:
            costo_extra = (precio / cant_peso) * cant_receta if cant_peso > 0 else 0
            self.mapa_extras_disponibles[nombre] = {'costo': costo_extra}
        lista_extras = [SIN_EXTRA] + list(self.mapa_extras_disponibles.keys())
        self.combo_extra['values'] = lista_extras
        self.combo_extra.set(SIN_EXTRA)

    def anadir_al_carrito(self):
        nombre_prod_base = self.combo_elaborado.get()
        if not nombre_prod_base:
            Messagebox.show_warning("Seleccione un producto principal.", "Error", parent=self.win)
            return
        try:
            cantidad = int(self.entry_cantidad.get())
            precio_venta_unitario = float(self.entry_precio_venta.get())
            if cantidad <= 0 or precio_venta_unitario < 0:
                raise ValueError()
        except (ValueError, TypeError):
            Messagebox.show_warning("Cantidad y Precio de Venta deben ser números válidos (cantidad > 0).", "Error", parent=self.win)
            return

        costo_base = self.mapa_elaborados[nombre_prod_base]['costo_base']
        costo_total_unitario = costo_base
        producto_vendido_str = nombre_prod_base

        nombre_extra = self.combo_extra.get()
        if nombre_extra and nombre_extra != SIN_EXTRA:
            costo_extra_seleccionado = self.mapa_extras_disponibles[nombre_extra]['costo']
            costo_total_unitario += costo_extra_seleccionado
            producto_vendido_str += f" + {nombre_extra}"

        for item in self.carrito:
            if item['producto_str'] == producto_vendido_str:
                item['cantidad'] += cantidad
                item['venta_unitario'] = precio_venta_unitario
                item['subtotal'] = item['cantidad'] * item['venta_unitario']
                ganancia_unitaria = item['venta_unitario'] - item['costo_unitario']
                item['ganancia'] = ganancia_unitaria * item['cantidad']
                
                new_values = (
                    item['producto_str'], item['cantidad'], item['costo_unitario'],
                    item['venta_unitario'], round(item['subtotal'], 2), round(item['ganancia'], 2)
                )
                self.tree_carrito.item(item['tree_id'], values=new_values)
                self.actualizar_totales_carrito()
                self.limpiar_campos_seleccion()
                return

        subtotal = cantidad * precio_venta_unitario
        ganancia_unitaria = precio_venta_unitario - costo_total_unitario
        ganancia_item = ganancia_unitaria * cantidad

        item_carrito = {
            'producto_str': producto_vendido_str, 'cantidad': cantidad,
            'costo_unitario': round(costo_total_unitario, 2), 'venta_unitario': precio_venta_unitario,
            'subtotal': round(subtotal, 2), 'ganancia': round(ganancia_item, 2)
        }
        
        tree_values = (item_carrito['producto_str'], item_carrito['cantidad'], item_carrito['costo_unitario'],
                       item_carrito['venta_unitario'], item_carrito['subtotal'], item_carrito['ganancia'])
        item_id = self.tree_carrito.insert('', END, values=tree_values)
        item_carrito['tree_id'] = item_id
        self.carrito.append(item_carrito)

        self.actualizar_totales_carrito()
        self.limpiar_campos_seleccion()

    def quitar_del_carrito(self):
        selected_items = self.tree_carrito.selection()
        if not selected_items:
            Messagebox.show_warning("Seleccione un item de la venta para quitarlo.", "Error", parent=self.win)
            return
        
        items_to_remove = [item for item_id in selected_items for item in self.carrito if item.get('tree_id') == item_id]
        for item in items_to_remove:
            self.carrito.remove(item)
            
        for item_id in selected_items:
            self.tree_carrito.delete(item_id)
            
        self.actualizar_totales_carrito()

    def limpiar_carrito(self):
        if not self.carrito or Messagebox.okcancel("¿Está seguro de que desea cancelar la venta actual y limpiar la lista?", "Confirmar", parent=self.win) == "OK":
            self.carrito = []
            for i in self.tree_carrito.get_children():
                self.tree_carrito.delete(i)
            self.actualizar_totales_carrito()
            self.efectivo_entry.delete(0, END); self.efectivo_entry.insert(0, "0.0")
            self.punto_entry.delete(0, END); self.punto_entry.insert(0, "0.0")
            self.movil_entry.delete(0, END); self.movil_entry.insert(0, "0.0")
            self.actualizar_total_pagado()

    def actualizar_totales_carrito(self):
        total_venta = sum(item['subtotal'] for item in self.carrito)
        total_ganancia = sum(item['ganancia'] for item in self.carrito)
        total_cantidad = sum(item['cantidad'] for item in self.carrito)
        self.lbl_total_venta.config(text=f"{total_venta:.2f} Bs.")
        self.lbl_total_ganancia.config(text=f"{total_ganancia:.2f} Bs.")
        self.lbl_total_cantidad.config(text=f"{total_cantidad}")
        self.actualizar_total_pagado()

    def limpiar_campos_seleccion(self):
        self.combo_elaborado.set('')
        self.combo_extra.set('')
        self.combo_extra['values'] = []
        self.entry_cantidad.delete(0, END)
        self.entry_cantidad.insert(0, "1")
        self.entry_precio_venta.delete(0, END)

    def actualizar_total_pagado(self, event=None):
        try:
            efectivo = float(self.efectivo_entry.get() or "0")
            punto = float(self.punto_entry.get() or "0")
            movil = float(self.movil_entry.get() or "0")
            total_pagado = efectivo + punto + movil
            self.lbl_total_pagado.config(text=f"{total_pagado:.2f} Bs.")
        except (ValueError, TypeError):
            self.lbl_total_pagado.config(text="Error")

    def finalizar_venta(self):
        if not self.carrito:
            Messagebox.show_warning("No hay productos en la venta actual.", "Venta Vacía", parent=self.win)
            return
        
        total_a_pagar = sum(item['subtotal'] for item in self.carrito)
        
        try:
            efectivo = float(self.efectivo_entry.get() or "0")
            punto = float(self.punto_entry.get() or "0")
            movil = float(self.movil_entry.get() or "0")
        except ValueError:
            Messagebox.show_warning("Todos los montos de pago deben ser números válidos.", "Error de Formato", parent=self.win)
            return

        total_pagado = efectivo + punto + movil
        if abs(total_pagado - total_a_pagar) > 0.01:
            Messagebox.show_warning(f"El monto pagado ({total_pagado:.2f} Bs.) no coincide con el total de la venta ({total_a_pagar:.2f} Bs.).", "Error en Monto", parent=self.win)
            return

        try:
            fecha_ui = self.entry_fecha.entry.get()
            fecha_db = datetime.strptime(fecha_ui, '%d-%m-%Y').strftime('%Y-%m-%d')
        except ValueError:
            Messagebox.show_warning("La fecha de venta no es válida.", "Error de Fecha", parent=self.win)
            return

        pago_info = {'efectivo': efectivo, 'punto': punto, 'movil': movil}
        self.registrar_venta_en_db(pago_info, fecha_db)

    def registrar_venta_en_db(self, pago_info, fecha_venta):
        ids_de_venta = []
        for item in self.carrito:
            venta_id = database.agregar_venta(
                fecha_venta=fecha_venta,
                producto_vendido=item['producto_str'],
                cantidad=item['cantidad'],
                precio_costo=item['costo_unitario'],
                precio_venta=item['subtotal']
            )
            if venta_id:
                ids_de_venta.append(venta_id)
        
        if len(ids_de_venta) == len(self.carrito):
            if ids_de_venta:
                database.agregar_forma_pago(
                    venta_id=ids_de_venta[0],
                    fecha=fecha_venta,
                    monto_efectivo=pago_info['efectivo'],
                    monto_punto=pago_info['punto'],
                    monto_movil=pago_info['movil']
                )
            Messagebox.show_info("Venta registrada exitosamente.", "Éxito", parent=self.win)
            self.limpiar_carrito()
            self.limpiar_campos_seleccion()
        else:
            Messagebox.show_error("Ocurrió un error al registrar uno o más items de la venta. La operación fue cancelada.", "Error de Registro", parent=self.win)

def abrir_ventana_ventas(parent):
    if not hasattr(parent, "ventana_ventas") or not parent.ventana_ventas.win.winfo_exists():
        parent.ventana_ventas = VentanaVentas(parent)
    else:
        parent.ventana_ventas.win.deiconify()
        parent.ventana_ventas.win.lift()
        parent.ventana_ventas.win.focus_force()
