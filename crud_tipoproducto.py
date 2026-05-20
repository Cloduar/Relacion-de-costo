import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import database
from ttkbootstrap.dialogs import Messagebox

class VentanaTipoProducto:
    def __init__(self, parent):
        self.win = ttk.Toplevel(parent)
        self.win.title("Gestión de Tipos de Producto")
        self.win.geometry("800x600")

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
        
        form_frame.columnconfigure(1, weight=1)

        # Frame para los botones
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

        # Frame para la tabla (TreeView)
        tree_frame = ttk.Frame(self.win, padding=(20, 10))
        tree_frame.pack(fill=BOTH, expand=True)

        coldata = [
            {"text": "ID", "stretch": False, "width": 50, "anchor": CENTER},
            {"text": "Nombre", "stretch": True},
            {"text": "Descripción", "stretch": True}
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
        
        registros = database.obtener_tiposproducto()
        for reg in registros:
            self.tree.insert("", END, values=reg)

    def guardar(self):
        nombre = self.entry_nombre.get().strip()
        desc = self.entry_desc.get().strip()

        if not nombre:
            Messagebox.show_warning("El campo 'Nombre' no puede estar vacío.", "Campo Requerido", parent=self.win)
            return

        try:
            database.agregar_tipoproducto(nombre, desc)
            Messagebox.show_info("Registro guardado exitosamente.", "Éxito", parent=self.win)
            self.refrescar_tabla()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo guardar el registro debido a: {e}", "Error", parent=self.win)

    def actualizar(self):
        nombre = self.entry_nombre.get().strip()
        desc = self.entry_desc.get().strip()

        if not nombre:
            Messagebox.show_warning("El campo 'Nombre' no puede estar vacío.", "Campo Requerido", parent=self.win)
            return
        
        if self.id_seleccionado is None:
            Messagebox.show_error("No hay ningún registro seleccionado para actualizar.", "Error", parent=self.win)
            return

        try:
            database.actualizar_tipoproducto(self.id_seleccionado, nombre, desc)
            Messagebox.show_info("Registro actualizado exitosamente.", "Éxito", parent=self.win)
            self.refrescar_tabla()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo actualizar el registro: {e}", "Error", parent=self.win)

    def eliminar(self):
        if self.id_seleccionado is None:
            Messagebox.show_error("No hay ningún registro seleccionado para eliminar.", "Error", parent=self.win)
            return

        if Messagebox.okcancel("¿Estás seguro de que quieres eliminar este registro?", "Confirmar Eliminación", parent=self.win) == "OK":
            try:
                database.eliminar_tipoproducto(self.id_seleccionado)
                Messagebox.show_info("Registro eliminado exitosamente.", "Éxito", parent=self.win)
                self.refrescar_tabla()
                self.limpiar_campos()
            except Exception as e:
                if "FOREIGN KEY constraint failed" in str(e):
                    Messagebox.show_error("No se puede eliminar este tipo de producto porque está siendo usado por uno o más productos.", "Error de Eliminación", parent=self.win)
                else:
                    Messagebox.show_error(f"No se pudo eliminar el registro: {e}", "Error", parent=self.win)

    def limpiar_campos(self):
        self.entry_nombre.delete(0, END)
        self.entry_desc.delete(0, END)
        self.id_seleccionado = None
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

            self.btn_actualizar.config(state=NORMAL)
            self.btn_eliminar.config(state=NORMAL)
            self.btn_guardar.config(state=DISABLED)
        except IndexError:
            pass

def abrir_ventana_tipoproducto(parent):
    if not hasattr(parent, "ventana_tipoproducto") or not parent.ventana_tipoproducto.win.winfo_exists():
        parent.ventana_tipoproducto = VentanaTipoProducto(parent)
    else:
        parent.ventana_tipoproducto.win.deiconify()
        parent.ventana_tipoproducto.win.lift()
        parent.ventana_tipoproducto.win.focus_force()
