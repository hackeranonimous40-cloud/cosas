import customtkinter as ctk
from tkinter import ttk, messagebox
import requests
import threading
from datetime import datetime

URL = "https://yeifercarbonato.pythonanywhere.com/registros"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class PanelAgricola(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Sistema Agrícola Pro")
        self.geometry("1300x720")

        self.data_actual = []
        self.data_filtrada = []

        # ------------------ TOP FRAME ------------------
        top_frame = ctk.CTkFrame(self)
        top_frame.pack(fill="x", padx=20, pady=10)

        self.lote_entry = ctk.CTkEntry(top_frame, placeholder_text="Filtrar por lote")
        self.lote_entry.pack(side="left", padx=10)

        ctk.CTkButton(top_frame, text="Filtrar", command=self.filtrar_lote).pack(side="left", padx=5)
        ctk.CTkButton(top_frame, text="Mostrar Todo", command=self.mostrar_todo).pack(side="left", padx=5)
        ctk.CTkButton(top_frame, text="Actualizar", command=self.cargar_datos).pack(side="left", padx=5)

        self.status_label = ctk.CTkLabel(top_frame, text="")
        self.status_label.pack(side="right", padx=10)

        # ------------------ TABLA ------------------
        self.tree = ttk.Treeview(self)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        # ------------------ TOTALES ------------------
        total_frame = ctk.CTkFrame(self)
        total_frame.pack(fill="x", padx=20, pady=5)

        self.total_costo_label = ctk.CTkLabel(total_frame, text="Costo Total: 0")
        self.total_costo_label.pack(side="left", padx=20)

        self.total_mano_label = ctk.CTkLabel(total_frame, text="Mano de Obra Total: 0")
        self.total_mano_label.pack(side="left", padx=20)

        self.total_general_label = ctk.CTkLabel(total_frame, text="Total General: 0")
        self.total_general_label.pack(side="left", padx=20)

        # ------------------ BOTTOM FRAME ------------------
        bottom_frame = ctk.CTkFrame(self)
        bottom_frame.pack(fill="x", padx=20, pady=10)

        self.nombre = ctk.CTkEntry(bottom_frame, placeholder_text="Nombre Comercial")
        self.nombre.pack(side="left", padx=5)

        self.lote = ctk.CTkEntry(bottom_frame, placeholder_text="Lote")
        self.lote.pack(side="left", padx=5)

        self.cultivo = ctk.CTkEntry(bottom_frame, placeholder_text="Cultivo")
        self.cultivo.pack(side="left", padx=5)

        ctk.CTkButton(bottom_frame, text="Agregar", command=self.agregar_registro).pack(side="left", padx=5)
        ctk.CTkButton(
            bottom_frame,
            text="Eliminar Seleccionado",
            fg_color="red",
            command=self.eliminar_registro
        ).pack(side="left", padx=5)

        self.cargar_datos()

    # ------------------ CARGA ASINCRÓNICA ------------------

    def cargar_datos(self):
        self.status_label.configure(text="Cargando...")
        threading.Thread(target=self._cargar_datos_async, daemon=True).start()

    def _cargar_datos_async(self):
        try:
            response = requests.get(URL, timeout=5)
            data = response.json()
            self.after(0, lambda: self.actualizar_tabla(data))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))

    def actualizar_tabla(self, data):

        self.tree.delete(*self.tree.get_children())

        if not data:
            return

        columnas = [
            "id", "fecha", "nombre_comercial", "ingrediente_activo",
            "dosis", "lote", "costo", "mano_obra",
            "cultivo", "etapa", "observaciones", "recetado_por"
        ]

        self.tree["columns"] = columnas
        self.tree["show"] = "headings"

        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=110)

        for row in data:
            valores = [row.get(col, "") for col in columnas]
            self.tree.insert("", "end", values=valores)

        self.data_actual = data
        self.data_filtrada = data

        self.calcular_totales(data)
        self.status_label.configure(text="Actualizado")

    # ------------------ FILTRO ------------------

    def filtrar_lote(self):
        lote_filtro = self.lote_entry.get().lower()
        filtrados = []

        for row in self.data_actual:
            if lote_filtro in str(row["lote"]).lower():
                filtrados.append(row)

        self.mostrar_en_tabla(filtrados)
        self.calcular_totales(filtrados)
        self.data_filtrada = filtrados

    def mostrar_todo(self):
        self.mostrar_en_tabla(self.data_actual)
        self.calcular_totales(self.data_actual)

    def mostrar_en_tabla(self, data):
        self.tree.delete(*self.tree.get_children())
        columnas = self.tree["columns"]

        for row in data:
            valores = [row.get(col, "") for col in columnas]
            self.tree.insert("", "end", values=valores)

    # ------------------ CALCULAR TOTALES ------------------

    def calcular_totales(self, data):

        total_costo = sum(float(r.get("costo", 0) or 0) for r in data)
        total_mano = sum(float(r.get("mano_obra", 0) or 0) for r in data)
        total_general = total_costo + total_mano

        self.total_costo_label.configure(text=f"Costo Total: ₡ {total_costo:,.2f}")
        self.total_mano_label.configure(text=f"Mano de Obra Total: ₡ {total_mano:,.2f}")
        self.total_general_label.configure(text=f"Total General: ₡ {total_general:,.2f}")

    # ------------------ AGREGAR ------------------

    def agregar_registro(self):

        nuevo = {
            "fecha": datetime.now().strftime("%Y-%m-%d"),
            "nombre_comercial": self.nombre.get(),
            "ingrediente_activo": "",
            "dosis": "",
            "lote": self.lote.get(),
            "costo": 0,
            "mano_obra": 0,
            "cultivo": self.cultivo.get(),
            "etapa": "",
            "observaciones": "",
            "recetado_por": ""
        }

        threading.Thread(
            target=self._agregar_async,
            args=(nuevo,),
            daemon=True
        ).start()

    def _agregar_async(self, nuevo):
        try:
            requests.post(URL, json=nuevo, timeout=5)
            self.after(0, self.cargar_datos)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))

    # ------------------ ELIMINAR ------------------

    def eliminar_registro(self):

        seleccionado = self.tree.selection()
        if not seleccionado:
            return

        item = self.tree.item(seleccionado)
        valores = item["values"]
        columnas = self.tree["columns"]
        registro_id = valores[columnas.index("id")]

        threading.Thread(
            target=self._eliminar_async,
            args=(registro_id,),
            daemon=True
        ).start()

    def _eliminar_async(self, registro_id):
        try:
            requests.delete(f"{URL}/{registro_id}", timeout=5)
            self.after(0, self.cargar_datos)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))


if __name__ == "__main__":
    app = PanelAgricola()
    app.mainloop()
