import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import database
from ttkbootstrap.dialogs import Messagebox

class VentanaMateriaPrima:
    def __init__(self, parent):
        self.win = ttk.Toplevel(parent)
        self.win.title("Gestión de Materia Prima")
        self.win.geometry("800x600")

        self.id_seleccionado = None

        # --- Widgets ---
        form_frame = ttk.Frame(self.win, padding=(20, 10))
        form_frame.pack(fill=X)

        ttk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky="w", pady=5, padx=5)
        self.entry_nombre = ttk.Entry(form_frame, width=50)
        self.entry_nombre.grid(row=0, column=1, sticky="we", pady=5, padx=5)

        ttk.Label(form_frame, text="Unidad (kg, L, ud):").grid(row=1, column=0, sticky="w", pady=5, padx=5)
        self.entry_unidad = ttk.Entry(form_frame, width=50)
        self.entry_unidad.grid(row=1, column=1, sticky="we", pady=5, padx=5)
        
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

        # Tabla
        tree_frame = ttk.Frame(self.win, padding=(20, 10))
        tree_frame.pack(fill=BOTH, expand=True)
        
        coldata = [
            {"text": "ID", "stretch": False, "width": 50, "anchor": CENTER},
            {"text": "Nombre", "stretch": True},
            {"text": "Unidad", "stretch": False, "width": 100, "anchor": CENTER}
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
        registros = database.obtener_materiasprimas()
        for reg in registros:
            self.tree.insert("", END, values=reg)

    def validar_campos(self):
        if not self.entry_nombre.get().strip():
            Messagebox.show_warning("El campo 'Nombre' no puede estar vacío.", "Campo Requerido", parent=self.win)
            return False
        if not self.entry_unidad.get().strip():
            Messagebox.show_warning("El campo 'Unidad' no puede estar vacío.", "Campo Requerido", parent=self.win)
            return False
        return True

    def guardar(self):
        if not self.validar_campos():
            return
        
        nombre = self.entry_nombre.get().strip()
        unidad = self.entry_unidad.get().strip()

        try:
            database.agregar_materiaprima(nombre, unidad)
            Messagebox.show_info("Materia prima guardada.", "Éxito", parent=self.win)
            self.refrescar_tabla()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo guardar: {e}", "Error", parent=self.win)

    def actualizar(self):
        if self.id_seleccionado is None:
            Messagebox.show_error("No hay ninguna materia prima seleccionada.", "Error", parent=self.win)
            return
        if not self.validar_campos():
            return

        nombre = self.entry_nombre.get().strip()
        unidad = self.entry_unidad.get().strip()

        try:
            database.actualizar_materiaprima(self.id_seleccionado, nombre, unidad)
            Messagebox.show_info("Materia prima actualizada.", "Éxito", parent=self.win)
            self.refrescar_tabla()
            self.limpiar_campos()
        except Exception as e:
            Messagebox.show_error(f"No se pudo actualizar: {e}", "Error", parent=self.win)

    def eliminar(self):
        if self.id_seleccionado is None:
            Messagebox.show_error("No hay ninguna materia prima seleccionada.", "Error", parent=self.win)
            return
        if Messagebox.okcancel("¿Eliminar esta materia prima?", "Confirmar", parent=self.win) == "OK":
            try:
                database.eliminar_materiaprima(self.id_seleccionado)
                Messagebox.show_info("Materia prima eliminada.", "Éxito", parent=self.win)
                self.refrescar_tabla()
                self.limpiar_campos()
            except Exception as e:
                if "FOREIGN KEY constraint failed" in str(e):
                    Messagebox.show_error("No se puede eliminar. La materia prima está en uso en Compras.", "Error", parent=self.win)
                else:
                    Messagebox.show_error(f"No se pudo eliminar: {e}", "Error", parent=self.win)

    def limpiar_campos(self):
        self.id_seleccionado = None
        self.entry_nombre.delete(0, END)
        self.entry_unidad.delete(0, END)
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
            self.entry_unidad.delete(0, END)
            self.entry_unidad.insert(0, values[2])

            self.btn_actualizar.config(state=NORMAL)
            self.btn_eliminar.config(state=NORMAL)
            self.btn_guardar.config(state=DISABLED)
        except IndexError:
            pass

def abrir_ventana_materiaprima(parent):
    VentanaMateriaPrima(parent)
