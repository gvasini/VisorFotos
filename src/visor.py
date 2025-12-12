import os
from pathlib import Path
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk

# -----------------------------
# CONFIGURACIÓN
# -----------------------------
IMAGES_PER_PAGE = 30
THUMBNAIL_SIZE = (200, 200)  # tamaño de vista previa

# -----------------------------
# CLASE PRINCIPAL
# -----------------------------
class ImageBrowser:
    def __init__(self, root, folder):
        self.root = root
        self.folder = Path(folder)
        self.images = self.load_images()
        self.page = 0
        self.selected = {}

        self.root.title("Visor de Fotos - Primera versión")
        self.root.bind("<Left>", self.prev_page)
        self.root.bind("<Right>", self.next_page)
        self.root.bind("<space>", self.toggle_space_selection)

        self.frame = ttk.Frame(self.root)
        self.frame.pack(fill="both", expand=True)

        self.show_page()

    # -----------------------------
    # Cargar imágenes
    # -----------------------------
    def load_images(self):
        exts = [".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"]
        files = [f for f in self.folder.iterdir() if f.suffix in exts]
        return sorted(files)

    # -----------------------------
    # Mostrar página
    # -----------------------------
    def show_page(self):
        for widget in self.frame.winfo_children():
            widget.destroy()

        start = self.page * IMAGES_PER_PAGE
        end = start + IMAGES_PER_PAGE
        page_images = self.images[start:end]

        self.thumbs = []

        row = 0
        col = 0

        for img_path in page_images:
            img = Image.open(img_path)
            img.thumbnail(THUMBNAIL_SIZE)
            tk_img = ImageTk.PhotoImage(img)
            self.thumbs.append(tk_img)

            frame = ttk.Frame(self.frame)
            frame.grid(row=row, column=col, padx=10, pady=10)

            label = ttk.Label(frame, image=tk_img)
            label.pack()

            var = tk.BooleanVar(value=self.selected.get(img_path, False))
            chk = ttk.Checkbutton(frame, text=img_path.name, variable=var)
            chk.pack()

            self.selected[img_path] = var

            col += 1
            if col >= 5:  # 5 columnas → ~25 fotos por página
                col = 0
                row += 1

    # -----------------------------
    # Navegación
    # -----------------------------
    def next_page(self, event=None):
        if (self.page + 1) * IMAGES_PER_PAGE < len(self.images):
            self.page += 1
            self.show_page()

    def prev_page(self, event=None):
        if self.page > 0:
            self.page -= 1
            self.show_page()

    # -----------------------------
    # Selección con barra espaciadora
    # -----------------------------
    def toggle_space_selection(self, event=None):
        # Marca/desmarca todas las visibles
        start = self.page * IMAGES_PER_PAGE
        end = start + IMAGES_PER_PAGE
        for img_path in self.images[start:end]:
            var = self.selected[img_path]
            var.set(not var.get())
        self.show_page()


# -----------------------------
# PROGRAMA PRINCIPAL
# -----------------------------
if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Uso: python3 visor.py <carpeta_de_fotos>")
        sys.exit(1)

    folder = sys.argv[1]

    root = tk.Tk()
    app = ImageBrowser(root, folder)
    root.mainloop()
