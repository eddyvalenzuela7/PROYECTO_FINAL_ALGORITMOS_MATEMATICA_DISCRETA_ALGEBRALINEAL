import tkinter as tk
from tkinter import messagebox, ttk
from openpyxl import Workbook, load_workbook
import os

#menu principal
def main():
    root = tk.Tk()
    root.title("Sistema de Ventas - Algoritmos 2025")
    root.geometry("800x500")

    menu_bar = tk.Menu(root)

    inventario_menu = tk.Menu(menu_bar, tearoff=0)
    inventario_menu.add_command(label="Listar productos", command=listar_productos)
    inventario_menu.add_command(label="Crear producto", command=crear_producto)
    inventario_menu.add_command(label="Actualizar producto", command=actualizar_producto)
    inventario_menu.add_command(label="Editar existencia", command=editar_existencia_producto)
    menu_bar.add_cascade(label="Inventario", menu=inventario_menu)

    clientes_menu = tk.Menu(menu_bar, tearoff=0)
    clientes_menu.add_command(label="Listar clientes", command=listar_clientes)
    clientes_menu.add_command(label="Crear cliente", command=crear_cliente)
    menu_bar.add_cascade(label="Clientes", menu=clientes_menu)

    ventas_menu = tk.Menu(menu_bar, tearoff=0)
    ventas_menu.add_command(label="Registrar venta", command=crear_venta)
    ventas_menu.add_command(label="Reporte de ventas", command=listar_ventas)
    menu_bar.add_cascade(label="Ventas", menu=ventas_menu)

    root.config(menu=menu_bar)
    root.mainloop()

#funcion base
def inicializar_excel():
    """Crea el archivo Ventas.xlsx si no existe."""
    if not os.path.exists("Ventas.xlsx"):
        wb = Workbook()
        ws_productos = wb.active
        ws_productos.title = "Productos"
        ws_productos.append(["Código", "Nombre", "Existencia", "Proveedor", "Precio"])

        ws_clientes = wb.create_sheet(title="Clientes")
        ws_clientes.append(["Código", "Nombre", "Dirección"])

        ws_ventas = wb.create_sheet(title="Ventas")
        ws_ventas.append(["Código Producto", "Código Cliente", "Cantidad", "Total"])

        wb.save("Ventas.xlsx")

def abrir_excel():
    """Abre el archivo Excel si existe, de lo contrario lo crea."""
    inicializar_excel()
    try:
        return load_workbook("Ventas.xlsx")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo abrir el archivo Excel: {e}")
        return None

def buscar_fila(ws, codigo):
    """Busca una fila por código en una hoja de Excel."""
    for row in ws.iter_rows(min_row=2):
        if str(row[0].value) == str(codigo):
            return row
    return None

#productos
def listar_productos():
    wb = abrir_excel()
    if not wb: return
    ws = wb["Productos"]

    v = tk.Toplevel()
    v.title("Productos")
    tree = ttk.Treeview(v, columns=("Código", "Nombre", "Existencia", "Proveedor", "Precio"), show="headings")
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, width=120)
    tree.pack(fill=tk.BOTH, expand=True)

    scroll = ttk.Scrollbar(v, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scroll.set)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)

    for row in ws.iter_rows(min_row=2, values_only=True):
        tree.insert("", tk.END, values=row)

def crear_producto():
    def guardar():
        codigo = e_cod.get().strip()
        nombre = e_nom.get().strip()
        existencia = e_exi.get().strip()
        proveedor = e_prov.get().strip()
        precio = e_pre.get().strip()

        if not all([codigo, nombre, existencia, proveedor, precio]):
            messagebox.showerror("Error", "Todos los campos son obligatorios.")
            return

        try:
            existencia = int(existencia)
            precio = float(precio)
        except ValueError:
            messagebox.showerror("Error", "Existencia debe ser entero y precio numérico.")
            return

        wb = abrir_excel()
        if not wb: return
        ws = wb["Productos"]

        if buscar_fila(ws, codigo):
            messagebox.showerror("Error", "Código duplicado.")
            return

        ws.append([codigo, nombre, existencia, proveedor, precio])
        wb.save("Ventas.xlsx")
        messagebox.showinfo("Éxito", "Producto guardado correctamente.")
        ventana.destroy()

    ventana = tk.Toplevel()
    ventana.title("Crear Producto")
    labels = ["Código", "Nombre", "Existencia", "Proveedor", "Precio"]
    entries = []
    for lbl in labels:
        tk.Label(ventana, text=lbl + ":").pack()
        e = tk.Entry(ventana)
        e.pack()
        entries.append(e)
    e_cod, e_nom, e_exi, e_prov, e_pre = entries
    tk.Button(ventana, text="Guardar", command=guardar).pack(pady=10)

def actualizar_producto():
    def buscar():
        codigo = e_bus.get().strip()
        if not codigo:
            messagebox.showerror("Error", "Ingrese un código para buscar.")
            return
        fila = buscar_fila(ws, codigo)
        if fila:
            for e, val in zip(entries, [c.value for c in fila]):
                e.delete(0, tk.END)
                e.insert(0, val)
        else:
            messagebox.showinfo("Info", "Producto no encontrado.")

    def guardar():
        codigo = e_cod.get().strip()
        nombre = e_nom.get().strip()
        existencia = e_exi.get().strip()
        proveedor = e_prov.get().strip()
        precio = e_pre.get().strip()

        if not all([codigo, nombre, existencia, proveedor, precio]):
            messagebox.showerror("Error", "Complete todos los campos.")
            return
        try:
            existencia = int(existencia)
            precio = float(precio)
        except ValueError:
            messagebox.showerror("Error", "Existencia debe ser entero y precio numérico.")
            return

        fila = buscar_fila(ws, codigo)
        if fila:
            fila[1].value = nombre
            fila[2].value = existencia
            fila[3].value = proveedor
            fila[4].value = precio
            wb.save("Ventas.xlsx")
            messagebox.showinfo("Éxito", "Producto actualizado correctamente.")
            ventana.destroy()
        else:
            messagebox.showerror("Error", "Producto no encontrado.")

    wb = abrir_excel()
    if not wb: return
    ws = wb["Productos"]

    ventana = tk.Toplevel()
    ventana.title("Actualizar Producto")
    tk.Label(ventana, text="Buscar por código:").pack()
    e_bus = tk.Entry(ventana)
    e_bus.pack()
    tk.Button(ventana, text="Buscar", command=buscar).pack(pady=5)

    labels = ["Código", "Nombre", "Existencia", "Proveedor", "Precio"]
    entries = []
    for lbl in labels:
        tk.Label(ventana, text=lbl + ":").pack()
        e = tk.Entry(ventana)
        e.pack()
        entries.append(e)
    e_cod, e_nom, e_exi, e_prov, e_pre = entries
    tk.Button(ventana, text="Guardar cambios", command=guardar).pack(pady=10)

def editar_existencia_producto():
    def buscar():
        codigo = e_cod.get().strip()
        if not codigo:
            messagebox.showerror("Error", "Ingrese código.")
            return
        fila = buscar_fila(ws, codigo)
        if fila:
            e_exist.delete(0, tk.END)
            e_exist.insert(0, fila[2].value)
        else:
            messagebox.showinfo("Info", "Producto no encontrado.")

    def guardar():
        codigo = e_cod.get().strip()
        nueva = e_exist.get().strip()
        try:
            nueva = int(nueva)
        except ValueError:
            messagebox.showerror("Error", "Existencia debe ser entero.")
            return
        fila = buscar_fila(ws, codigo)
        if fila:
            fila[2].value = nueva
            wb.save("Ventas.xlsx")
            messagebox.showinfo("Éxito", "Existencia actualizada.")
            ventana.destroy()
        else:
            messagebox.showerror("Error", "Producto no encontrado.")

    wb = abrir_excel()
    if not wb: return
    ws = wb["Productos"]

    ventana = tk.Toplevel()
    ventana.title("Editar Existencia")
    tk.Label(ventana, text="Código:").pack()
    e_cod = tk.Entry(ventana)
    e_cod.pack()
    tk.Button(ventana, text="Buscar", command=buscar).pack(pady=5)
    tk.Label(ventana, text="Nueva existencia:").pack()
    e_exist = tk.Entry(ventana)
    e_exist.pack()
    tk.Button(ventana, text="Guardar", command=guardar).pack(pady=10)

#lista clientes
def listar_clientes():
    wb = abrir_excel()
    if not wb: return
    ws = wb["Clientes"]

    v = tk.Toplevel()
    v.title("Clientes")
    tree = ttk.Treeview(v, columns=("Código", "Nombre", "Dirección"), show="headings")
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, width=150)
    tree.pack(fill=tk.BOTH, expand=True)

    scroll = ttk.Scrollbar(v, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scroll.set)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)

    for row in ws.iter_rows(min_row=2, values_only=True):
        tree.insert("", tk.END, values=row)

def crear_cliente():
    def guardar():
        codigo = e_cod.get().strip()
        nombre = e_nom.get().strip()
        direccion = e_dir.get().strip()

        if not all([codigo, nombre, direccion]):
            messagebox.showerror("Error", "Todos los campos son obligatorios.")
            return

        wb = abrir_excel()
        if not wb: return
        ws = wb["Clientes"]

        if buscar_fila(ws, codigo):
            messagebox.showerror("Error", "Código de cliente duplicado.")
            return

        ws.append([codigo, nombre, direccion])
        wb.save("Ventas.xlsx")
        messagebox.showinfo("Éxito", "Cliente guardado correctamente.")
        ventana.destroy()

    ventana = tk.Toplevel()
    ventana.title("Crear Cliente")
    labels = ["Código", "Nombre", "Dirección"]
    entries = []
    for lbl in labels:
        tk.Label(ventana, text=lbl + ":").pack()
        e = tk.Entry(ventana)
        e.pack()
        entries.append(e)
    e_cod, e_nom, e_dir = entries
    tk.Button(ventana, text="Guardar", command=guardar).pack(pady=10)

#seccion de ventas
def crear_venta():
    def guardar():
        codigo_producto = e_prod.get().strip()
        codigo_cliente = e_cli.get().strip()
        cantidad = e_cant.get().strip()

        if not all([codigo_producto, codigo_cliente, cantidad]):
            messagebox.showerror("Error", "Complete todos los campos.")
            return

        try:
            cantidad = int(cantidad)
        except ValueError:
            messagebox.showerror("Error", "Cantidad debe ser entero.")
            return

        wb = abrir_excel()
        if not wb: return
        ws_prod = wb["Productos"]
        ws_cli = wb["Clientes"]
        ws_ven = wb["Ventas"]

        fila_prod = buscar_fila(ws_prod, codigo_producto)
        if not fila_prod:
            messagebox.showerror("Error", "Producto no encontrado.")
            return
        if fila_prod[2].value is None or fila_prod[2].value < cantidad:
            messagebox.showerror("Error", "No hay existencia suficiente.")
            return

        if not buscar_fila(ws_cli, codigo_cliente):
            messagebox.showerror("Error", "Cliente no encontrado.")
            return

        total = cantidad * float(fila_prod[4].value)
        ws_ven.append([codigo_producto, codigo_cliente, cantidad, total])
        fila_prod[2].value -= cantidad
        wb.save("Ventas.xlsx")
        messagebox.showinfo("Éxito", f"Venta registrada. Total: {total:.2f}")
        ventana.destroy()

    ventana = tk.Toplevel()
    ventana.title("Registrar Venta")
    labels = ["Código de producto", "Código de cliente", "Cantidad"]
    entries = []
    for lbl in labels:
        tk.Label(ventana, text=lbl + ":").pack()
        e = tk.Entry(ventana)
        e.pack()
        entries.append(e)
    e_prod, e_cli, e_cant = entries
    tk.Button(ventana, text="Registrar", command=guardar).pack(pady=10)

def listar_ventas():
    wb = abrir_excel()
    if not wb: return
    ws = wb["Ventas"]

    v = tk.Toplevel()
    v.title("Reporte de Ventas")
    tree = ttk.Treeview(v, columns=("Código Producto", "Código Cliente", "Cantidad", "Total"), show="headings")
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, width=130)
    tree.pack(fill=tk.BOTH, expand=True)

    scroll = ttk.Scrollbar(v, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scroll.set)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)

    for row in ws.iter_rows(min_row=2, values_only=True):
        tree.insert("", tk.END, values=row)


if __name__ == "__main__":
    main()
