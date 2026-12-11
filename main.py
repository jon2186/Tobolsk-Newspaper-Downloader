import math
import os
import re
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin, unquote
import xml.etree.ElementTree as ET

import requests
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

APP_TITLE = "Tobolsk Newspaper Downloader"
DEFAULT_ISSUE_URL = "https://www.prlib.ru/item/374223"
KNOWN_1894_DZI = [
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261123_doc1_849036A6-DE47-43E8-8FE9-CF364A2B3993.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261124_doc1_386420B9-3B3E-4537-BF4C-FF10EC503457.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261125_doc1_2C4C3BC9-8ED8-4D54-BAF0-7A1E6C092C3A.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261126_doc1_7DBC19A7-FD61-4998-AEEA-ACBCB7F2F7EE.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261127_doc1_816CA98E-4403-483E-BF01-329BAE4DE7D7.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261128_doc1_9678B086-FAE2-4ACC-B601-F9226E538B2F.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261129_doc1_37BDC2ED-FE05-4F5B-9318-467E1193D037.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261130_doc1_8DCDFBF7-173D-456F-96E5-3822828FAD5C.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261131_doc1_09E954CD-DA0A-4647-95E8-0958EC14357D.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261132_doc1_2B6B4457-84C5-4D82-9810-4D73F8BAB752.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261133_doc1_3D249180-A201-4598-A641-1885C310FEDF.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261134_doc1_BBB28901-B5D3-4D6C-B4E1-AD7E60DE8101.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261135_doc1_7363EBCE-DB4C-4FB4-9262-BBF13DDEAFC9.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261136_doc1_420719D1-ECCA-4FC9-BDA7-89F510C6802A.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261137_doc1_F3AB5A36-AD38-47B6-AABE-A3C1B741BEB3.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261138_doc1_218A2645-88ED-4B0A-8BFB-EA3FE36BCAFC.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261139_doc1_BC2BA8F7-F5A5-4D33-B02C-91B20219A453.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261140_doc1_70E7635D-9912-4FBC-8011-52192A7C3EBF.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261141_doc1_D7803432-6FA8-4643-9E29-61B62CFFB55A.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261142_doc1_4E97B553-62C0-40D2-A7DC-B2560C3EEAD7.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261143_doc1_4ED71CB1-DC5A-47AB-AABF-CB01BFC3749B.tiff.dzi",
    "https://content.prlib.ru/fcgi-bin/iipsrv.fcgi?DeepZoom=/var/data/scans/public/BEC38CC8-0C90-4A50-BF86-2D1A1DF3E192/4261122/4261144_doc1_99521780-03A9-43BB-BEFB-83F0E0DAD917.tiff.dzi",
]

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) TobolskNewspaperDownloader/1.0"}

def fetch(url, timeout=60):
    last = None
    for attempt in range(5):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout)
            r.raise_for_status()
            return r.content
        except Exception as exc:
            last = exc
            time.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"Не удалось скачать:\n{url}\n{last}")

def extract_dzi_urls(issue_url):
    """Best-effort discovery from item page source. If site hides links in JS, user can paste DZI URLs."""
    html = fetch(issue_url).decode("utf-8", errors="ignore")
    found = set()
    # Absolute and HTML-escaped DeepZoom descriptors
    for match in re.findall(r'https?://[^"\'<>\\\s]+?\.tiff\.dzi', html, flags=re.I):
        found.add(match.replace("&amp;", "&").replace("\\/", "/"))
    # Some pages expose path fragments rather than absolute URLs
    for match in re.findall(r'(/fcgi-bin/iipsrv\.fcgi\?DeepZoom=[^"\'<>\\\s]+?\.tiff\.dzi)', html, flags=re.I):
        found.add("https://content.prlib.ru" + match.replace("&amp;", "&").replace("\\/", "/"))
    # Decode common escaped URL encodings once
    decoded = set()
    for u in found:
        decoded.add(unquote(u).replace("&amp;", "&"))
    return sorted(decoded)

def parse_dzi_text(text):
    """Extract unique DZI URLs from pasted text or a downloaded dzi_urls.txt file."""
    found = {}
    # Accept one URL per line, copied browser output, or text containing URLs.
    candidates = re.findall(r'https?://[^\s\"\'<>]+', text, flags=re.I)
    for candidate in candidates:
        candidate = candidate.rstrip(",;)]}")
        candidate = candidate.replace("&amp;", "&")
        try:
            from urllib.parse import urlparse, parse_qs
            parsed = urlparse(candidate)
            if not parsed.hostname or not parsed.hostname.endswith("prlib.ru"):
                continue
            if not parsed.path.endswith("iipsrv.fcgi"):
                continue
            deepzoom = parse_qs(parsed.query).get("DeepZoom", [""])[0]
            if deepzoom.lower().endswith(".tiff.dzi"):
                found.setdefault(deepzoom, candidate)
        except Exception:
            continue
    return list(found.values())

def parse_dzi(dzi_url):
    root = ET.fromstring(fetch(dzi_url))
    size = root.find("{*}Size")
    if size is None:
        raise RuntimeError("В DZI-описании отсутствует элемент Size.")
    width = int(size.attrib["Width"])
    height = int(size.attrib["Height"])
    tile_size = int(root.attrib.get("TileSize", "256"))
    fmt = root.attrib.get("Format", "jpg")
    level = math.ceil(math.log2(max(width, height)))
    cols = math.ceil(width / tile_size)
    rows = math.ceil(height / tile_size)
    # DZI URL has DeepZoom=<source>.tiff.dzi; tiles use the same source plus _files/...
    prefix = dzi_url.rsplit(".dzi", 1)[0]
    return width, height, tile_size, fmt, level, cols, rows, prefix

class App:
    def __init__(self, root):
        self.root = root
        root.title(APP_TITLE)
        root.geometry("790x650")
        root.minsize(680, 500)
        self.events = queue.Queue()
        self.busy = False

        ttk.Label(root, text=APP_TITLE, font=("Segoe UI", 16, "bold")).pack(pady=(14, 4))
        ttk.Label(root, text="Загрузка выпусков с совместимым Deep Zoom-просмотрщиком").pack()

        ttk.Label(root, text="Ссылки на страницы выпусков (по одной на строку):").pack(anchor="w", padx=18, pady=(16, 3))
        self.issues = tk.Text(root, height=4, wrap="word")
        self.issues.pack(fill="x", padx=18)
        self.issues.insert("1.0", DEFAULT_ISSUE_URL)

        row = ttk.Frame(root)
        row.pack(fill="x", padx=18, pady=8)
        ttk.Button(row, text="Вставить пример 1894 года", command=self.insert_example).pack(side="left")
        ttk.Button(row, text="Очистить", command=lambda: self.issues.delete("1.0", "end")).pack(side="left", padx=8)

        ttk.Label(root, text="Список DZI-ссылок (можно вставить Ctrl+V или загрузить dzi_urls.txt):").pack(anchor="w", padx=18, pady=(8, 3))
        dzi_frame = ttk.Frame(root)
        dzi_frame.pack(fill="both", expand=True, padx=18)
        self.dzi_text = tk.Text(dzi_frame, height=6, wrap="word", undo=True)
        dzi_scroll = ttk.Scrollbar(dzi_frame, orient="vertical", command=self.dzi_text.yview)
        self.dzi_text.configure(yscrollcommand=dzi_scroll.set)
        self.dzi_text.pack(side="left", fill="both", expand=True)
        dzi_scroll.pack(side="right", fill="y")
        # Clipboard support for both text areas: Ctrl+V, Shift+Insert and right-click menu.
        self.install_text_editing(self.issues)
        self.install_text_editing(self.dzi_text)

        dzi_buttons = ttk.Frame(root)
        dzi_buttons.pack(fill="x", padx=18, pady=(5, 0))
        ttk.Button(dzi_buttons, text="Загрузить dzi_urls.txt", command=self.load_dzi_file).pack(side="left")
        ttk.Button(dzi_buttons, text="Вставить из буфера обмена", command=lambda: self.paste_into(self.dzi_text)).pack(side="left", padx=8)
        ttk.Button(dzi_buttons, text="Очистить DZI", command=lambda: self.dzi_text.delete("1.0", "end")).pack(side="left")

        row2 = ttk.Frame(root)
        row2.pack(fill="x", padx=18, pady=12)
        self.start_btn = ttk.Button(row2, text="Выбрать папку и скачать", command=self.start)
        self.start_btn.pack(side="left")
        ttk.Button(row2, text="Открыть сайт Президентской библиотеки", command=lambda: os.startfile("https://www.prlib.ru/")).pack(side="left", padx=8)

        self.status = tk.StringVar(value="Готово. Укажите ссылку на выпуск.")
        ttk.Label(root, textvariable=self.status, wraplength=740).pack(anchor="w", padx=18, pady=(8, 4))
        self.progress = ttk.Progressbar(root, maximum=100, mode="determinate")
        self.progress.pack(fill="x", padx=18, pady=6)
        ttk.Label(root, text="Примечание: некоторые выпуски могут требовать ручной вставки DZI-ссылок из Network/DevTools.").pack(anchor="w", padx=18, pady=8)
        root.after(150, self.poll)

    def paste_into(self, widget, event=None):
        try:
            content = self.root.clipboard_get()
            if content:
                widget.insert("insert", content)
                self.status.set("Текст вставлен из буфера обмена.")
        except tk.TclError:
            self.status.set("Буфер обмена пуст или содержит неподдерживаемые данные.")
        return "break"

    def focused_text_widget(self):
        widget = self.root.focus_get()
        if widget in (self.issues, self.dzi_text):
            return widget
        return None

    def handle_ctrl_v(self, event=None):
        widget = self.focused_text_widget()
        if widget is not None:
            return self.paste_into(widget, event)
        return None

    def handle_shift_insert(self, event=None):
        widget = self.focused_text_widget()
        if widget is not None:
            return self.paste_into(widget, event)
        return None

    def handle_ctrl_v_fallback(self, event=None):
        # Fallback for Windows layouts/Tk versions where the virtual key
        # sequence differs: Ctrl modifier is bit 0x4 and the V key is keysym 'v'.
        if event is None or str(getattr(event, "keysym", "")).lower() != "v":
            return None
        if not (getattr(event, "state", 0) & 0x4):
            return None
        widget = self.focused_text_widget()
        if widget is not None:
            return self.paste_into(widget, event)
        return None

    def install_text_editing(self, widget):
        # Keyboard shortcuts are handled globally below because some Windows
        # Tkinter builds do not deliver <Control-v> reliably to an individual Text.
        if not getattr(self, "_global_paste_binding_installed", False):
            self.root.bind_all("<Control-KeyPress-v>", self.handle_ctrl_v, add="+")
            self.root.bind_all("<Control-KeyPress-V>", self.handle_ctrl_v, add="+")
            self.root.bind_all("<Shift-Insert>", self.handle_shift_insert, add="+")
            self.root.bind_all("<KeyPress>", self.handle_ctrl_v_fallback, add="+")
            self._global_paste_binding_installed = True

        # Native-looking right-click menu.
        menu = tk.Menu(widget, tearoff=0)
        menu.add_command(label="Вырезать", command=lambda w=widget: w.event_generate("<<Cut>>"))
        menu.add_command(label="Копировать", command=lambda w=widget: w.event_generate("<<Copy>>"))
        menu.add_command(label="Вставить", command=lambda w=widget: self.paste_into(w))
        menu.add_separator()
        menu.add_command(label="Выделить всё", command=lambda w=widget: (
            w.tag_add("sel", "1.0", "end-1c") if isinstance(w, tk.Text) else None
        ))

        def show_context_menu(event):
            widget.focus_set()
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()
            return "break"

        widget.bind("<Button-3>", show_context_menu)
        # Some touchpads send Button-2 for the secondary click.
        widget.bind("<Button-2>", show_context_menu)

    def load_dzi_file(self):
        filename = filedialog.askopenfilename(
            title="Выберите файл со ссылками DZI",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        if not filename:
            return
        try:
            content = Path(filename).read_text(encoding="utf-8-sig")
            urls = parse_dzi_text(content)
            if not urls:
                messagebox.showwarning(APP_TITLE, "В файле не найдены подходящие адреса .tiff.dzi.")
                return
            self.dzi_text.delete("1.0", "end")
            self.dzi_text.insert("1.0", "\n".join(urls))
            self.status.set(f"Загружено уникальных DZI-ссылок: {len(urls)}")
        except Exception as exc:
            messagebox.showerror(APP_TITLE, f"Не удалось прочитать файл:\n{exc}")

    def insert_example(self):
        self.issues.delete("1.0", "end")
        self.dzi_text.delete("1.0", "end")
        self.dzi_text.insert("1.0", "\n".join(KNOWN_1894_DZI))

    def start(self):
        if self.busy:
            return
        issue_urls = [x.strip() for x in self.issues.get("1.0", "end").splitlines() if x.strip()]
        manual_dzi = parse_dzi_text(self.dzi_text.get("1.0", "end"))
        if not issue_urls and not manual_dzi:
            messagebox.showwarning(APP_TITLE, "Введите ссылку на выпуск или вставьте/загрузите список DZI-ссылок.")
            return
        folder = filedialog.askdirectory(title="Куда сохранить выпуски?")
        if not folder:
            return
        self.output = Path(folder)
        self.busy = True
        self.start_btn.config(state="disabled")
        self.progress["value"] = 0
        threading.Thread(target=self.worker, args=(issue_urls, manual_dzi), daemon=True).start()

    def emit(self, msg, pct=None, kind="INFO"):
        self.events.put((kind, msg, pct))

    def worker(self, issue_urls, manual_dzi):
        try:
            issue_sets = []
            if manual_dzi:
                issue_sets.append(("Выпуск (DZI вручную)", manual_dzi))
                issue_urls = []  # Explicit DZI list takes precedence over item-page URLs.
            for idx, url in enumerate(issue_urls, 1):
                self.emit(f"Ищу цифровые страницы: выпуск {idx}/{len(issue_urls)}")
                try:
                    urls = extract_dzi_urls(url)
                except Exception:
                    urls = []
                if urls:
                    issue_sets.append((f"Выпуск_{idx:02d}", urls))
                elif not manual_dzi:
                    raise RuntimeError(
                        "Не удалось автоматически найти DZI-ссылки на странице:\n" + url +
                        "\n\nОткройте просмотрщик этого выпуска, найдите запросы *.dzi во вкладке Network "
                        "инструментов разработчика и вставьте их в поле DZI-ссылок."
                    )
            total_issues = len(issue_sets)
            for issue_index, (name, urls) in enumerate(issue_sets, 1):
                safe_name = re.sub(r"[^A-Za-zА-Яа-яЁё0-9._-]+", "_", name).strip("_") or f"Issue_{issue_index}"
                issue_dir = self.output / safe_name
                issue_dir.mkdir(parents=True, exist_ok=True)
                page_images = []
                for page_no, dzi in enumerate(urls, 1):
                    self.emit(f"{safe_name}: описание страницы {page_no}/{len(urls)}")
                    w, h, tile_size, fmt, level, cols, rows, prefix = parse_dzi(dzi)
                    tile_dir = issue_dir / f"page_{page_no:03d}_tiles"
                    tile_dir.mkdir(exist_ok=True)
                    jobs = []
                    for y in range(rows):
                        for x in range(cols):
                            tile_url = prefix + f"_files/{level}/{x}_{y}.{fmt}"
                            tile_file = tile_dir / f"{x}_{y}.{fmt}"
                            jobs.append((tile_url, tile_file, x, y))
                    self.emit(f"{safe_name}: страница {page_no}/{len(urls)} — {len(jobs)} фрагментов")
                    with ThreadPoolExecutor(max_workers=4) as pool:
                        futures = {pool.submit(self.download_tile, u, p): (x, y) for u, p, x, y in jobs}
                        done = 0
                        for future in as_completed(futures):
                            future.result()
                            done += 1
                            pct = ((issue_index - 1) + (page_no - 1 + done / len(jobs)) / max(1, len(urls))) / max(1, total_issues) * 95
                            if done % 4 == 0 or done == len(jobs):
                                self.emit(f"{safe_name}: страница {page_no}/{len(urls)} — {done}/{len(jobs)}", pct)
                    image_path = issue_dir / f"page_{page_no:03d}.jpg"
                    self.stitch(tile_dir, image_path, w, h, cols, rows, tile_size, fmt)
                    page_images.append(image_path)
                pdf_path = issue_dir / f"{safe_name}.pdf"
                self.make_pdf(page_images, pdf_path)
                self.emit(f"Готово: {pdf_path}", issue_index / total_issues * 100)
            self.emit("Все выбранные выпуски обработаны.", 100, "DONE")
        except Exception as exc:
            self.emit(str(exc), None, "ERROR")

    def download_tile(self, url, path):
        if path.exists() and path.stat().st_size > 100:
            try:
                with Image.open(path) as im:
                    im.verify()
                return
            except Exception:
                path.unlink(missing_ok=True)
        data = fetch(url, timeout=90)
        path.write_bytes(data)
        with Image.open(path) as im:
            im.verify()

    def stitch(self, tile_dir, out_path, width, height, cols, rows, tile_size, fmt):
        result = Image.new("RGB", (width, height), "white")
        for y in range(rows):
            for x in range(cols):
                path = tile_dir / f"{x}_{y}.{fmt}"
                with Image.open(path) as tile:
                    tile = tile.convert("RGB")
                    left, top = x * tile_size, y * tile_size
                    cw, ch = min(tile.width, width-left), min(tile.height, height-top)
                    if cw > 0 and ch > 0:
                        result.paste(tile.crop((0, 0, cw, ch)), (left, top))
        result.save(out_path, "JPEG", quality=96, subsampling=0)

    def make_pdf(self, files, out_path):
        pdf = canvas.Canvas(str(out_path), pagesize=(1, 1), pageCompression=1)
        for file in files:
            with Image.open(file) as im:
                w, h = im.size
            pdf.setPageSize((w, h))
            pdf.drawImage(ImageReader(str(file)), 0, 0, width=w, height=h)
            pdf.showPage()
        pdf.save()

    def poll(self):
        try:
            while True:
                kind, msg, pct = self.events.get_nowait()
                self.status.set(msg)
                if pct is not None:
                    self.progress["value"] = pct
                if kind in ("DONE", "ERROR"):
                    self.busy = False
                    self.start_btn.config(state="normal")
                    if kind == "DONE":
                        messagebox.showinfo(APP_TITLE, msg)
                    else:
                        messagebox.showerror(APP_TITLE, msg)
        except queue.Empty:
            pass
        self.root.after(150, self.poll)

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
