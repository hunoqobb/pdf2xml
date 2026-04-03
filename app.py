from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import xml.etree.ElementTree as ET

from pypdf import PdfReader


def pdf_to_xml(pdf_path: Path) -> Path:
    xml_path = pdf_path.with_suffix(".xml")
    reader = PdfReader(str(pdf_path))
    root = ET.Element("document")
    root.set("source", pdf_path.name)

    for page_index, page in enumerate(reader.pages, start=1):
        page_element = ET.SubElement(root, "page")
        page_element.set("number", str(page_index))
        page_text = page.extract_text() or ""
        page_element.text = page_text.strip()

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)
    return xml_path


def convert_folder_to_xml(folder_path: Path, overwrite_existing: bool) -> tuple[list[Path], int]:
    pdf_files = sorted(path for path in folder_path.iterdir() if path.is_file() and path.suffix.lower() == ".pdf")
    xml_files = []
    skipped_count = 0

    for pdf_file in pdf_files:
        xml_path = pdf_file.with_suffix(".xml")
        if xml_path.exists() and not overwrite_existing:
            skipped_count += 1
            continue
        xml_files.append(pdf_to_xml(pdf_file))

    return xml_files, skipped_count


class PdfToXmlApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.configure(bg="#eef3fb")
        self.root.title("PDF 转 XML")
        self.root.geometry("920x580")
        self.root.minsize(880, 540)
        self.root.resizable(True, True)

        self.selected_pdf = tk.StringVar()
        self.selected_folder = tk.StringVar()
        self.status_text = tk.StringVar(value="请选择单个 PDF，或选择一个文件夹进行批量转换。")
        self.configure_styles()

        container = ttk.Frame(root, style="Surface.TFrame", padding=(20, 18, 20, 18))
        container.pack(fill="both", expand=True)

        hero = ttk.Frame(container, style="Hero.TFrame", padding=(20, 16, 20, 16))
        hero.pack(fill="x")

        title = ttk.Label(hero, text="PDF 转 XML 小程序", style="Title.TLabel")
        title.pack(anchor="w")

        description = ttk.Label(
            hero,
            text="支持单个 PDF 转换，也支持整个文件夹内的 PDF 批量转换，XML 会保存在原位置并保持同名。",
            style="Subtitle.TLabel",
        )
        description.pack(anchor="w", pady=(8, 0))

        content = ttk.Frame(container, style="Surface.TFrame")
        content.pack(fill="both", expand=True, pady=(18, 0))

        file_card = ttk.LabelFrame(content, text=" 单个文件转换 ", style="Card.TLabelframe", padding=(16, 14, 16, 16))
        file_card.pack(fill="x")

        file_entry = ttk.Entry(file_card, textvariable=self.selected_pdf, state="readonly", style="Path.TEntry")
        file_entry.pack(fill="x")

        file_actions = ttk.Frame(file_card, style="CardBody.TFrame")
        file_actions.pack(fill="x", pady=(14, 0))

        browse_button = ttk.Button(file_actions, text="选择 PDF", command=self.choose_pdf, style="Secondary.TButton")
        browse_button.pack(side="left")

        convert_button = ttk.Button(file_actions, text="转换当前 PDF", command=self.convert_pdf, style="Accent.TButton")
        convert_button.pack(side="left", padx=(10, 0))

        folder_card = ttk.LabelFrame(content, text=" 文件夹批量转换 ", style="Card.TLabelframe", padding=(16, 14, 16, 16))
        folder_card.pack(fill="x", pady=(16, 0))

        folder_entry = ttk.Entry(folder_card, textvariable=self.selected_folder, state="readonly", style="Path.TEntry")
        folder_entry.pack(fill="x")

        folder_actions = ttk.Frame(folder_card, style="CardBody.TFrame")
        folder_actions.pack(fill="x", pady=(14, 0))

        folder_button = ttk.Button(folder_actions, text="选择文件夹", command=self.choose_folder, style="Secondary.TButton")
        folder_button.pack(side="left")

        convert_folder_button = ttk.Button(folder_actions, text="批量转换 PDF", command=self.convert_folder, style="Accent.TButton")
        convert_folder_button.pack(side="left", padx=(10, 0))

        status_panel = ttk.Frame(content, style="Status.TFrame", padding=(16, 12, 16, 12))
        status_panel.pack(fill="x", pady=(16, 0))

        status_caption = ttk.Label(status_panel, text="当前状态", style="StatusCaption.TLabel")
        status_caption.pack(anchor="w")

        status_label = ttk.Label(status_panel, textvariable=self.status_text, style="Status.TLabel", wraplength=820)
        status_label.pack(anchor="w", pady=(6, 0))

        self.brand_label = tk.Label(
            self.root,
            text="© 奋 青",
            font=("Microsoft YaHei UI", 9),
            fg="#7a8699",
            bg="#eef3fb",
            padx=0,
            pady=0,
        )

        self.root.update_idletasks()
        self.center_window()
        self.position_brand_mark()

    def configure_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Surface.TFrame", background="#eef3fb")
        style.configure("Hero.TFrame", background="#5f88cf")
        style.configure("Title.TLabel", background="#5f88cf", foreground="#ffffff", font=("Microsoft YaHei UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background="#5f88cf", foreground="#eef4ff", font=("Microsoft YaHei UI", 10))
        style.configure("Card.TLabelframe", background="#ffffff", borderwidth=1, relief="solid")
        style.configure("Card.TLabelframe.Label", background="#ffffff", foreground="#24406f", font=("Microsoft YaHei UI", 10, "bold"))
        style.configure("CardBody.TFrame", background="#ffffff")
        style.configure("Path.TEntry", fieldbackground="#f7f9fc", foreground="#1f2937", padding=8)
        style.configure("Secondary.TButton", font=("Microsoft YaHei UI", 10), padding=(14, 10))
        style.configure("Accent.TButton", font=("Microsoft YaHei UI", 10, "bold"), padding=(16, 10))
        style.map("Accent.TButton", background=[("active", "#5a84ca"), ("!disabled", "#6a93d9")], foreground=[("!disabled", "#ffffff")])
        style.map("Secondary.TButton", background=[("active", "#d9e4f7"), ("!disabled", "#edf2fb")], foreground=[("!disabled", "#24406f")])
        style.configure("Status.TFrame", background="#e8f1ff")
        style.configure("StatusCaption.TLabel", background="#e8f1ff", foreground="#325a9c", font=("Microsoft YaHei UI", 9, "bold"))
        style.configure("Status.TLabel", background="#e8f1ff", foreground="#1f4f99", font=("Microsoft YaHei UI", 10))

    def center_window(self) -> None:
        self.root.update_idletasks()
        window_width = self.root.winfo_width()
        window_height = self.root.winfo_height()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        position_x = (screen_width - window_width) // 2
        position_y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{position_x}+{position_y}")

    def position_brand_mark(self) -> None:
        self.brand_label.place(relx=1.0, rely=1.0, x=-22, y=-14, anchor="se")

    def choose_pdf(self) -> None:
        file_path = filedialog.askopenfilename(
            title="选择 PDF 文件",
            filetypes=[("PDF 文件", "*.pdf")],
        )
        if file_path:
            self.selected_pdf.set(file_path)
            self.status_text.set("已选择文件，可以开始转换。")

    def choose_folder(self) -> None:
        folder_path = filedialog.askdirectory(title="选择包含 PDF 的文件夹")
        if folder_path:
            self.selected_folder.set(folder_path)
            self.status_text.set("已选择文件夹，可以开始批量转换。")

    def convert_pdf(self) -> None:
        pdf_path_text = self.selected_pdf.get().strip()
        if not pdf_path_text:
            messagebox.showwarning("提示", "请先选择一个 PDF 文件。")
            return

        pdf_path = Path(pdf_path_text)
        if not pdf_path.exists():
            messagebox.showerror("错误", "所选 PDF 文件不存在。")
            self.status_text.set("文件不存在，请重新选择。")
            return

        target_xml_path = pdf_path.with_suffix(".xml")
        if target_xml_path.exists():
            overwrite_existing = messagebox.askyesno(
                "检测到同名 XML",
                f"已存在同名 XML 文件：\n{target_xml_path.name}\n是否替换？",
            )
            if not overwrite_existing:
                self.status_text.set("已取消转换，未替换现有 XML 文件。")
                return

        try:
            xml_path = pdf_to_xml(pdf_path)
        except Exception as error:
            messagebox.showerror("转换失败", f"转换时出现错误：\n{error}")
            self.status_text.set("转换失败，请检查 PDF 文件是否可读取。")
            return

        messagebox.showinfo("转换完成", f"XML 已保存到：\n{xml_path}")
        self.status_text.set(f"转换完成：{xml_path.name}")

    def convert_folder(self) -> None:
        folder_path_text = self.selected_folder.get().strip()
        if not folder_path_text:
            messagebox.showwarning("提示", "请先选择一个文件夹。")
            return

        folder_path = Path(folder_path_text)
        if not folder_path.exists() or not folder_path.is_dir():
            messagebox.showerror("错误", "所选文件夹不存在。")
            self.status_text.set("文件夹不存在，请重新选择。")
            return

        pdf_files = [path for path in folder_path.iterdir() if path.is_file() and path.suffix.lower() == ".pdf"]
        if not pdf_files:
            messagebox.showwarning("提示", "该文件夹内没有 PDF 文件。")
            self.status_text.set("未找到可转换的 PDF 文件。")
            return

        existing_xml_files = [path.with_suffix(".xml") for path in pdf_files if path.with_suffix(".xml").exists()]
        overwrite_existing = True
        if existing_xml_files:
            overwrite_existing = messagebox.askyesno(
                "检测到同名 XML",
                f"文件夹内已有 {len(existing_xml_files)} 个同名 XML 文件，是否替换？\n选择“否”将跳过这些已存在的 XML 文件。",
            )

        try:
            xml_files, skipped_count = convert_folder_to_xml(folder_path, overwrite_existing)
        except Exception as error:
            messagebox.showerror("批量转换失败", f"转换时出现错误：\n{error}")
            self.status_text.set("批量转换失败，请检查文件夹中的 PDF 文件。")
            return

        if skipped_count > 0:
            messagebox.showinfo("批量转换完成", f"已生成 {len(xml_files)} 个 XML，跳过 {skipped_count} 个已存在 XML。")
            self.status_text.set(f"批量转换完成：生成 {len(xml_files)}，跳过 {skipped_count}。")
            return

        messagebox.showinfo("批量转换完成", f"共转换 {len(xml_files)} 个 PDF 文件。")
        self.status_text.set(f"批量转换完成：共生成 {len(xml_files)} 个 XML 文件。")


def main() -> None:
    root = tk.Tk()
    PdfToXmlApp(root)
    if len(sys.argv) > 1 and sys.argv[1] == "--self-check":
        root.after(300, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
