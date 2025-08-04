import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox
from utils import pdf_utils
from pdf2docx import Converter
from docx2pdf import convert as docx2pdf_convert
from PIL import Image
import os

def merge_pdfs():
    files = list(filedialog.askopenfilenames(
        title="Select PDF files to merge",
        filetypes=[("PDF files", "*.pdf")]
    ))
    if not files or len(files) < 2:
        messagebox.showwarning("Warning", "Please select at least two PDF files.")
        return
    save_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF file", "*.pdf")]
    )
    if not save_path:
        return
    try:
        pdf_utils.merge_pdfs(files, save_path)
        messagebox.showinfo("Success", f"PDFs merged and saved to:\n{save_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to merge PDFs:\n{str(e)}")

def split_pdf():
    file = filedialog.askopenfilename(title="📂 Select PDF to split", filetypes=[("PDF files", "*.pdf")])
    if not file:
        return

    range_window = ttk.Toplevel()
    range_window.title("✨ PDF Splitter Options ✨")
    range_window.geometry("450x350")

    # Container frame with padding inside the toplevel window
    container = ttk.Frame(range_window, padding=20)
    container.pack(fill="both", expand=True)

    ttk.Label(container, text="📄 PDF Splitter", font=("Helvetica", 16, "bold")).pack(pady=10)

    mode_var = ttk.StringVar(value="combined")

    mode_frame = ttk.Frame(container)
    mode_frame.pack(pady=10, fill="x")

    ttk.Label(mode_frame, text="🔧 Choose split mode:", font=("Helvetica", 12, "bold")).pack(anchor="w")

    ttk.Radiobutton(mode_frame, text="📌 Combine page ranges into 1 file", variable=mode_var, value="combined").pack(anchor="w")
    ttk.Radiobutton(mode_frame, text="📁 Split each range into a separate file", variable=mode_var, value="separate").pack(anchor="w")
    ttk.Radiobutton(mode_frame, text="🌗 Split into even/odd pages", variable=mode_var, value="even_odd").pack(anchor="w")

    range_label = ttk.Label(container, text="✍️ Page Ranges (e.g. 1-3,5):", font=("Helvetica", 11))
    range_entry = ttk.Entry(container, width=40, font=("Helvetica", 11))

    def update_range_entry(*args):
        if mode_var.get() == "even_odd":
            range_label.pack_forget()
            range_entry.pack_forget()
        else:
            range_label.pack(pady=5)
            range_entry.pack()

    mode_var.trace_add("write", update_range_entry)
    update_range_entry()

    def on_confirm():
        mode = mode_var.get()
        page_ranges = range_entry.get()
        save_dir = filedialog.askdirectory(title="📁 Select output folder")
        if not save_dir:
            range_window.destroy()
            return

        try:
            if mode == "combined":
                pdf_utils.split_by_combined_ranges(file, save_dir, page_ranges)
            elif mode == "separate":
                pdf_utils.split_ranges_to_files(file, save_dir, page_ranges)
            elif mode == "even_odd":
                pdf_utils.split_even_odd(file, save_dir)

            messagebox.showinfo("✅ Success", "PDF split completed successfully!")
        except Exception as e:
            messagebox.showerror("❌ Error", f"Failed to split PDF:\n{str(e)}")
        range_window.destroy()

    ttk.Button(container, text="🚀 Split PDF", command=on_confirm, bootstyle=PRIMARY, padding=15).pack(pady=15)


def pdf_to_word():
    pdf_path = filedialog.askopenfilename(title="Select PDF", filetypes=[("PDF files", "*.pdf")])
    if not pdf_path:
        return
    word_path = filedialog.asksaveasfilename(defaultextension=".docx", filetypes=[("Word files", "*.docx")])
    if not word_path:
        return
    try:
        cv = Converter(pdf_path)
        cv.convert(word_path, start=0, end=None)
        cv.close()
        messagebox.showinfo("Success", "PDF converted to Word successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Conversion failed:\n{e}")

def word_to_pdf():
    word_path = filedialog.askopenfilename(title="Select Word document", filetypes=[("Word files", "*.docx")])
    if not word_path:
        return
    pdf_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
    if not pdf_path:
        return
    try:
        docx2pdf_convert(word_path, pdf_path)
        messagebox.showinfo("Success", "Word converted to PDF successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Conversion failed:\n{e}")


def images_to_pdf():
    image_paths = filedialog.askopenfilenames(title="Select images to convert to PDF",
                                              filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
    if not image_paths:
        return
    save_path = filedialog.asksaveasfilename(defaultextension=".pdf",
                                            filetypes=[("PDF file", "*.pdf")])
    if not save_path:
        return
    try:
        image_list = []
        for img_path in image_paths:
            img = Image.open(img_path)
            if img.mode != "RGB":
                img = img.convert("RGB")
            image_list.append(img)
        if len(image_list) == 0:
            messagebox.showwarning("Warning", "No valid images selected")
            return
        first_img = image_list.pop(0)
        first_img.save(save_path, save_all=True, append_images=image_list)
        messagebox.showinfo("Success", f"Images saved as PDF to:\n{save_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to convert images to PDF:\n{e}")

# --- Main Window ---
app = ttk.Window(title="📄 PDF Wizard Tool", themename="superhero")
app.state('zoomed')  # Opens fullscreen (maximized)
app.iconbitmap(r"C:\Users\CIU International\Desktop\Nima\PDF_Tool\pdf_tool\icon.ico")

ttk.Label(app, text="📄 PDF Wizard Tool", font=("Helvetica", 26, "bold")).pack(pady=40)

btn_opts = {
    "bootstyle": INFO,
    "width": 50,
    "padding": (20, 20),
}
ttk.Button(app, text="📎 Merge PDFs", command=merge_pdfs, **btn_opts).pack(pady=20)
ttk.Button(app, text="✂️ Split PDF", command=split_pdf, **btn_opts).pack(pady=20)
ttk.Button(app, text="📄➡️📝 Convert PDF to Word", command=pdf_to_word, **btn_opts).pack(pady=20)
ttk.Button(app, text="📝➡️📄 Convert Word to PDF", command=word_to_pdf, **btn_opts).pack(pady=20)
ttk.Button(app, text="🖼️➡️📄 Convert Images to PDF", command=images_to_pdf, **btn_opts).pack(pady=20)

ttk.Label(app, text="Made with ❤️ by Nima", font=("Arial", 14), foreground="#ddd").pack(side="bottom", pady=30)

app.mainloop()

