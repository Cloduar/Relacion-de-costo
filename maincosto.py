import ttkbootstrap as tk
from ttkbootstrap.constants import BOTH, X, W, RIGHT
import database
import crud_producto
import crud_compras
import crud_ventas
import crud_elaborado
import crud_receta
import crud_relacion_costo
import historial_ventas
import crud_tipoproducto
import consulta_compras
from tkinter import messagebox
import sys


def show_password_dialog(parent):
    clave_correcta = "admin"
    intentos_maximos = 3
    intentos = 0
    result = [False] # Use a list to store the result

    def verificar_clave():
        nonlocal intentos

        clave_ingresada = entry_clave.get()
        if clave_ingresada == clave_correcta:
            messagebox.showinfo("Acceso", "Clave correcta. Acceso concedido.\nEntrando al sistema", parent=dialog)
            result[0] = True
            dialog.destroy()
        else:
            intentos += 1
            if intentos < intentos_maximos:
                message_label.config(text=f"Clave incorrecta. Te quedan {intentos_maximos - intentos} intentos.")
                entry_clave.delete(0, tk.END) # Clear the entry field
            else:
                messagebox.showerror("Acceso Denegado", "Has excedido el número máximo de intentos. La aplicación se cerrará.", parent=dialog)
                result[0] = False
                dialog.destroy()

    dialog = tk.Toplevel(parent)
    dialog.title("Acceso Requerido")
    dialog.resizable(False, False)
    # dialog.transient(parent) # This line was causing the issue
    dialog.grab_set()

    # Center the window
    dialog.update_idletasks()
    width = 350
    height = 200
    screen_width = dialog.winfo_screenwidth()
    screen_height = dialog.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    dialog.geometry(f"{width}x{height}+{x}+{y}")

    frame = tk.Frame(dialog, padding=20)
    frame.pack(expand=True, fill=BOTH)

    tk.Label(frame, text="Ingrese la clave de acceso:", font=("Roboto", 12, "bold")).pack(pady=10)

    entry_clave = tk.Entry(frame, show='*', font=("Roboto", 12))
    entry_clave.pack(pady=5, fill=X)
    entry_clave.focus_set() # Pone el foco en el campo de la clave
    entry_clave.bind("<Return>", lambda event=None: verificar_clave()) # Allow Enter key to submit

    message_label = tk.Label(frame, text="", foreground="red", font=("Roboto", 10))
    message_label.pack(pady=5)

    btn_acceder = tk.Button(frame, text="Acceder", command=verificar_clave, style="primary.TButton")
    btn_acceder.pack(pady=10)
    
    parent.wait_window(dialog) # Wait for the dialog to be destroyed
    return result[0]

def main(root):
    # Asegurarse de que la base de datos y las tablas existan
    database.crear_tablas()

    # Configuración de la ventana principal con ttkbootstrap
    root.title("Sistema de Costo de Producto")
    root.state('zoomed')

    # --- Estilos ---
    style = tk.Style()
    style.configure("TButton", font=("Roboto", 14, "bold"))

    # --- Creación de la Barra de Menú ---
    menubar = tk.Menu(root)
    root.config(menu=menubar)

    # --- Menú Archivo ---
    menu_archivo = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Archivo", menu=menu_archivo)
    menu_archivo.add_command(
        label="Productos (Simples)",
        command=lambda: crud_producto.abrir_ventana_producto(root)
    )
    menu_archivo.add_command(
        label="Producto a Elaborar",
        command=lambda: crud_elaborado.abrir_ventana_elaborado(root)
    )
    menu_archivo.add_command(
        label="Receta",
        command=lambda: crud_receta.abrir_ventana_receta(root)
    )
    menu_archivo.add_separator()
    menu_archivo.add_command(
        label="Registrar Compra",
        command=lambda: crud_compras.abrir_ventana_compras(root)
    )
    menu_archivo.add_command(
        label="Registrar Venta",
        command=lambda: crud_ventas.abrir_ventana_ventas(root)
    )

    # --- Menú Consulta ---
    menu_consulta = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Consulta", menu=menu_consulta)
    menu_consulta.add_command(
        label="Consultar Productos (Simples)",
        command=lambda: crud_producto.abrir_ventana_producto(root)
    )
    menu_consulta.add_command(
        label="Consultar Productos a Elaborar",
        command=lambda: crud_elaborado.abrir_ventana_elaborado(root)
    )
    menu_consulta.add_command(
        label="Consultar Recetas",
        command=lambda: crud_receta.abrir_ventana_receta(root)
    )
    menu_consulta.add_separator()
    menu_consulta.add_command(
        label="Consultar Compras",
        command=lambda: crud_compras.abrir_ventana_compras(root)
    )
    menu_consulta.add_command(
        label="Consultar Ventas",
        command=lambda: crud_ventas.abrir_ventana_ventas(root)
    )
    menu_consulta.add_command(
        label="Relación Costo-Ganancia",
        command=lambda: crud_relacion_costo.abrir_ventana_relacion_costo(root)
    )
    menu_consulta.add_separator()
    menu_consulta.add_command(
        label="Historial de Ventas",
        command=lambda: historial_ventas.abrir_ventana_historial(root)
    )

    # --- Funciones de configuración ---
    def accion_crear_bd():
        database.crear_tablas()
        messagebox.showinfo("Base de Datos",
                            "Base de datos creada/actualizada.", parent=root)

    def accion_eliminar_bd():
        mensaje = "¿Eliminar la base de datos? Esta acción es irreversible."
        if messagebox.askyesno("Confirmar", mensaje, parent=root):
            ok = database.eliminar_base_datos()
            if ok:
                messagebox.showinfo("Base de Datos",
                                    "Base de datos eliminada.", parent=root)
            else:
                messagebox.showwarning("Base de Datos",
                                        "No se pudo eliminar o no existe.",
                                        parent=root)

    def accion_cambiar_clave():
        dlg = tk.Toplevel(root)
        dlg.title("Cambiar Clave de Acceso")
        dlg.geometry("400x200")
        dlg.resizable(False, False)
        
        # Centrar la ventana
        dlg.transient(root)
        dlg.grab_set()
        
        # Frame principal
        main_dlg_frame = tk.Frame(dlg)
        main_dlg_frame.pack(expand=True, fill=BOTH, padx=20, pady=20)
        
        # Título
        title_label = tk.Label(
            main_dlg_frame, 
            text="🔐 Cambiar Clave de Acceso", 
            font=("Roboto", 16, "bold"),
            foreground="#2c3e50"
        )
        title_label.pack(pady=(0, 20))
        
        # Campo nueva clave
        tk.Label(main_dlg_frame, text="Nueva clave:",
                 font=("Roboto", 10)).pack(anchor=W, pady=(0, 5))
        entry1 = tk.Entry(main_dlg_frame, show='*', font=("Roboto", 11))
        entry1.pack(fill=X, pady=(0, 15))
        
        # Campo confirmar clave
        tk.Label(main_dlg_frame, text="Confirmar clave:",
                 font=("Roboto", 10)).pack(anchor=W, pady=(0, 5))
        entry2 = tk.Entry(main_dlg_frame, show='*', font=("Roboto", 11))
        entry2.pack(fill=X, pady=(0, 20))

        def guardar():
            a = entry1.get().strip()
            b = entry2.get().strip()
            if not a:
                messagebox.showwarning("Clave",
                                        "La clave no puede estar vacía.",
                                        parent=dlg)
                return
            if a != b:
                messagebox.showwarning("Clave",
                                        "Las claves no coinciden.",
                                        parent=dlg)
                return
            if database.establecer_clave(a):
                messagebox.showinfo("Clave", "Clave actualizada.", parent=root)
                dlg.destroy()
            else:
                messagebox.showerror("Clave",
                                      "No se pudo actualizar la clave.",
                                      parent=dlg)

        # Botones
        btn_frame = tk.Frame(main_dlg_frame)
        btn_frame.pack(fill=X, pady=(10, 0))
        
        tk.Button(
            btn_frame, 
            text="💾 Guardar", 
            command=guardar,
            style="success.TButton",
            width=15
        ).pack(side=RIGHT, padx=(10, 0))
        
        tk.Button(
            btn_frame, 
            text="❌ Cancelar", 
            command=dlg.destroy,
            style="secondary.TButton",
            width=15
        ).pack(side=RIGHT)

    def abrir_configuracion(parent):
        config_window = tk.Toplevel(parent)
        config_window.title("⚙️ Configuración del Sistema")
        config_window.geometry("500x400")
        config_window.resizable(False, False)
        
        config_window.transient(parent)
        config_window.grab_set()
        
        main_config_frame = tk.Frame(config_window)
        main_config_frame.pack(expand=True, fill=BOTH, padx=30, pady=30)
        
        title_label = tk.Label(
            main_config_frame, 
            text="⚙️ Configuración del Sistema", 
            font=("Roboto", 18, "bold"),
            foreground="#2c3e50"
        )
        title_label.pack(pady=(0, 30))
        
        config_buttons_frame = tk.Frame(main_config_frame)
        config_buttons_frame.pack(expand=True, fill=BOTH)
        
        btn_crear_bd = tk.Button(
            config_buttons_frame,
            text="🗄️ Crear/Actualizar Base de Datos",
            command=accion_crear_bd,
            style="info.TButton",
            width=30
        )
        btn_crear_bd.pack(pady=10, fill=X)
        
        btn_eliminar_bd = tk.Button(
            config_buttons_frame,
            text="🗑️ Eliminar Base de Datos",
            command=accion_eliminar_bd,
            style="danger.TButton",
            width=30
        )
        btn_eliminar_bd.pack(pady=10, fill=X)
        
        btn_cambiar_clave = tk.Button(
            config_buttons_frame,
            text="🔐 Cambiar Clave de Acceso",
            command=accion_cambiar_clave,
            style="warning.TButton",
            width=30
        )
        btn_cambiar_clave.pack(pady=10, fill=X)
        
        btn_cerrar = tk.Button(
            config_buttons_frame,
            text="❌ Cerrar",
            command=config_window.destroy,
            style="secondary.TButton",
            width=20
        )
        btn_cerrar.pack(pady=(20, 0))

    def abrir_ventana_consulta(parent):
        consulta_window = tk.Toplevel(parent)
        consulta_window.title("🔎 Menú de Consultas")
        consulta_window.geometry("500x500") # Reducido el alto
        consulta_window.resizable(False, False)
        
        consulta_window.transient(parent)
        consulta_window.grab_set()
        
        main_consulta_frame = tk.Frame(consulta_window)
        main_consulta_frame.pack(expand=True, fill=BOTH, padx=30, pady=30)
        
        title_label = tk.Label(
            main_consulta_frame, 
            text="🔎 Menú de Consultas", 
            font=("Roboto", 18, "bold"),
            foreground="#2c3e50"
        )
        title_label.pack(pady=(0, 30))
        
        consulta_buttons_frame = tk.Frame(main_consulta_frame)
        consulta_buttons_frame.pack(expand=True, fill=BOTH)
        
        # Botones de consulta
        btn_consultar_productos = tk.Button(
            consulta_buttons_frame,
            text="📦 Consultar Productos (Simples)",
            command=lambda: [consulta_window.destroy(), crud_producto.abrir_ventana_producto(root)],
            style="info.TButton",
            width=40
        )
        btn_consultar_productos.pack(pady=10, fill=X)
        
        btn_consultar_elaborados = tk.Button(
            consulta_buttons_frame,
            text="🔧 Consultar Productos a Elaborar",
            command=lambda: [consulta_window.destroy(), crud_elaborado.abrir_ventana_elaborado(root)],
            style="info.TButton",
            width=40
        )
        btn_consultar_elaborados.pack(pady=10, fill=X)
        
        btn_consultar_compras = tk.Button(
            consulta_buttons_frame,
            text="🛒 Consultar Compras",
            command=lambda: [consulta_window.destroy(), consulta_compras.abrir_ventana_consulta_compras(root)],
            style="info.TButton",
            width=40
        )
        btn_consultar_compras.pack(pady=10, fill=X)

        btn_relacion_costo = tk.Button(
            consulta_buttons_frame,
            text="📊 Relación Costo-Ganancia",
            command=lambda: [consulta_window.destroy(), crud_relacion_costo.abrir_ventana_relacion_costo(root)],
            style="info.TButton",
            width=40
        )
        btn_relacion_costo.pack(pady=10, fill=X)

        btn_historial_ventas = tk.Button(
            consulta_buttons_frame,
            text="📜 Historial de Ventas",
            command=lambda: [consulta_window.destroy(), historial_ventas.abrir_ventana_historial(root)],
            style="info.TButton",
            width=40
        )
        btn_historial_ventas.pack(pady=10, fill=X)
     
        btn_cerrar = tk.Button(
            consulta_buttons_frame,
            text="❌ Cerrar",
            command=consulta_window.destroy,
            style="secondary.TButton",
            width=20
        )
        btn_cerrar.pack(pady=(20, 0))

    menu_config = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Configurar", menu=menu_config)
    menu_config.add_command(label="Crear Base de Datos",
                            command=accion_crear_bd)
    menu_config.add_command(label="Eliminar Base de Datos",
                            command=accion_eliminar_bd)
    menu_config.add_separator()
    menu_config.add_command(label="Cambiar Clave de Acceso",
                            command=accion_cambiar_clave)

    menu_salir = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Salir", menu=menu_salir)
    menu_salir.add_command(label="Salir de la Aplicación", command=root.quit)

    main_frame = tk.Frame(root)
    main_frame.pack(expand=True, fill=BOTH, padx=50, pady=50)
    
    title_frame = tk.Frame(main_frame)
    title_frame.pack(fill=X, pady=(0, 40))
    
    welcome_label = tk.Label(
        title_frame, 
        text="🏭 Sistema de Gestión de Costos", 
        font=("Roboto", 28, "bold"),
        foreground="#2c3e50"
    )
    welcome_label.pack()
    
    subtitle_label = tk.Label(
        title_frame,
        text="Gestiona productos, recetas, compras y ventas\n                de manera eficiente",
        font=("Roboto", 16),
        foreground="#7f8c8d"
    )
    subtitle_label.pack(pady=(10, 0))
    
    buttons_frame = tk.Frame(main_frame)
    buttons_frame.pack(expand=True, fill=BOTH)
    
    buttons_frame.grid_columnconfigure(0, weight=1)
    buttons_frame.grid_columnconfigure(1, weight=1)
    buttons_frame.grid_rowconfigure(0, weight=1)
    buttons_frame.grid_rowconfigure(1, weight=1)
    buttons_frame.grid_rowconfigure(2, weight=1)
    buttons_frame.grid_rowconfigure(3, weight=1)
    
    btn_productos = tk.Button(
        buttons_frame,
        text="📦 Productos Simples\nGestionar productos básicos",
        command=lambda: crud_producto.abrir_ventana_producto(root),
        style="success.TButton",
    )
    btn_productos.grid(row=0, column=0, padx=20, pady=15, sticky="nsew")
    
    btn_elaborados = tk.Button(
        buttons_frame,
        text="🔧 Productos Elaborados\nGestionar productos complejos",
        command=lambda: crud_elaborado.abrir_ventana_elaborado(root),
        style="info.TButton",
    )
    btn_elaborados.grid(row=0, column=1, padx=20, pady=15, sticky="nsew")
    
    btn_recetas = tk.Button(
        buttons_frame,
        text="📋 Recetas\nGestionar recetas de productos",
        command=lambda: crud_receta.abrir_ventana_receta(root),
        style="warning.TButton",
    )
    btn_recetas.grid(row=1, column=0, padx=20, pady=15, sticky="nsew")
    
    btn_compras = tk.Button(
        buttons_frame,
        text="🛒 Compras\nRegistrar y consultar compras",
        command=lambda: crud_compras.abrir_ventana_compras(root),
        style="primary.TButton",
    )
    btn_compras.grid(row=1, column=1, padx=20, pady=15, sticky="nsew")
    
    btn_ventas = tk.Button(
        buttons_frame,
        text="💰 Ventas (POS)\nRegistrar y consultar ventas",
        command=lambda: crud_ventas.abrir_ventana_ventas(root),
        style="secondary.TButton",
    )
    btn_ventas.grid(row=2, column=0, padx=20, pady=15, sticky="nsew")

    btn_config = tk.Button(
        buttons_frame,
        text="⚙️ Configuración\nConfigurar base de datos",
        command=lambda: abrir_configuracion(root),
        style="dark.TButton",
    )
    btn_config.grid(row=2, column=1, padx=20, pady=15, sticky="nsew")

    btn_consulta = tk.Button(
        buttons_frame,
        text="🔎 Consulta General",
        command=lambda: abrir_ventana_consulta(root),
        style="info.TButton",
    )
    btn_consulta.grid(row=3, column=0, columnspan=2, padx=20, pady=15, sticky="nsew")
    
    info_frame = tk.Frame(main_frame)
    info_frame.pack(fill=X, pady=(30, 0))
    
    info_label = tk.Label(
        info_frame,
        text="💡 Tip: Usa el menú superior para acceso rápido\n                a todas las funciones",
        font=("Roboto", 10, "italic"),
        foreground="#95a5a6"
    )
    info_label.pack()


if __name__ == "__main__":
    root = tk.Window(themename="cyborg")
    root.withdraw() # Hide the main window
    if show_password_dialog(root):
        main(root)
        root.deiconify()
        root.mainloop()
    else:
        root.destroy()
