from pathlib import Path
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk

THUMBNAIL_SIZE = (150, 150)
IMAGES_PER_PAGE = 100  # máx. imágenes en memoria a la vez

class ImageBrowser:
    def __init__(self, root, folder):
        self.root = root
        self.folder = Path(folder)
        self.images = self.load_images()
        self.selected = {}
        self.thumbs = []

        self.current_page = 0
        self.total_pages = max(1, (len(self.images) + IMAGES_PER_PAGE - 1) // IMAGES_PER_PAGE)

        self.root.title("Visor de Fotos - Paginado con Scroll")
        self.root.geometry("1200x800")

        # Marco superior con info y botones
        top_frame = ttk.Frame(self.root)
        top_frame.pack(side="top", fill="x")

        self.info_label = ttk.Label(top_frame, text="")
        self.info_label.pack(side="left", padx=10, pady=5)

        prev_btn = ttk.Button(top_frame, text="⟨ Anterior", command=self.prev_page)
        prev_btn.pack(side="right", padx=5)

        next_btn = ttk.Button(top_frame, text="Siguiente ⟩", command=self.next_page)
        next_btn.pack(side="right", padx=5)

        # Canvas + Scrollbar
        self.canvas = tk.Canvas(self.root)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Frame interno dentro del canvas
        self.frame = ttk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.frame, anchor="nw")

        # Scroll con rueda del mouse
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)

        self.root.bind("<Left>", lambda e: self.prev_page())
        self.root.bind("<Right>", lambda e: self.next_page())

        self.show_page()

    def load_images(self):
        exts = [".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"]
        files = [f for f in self.folder.iterdir() if f.suffix in exts]
        return sorted(files)

    def show_loading_window(self, total):
        """Ventana pequeña que muestra el progreso."""
        self.loading = tk.Toplevel(self.root)
        self.loading.title("Cargando…")
        self.loading.geometry("300x120")
        self.loading.resizable(False, False)
        self.loading.grab_set()  # bloquea la ventana principal

        ttk.Label(self.loading, text="Preparando miniaturas…").pack(pady=10)

        self.progress = ttk.Progressbar(self.loading, length=250, mode="determinate", maximum=total)
        self.progress.pack(pady=10)

        self.loading.update()

    def update_loading(self, value):
        """Actualiza la barra de progreso."""
        self.progress["value"] = value
        self.loading.update()

    def close_loading_window(self):
        """Cierra la ventana de carga."""
        self.loading.destroy()

    def show_page(self):
        # Limpiar widgets anteriores y miniaturas
        for widget in self.frame.winfo_children():
            widget.destroy()
        self.thumbs.clear()

        start = self.current_page * IMAGES_PER_PAGE
        end = start + IMAGES_PER_PAGE
        page_images = self.images[start:end]

        self.info_label.config(
            text=f"Página {self.current_page+1}/{self.total_pages}  "
                 f"Mostrando {len(page_images)} de {len(self.images)} imágenes"
        )

        # Mostrar ventana de carga
        self.show_loading_window(len(page_images))

        # Calcular columnas según ancho inicial
        frame_width = self.canvas.winfo_width()
        if frame_width < 300:
            frame_width = 1200

        columns = max(1, frame_width // (THUMBNAIL_SIZE[0] + 40))

        row = 0
        col = 0

        for idx, img_path in enumerate(page_images):
            try:
                img = Image.open(img_path)
                img.thumbnail(THUMBNAIL_SIZE)
                tk_img = ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"Error cargando {img_path}: {e}")
                continue

            self.thumbs.append(tk_img)

            cell = ttk.Frame(self.frame)
            cell.grid(row=row, column=col, padx=10, pady=10)

            label = ttk.Label(cell, image=tk_img)
            label.pack()

            prev_val = self.selected.get(img_path, False)
            var = tk.BooleanVar()
            var.set("1" if prev_val else "0")

            chk = ttk.Checkbutton(cell, text=img_path.name, variable=var)
            chk.pack()

            self.selected[img_path] = var

            col += 1
            if col >= columns:
                col = 0
                row += 1

            # Actualizar progreso
            self.update_loading(idx + 1)

        # Cerrar ventana de carga
        self.close_loading_window()

        self.frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(0.0)

    def next_page(self):
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.show_page()

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.show_page()

    def on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Uso: python3 visor.py <carpeta_de_fotos>")
        sys.exit(1)

    folder = sys.argv[1]

    root = tk.Tk()
    app = ImageBrowser(root, folder)
    root.mainloop()
