# ============================================================
# Visor de Fotos - Revisión 11
# Fecha: 2025-12-12
# Autor: Giovanni + Copilot
#
# Cambios en esta revisión:
#   - Ventana fija grande (1600x900)
#   - Cálculo inmediato del ancho real del canvas
#   - Cálculo de columnas con margen seguro (sin desbordes)
#   - Sin maximizar (evita problemas de overscan en TV HDMI)
# ============================================================

from pathlib import Path
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk

THUMBNAIL_SIZE = (150, 150)
IMAGES_PER_PAGE = 100

class ImageBrowser:
    def __init__(self, root, folder):
        self.root = root
        self.folder = Path(folder)
        self.images = self.load_images()
        self.selected = {img: False for img in self.images}
        self.thumbs = []
        self.current_page = 0
        self.total_pages = max(1, (len(self.images) + IMAGES_PER_PAGE - 1) // IMAGES_PER_PAGE)

        # ✅ Ventana fija grande (NO maximizada)
        root.geometry("1600x900")
        root.resizable(False, False)
        self.root.title("Visor de Fotos - Revisión 11")

        # Marco superior
        top_frame = ttk.Frame(self.root)
        top_frame.pack(side="top", fill="x")

        self.info_label = ttk.Label(top_frame, text="")
        self.info_label.pack(side="left", padx=10, pady=5)

        ttk.Button(top_frame, text="⟨ Anterior", command=self.prev_page).pack(side="right", padx=5)
        ttk.Button(top_frame, text="Siguiente ⟩", command=self.next_page).pack(side="right", padx=5)

        # Canvas + Scrollbar
        self.canvas = tk.Canvas(self.root)
        self.canvas.pack(side="left", fill="both", expand=True)

        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # Frame interno
        self.frame = ttk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.frame, anchor="nw")

        # ✅ Calcular columnas inmediatamente
        self.root.update_idletasks()
        canvas_width = self.canvas.winfo_width()

        print("\n==============================")
        print("ANCHO REAL DEL CANVAS =", canvas_width)
        print("==============================\n")

        # ✅ Cálculo con margen seguro para evitar desbordes
        col_width = THUMBNAIL_SIZE[0] + 90   # margen realista
        self.columns = max(1, canvas_width // col_width)

        self.show_page()

    def load_images(self):
        exts = [".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"]
        return sorted([f for f in self.folder.iterdir() if f.suffix in exts])

    def show_page(self):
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

        row = 0
        col = 0

        for img_path in page_images:
            try:
                img = Image.open(img_path)
                img.thumbnail(THUMBNAIL_SIZE)
                tk_img = ImageTk.PhotoImage(img)
            except:
                continue

            self.thumbs.append(tk_img)

            cell = ttk.Frame(self.frame)
            cell.grid(row=row, column=col, padx=10, pady=10)

            ttk.Label(cell, image=tk_img).pack()

            var = tk.BooleanVar()
            var.set("0")
            ttk.Checkbutton(cell, text=img_path.name, variable=var).pack()

            col += 1
            if col >= self.columns:
                col = 0
                row += 1

        self.frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def next_page(self):
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.show_page()

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.show_page()


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Uso: python3 visor.py <carpeta_de_fotos>")
        sys.exit(1)

    folder = sys.argv[1]
    root = tk.Tk()
    app = ImageBrowser(root, folder)
    root.mainloop()
