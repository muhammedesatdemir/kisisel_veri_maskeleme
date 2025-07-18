#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kişisel Veri Maskeleme Aracı
Cumhurbaşkanlığı İletişim Başkanlığı
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import re
from typing import Dict, List, Tuple, Optional
import time

# Kendi modüllerimizi import et
from file_processors import get_file_processor, is_supported_file
from data_detector import create_masker, get_supported_data_types

class DataMaskerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Kişisel Veri Maskeleme Aracı")
        self.root.geometry("1100x630")
        self.root.resizable(True, True)
        self.root.minsize(900, 600)
        
        # Renk paleti (Cumhurbaşkanlığı kurumsal kimlik)
        self.colors = {
            'bg_main': '#161013',      # eggplant-900
            'text_primary': '#e3dadf',  # eggplant-100
            'text_secondary': '#c8b6c0', # eggplant-200
            'button_primary': '#FE1616', # red-DEFAULT
            'button_secondary': '#2a1f25' # eggplant-800
        }
        
        # Seçilen dosya yolu
        self.selected_file_path = tk.StringVar()
        self.output_path = tk.StringVar()
        
        # Seçilen veri türleri
        self.selected_data_types = {
            'tckn': tk.BooleanVar(value=True),
            'iban': tk.BooleanVar(value=True),
            'phone': tk.BooleanVar(value=True),
            'email': tk.BooleanVar(value=True)
        }
        
        # İlerleme değişkeni
        self.progress_var = tk.DoubleVar()
        
        self.setup_ui()
        
    def setup_ui(self):
        """Ana UI bileşenlerini oluştur"""
        self.root.configure(bg=self.colors['bg_main'])
        
        # Ana container
        container = tk.Frame(self.root, bg=self.colors['bg_main'])
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        self.create_header(container)
        
        # Ana içerik alanı (iki sütunlu)
        content_frame = tk.Frame(container, bg=self.colors['bg_main'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        left_frame = tk.Frame(content_frame, bg=self.colors['bg_main'], width=400)
        right_frame = tk.Frame(content_frame, bg=self.colors['bg_main'])
        
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        left_frame.pack_propagate(False) # Sol frame'in boyutunu koru

        # Sol Sütun
        self.create_file_selection(left_frame)
        self.create_data_type_selection(left_frame)
        
        # Sağ Sütun
        self.create_output_selection(right_frame)
        self.create_masking_button(right_frame)
        self.create_progress_section(right_frame)
        self.create_status_section(right_frame)
        
    def create_header(self, parent):
        """Header bölümünü oluştur"""
        header_frame = tk.Frame(parent, bg=self.colors['bg_main'])
        header_frame.pack(fill=tk.X, pady=(10, 20))
        
        # Başlık
        title_label = tk.Label(
            header_frame,
            text="Kişisel Veri Maskeleme Aracı",
            font=("Arial", 22, "bold"),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_main']
        )
        title_label.pack()
        
        # Alt başlık
        subtitle_label = tk.Label(
            header_frame,
            text="Cumhurbaşkanlığı İletişim Başkanlığı",
            font=("Arial", 14),
            fg=self.colors['text_secondary'],
            bg=self.colors['bg_main']
        )
        subtitle_label.pack()
        
    def create_file_selection(self, parent):
        """Dosya seçim bölümünü oluştur"""
        file_frame = tk.LabelFrame(
            parent,
            text="Dosya Seçimi",
            font=("Arial", 12, "bold"),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_main'],
            relief=tk.GROOVE,
            bd=2
        )
        file_frame.pack(fill=tk.X, pady=(0, 15), anchor='n')
        
        # Dosya yolu gösterimi
        path_frame = tk.Frame(file_frame, bg=self.colors['bg_main'])
        path_frame.pack(fill=tk.X, padx=10, pady=10)
        
        path_label = tk.Label(
            path_frame,
            text="Seçilen Dosya:",
            font=("Arial", 10),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_main']
        )
        path_label.pack(anchor=tk.W)
        
        path_entry = tk.Entry(
            path_frame,
            textvariable=self.selected_file_path,
            font=("Arial", 10),
            bg=self.colors['button_secondary'],
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            state='readonly'
        )
        path_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Gözat butonu
        browse_button = tk.Button(
            path_frame,
            text="Gözat",
            command=self.browse_file,
            font=("Arial", 10, "bold"),
            bg=self.colors['button_primary'],
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            padx=20
        )
        browse_button.pack(pady=(10, 0))
        
    def create_data_type_selection(self, parent):
        """Veri türü seçim bölümünü oluştur"""
        data_frame = tk.LabelFrame(
            parent,
            text="Maskelemek İstenen Veri Türleri",
            font=("Arial", 12, "bold"),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_main'],
            relief=tk.GROOVE,
            bd=2
        )
        data_frame.pack(fill=tk.X, pady=(0, 15), anchor='n')
        
        # Checkbox'lar
        checkbox_frame = tk.Frame(data_frame, bg=self.colors['bg_main'])
        checkbox_frame.pack(fill=tk.X, padx=10, pady=10)
        
        data_types = [
            ("TC Kimlik Numarası", 'tckn'),
            ("IBAN", 'iban'),
            ("Telefon Numarası", 'phone'),
            ("E-posta Adresi", 'email')
        ]
        
        for text, var_name in data_types:
            cb = tk.Checkbutton(
                checkbox_frame,
                text=text,
                variable=self.selected_data_types[var_name],
                font=("Arial", 10),
                fg=self.colors['text_primary'],
                bg=self.colors['bg_main'],
                selectcolor=self.colors['button_secondary'],
                activebackground=self.colors['bg_main'],
                activeforeground=self.colors['text_primary']
            )
            cb.pack(anchor=tk.W, pady=2)
            
    def create_masking_button(self, parent):
        """Maskeleme butonunu oluştur"""
        button_frame = tk.Frame(parent, bg=self.colors['bg_main'])
        button_frame.pack(fill=tk.X, pady=(10, 15))
        
        mask_button = tk.Button(
            button_frame,
            text="MASKELE",
            command=self.start_masking,
            font=("Arial", 14, "bold"),
            bg=self.colors['button_primary'],
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            padx=40,
            pady=10
        )
        mask_button.pack()
        
    def create_progress_section(self, parent):
        """İlerleme çubuğu bölümünü oluştur"""
        progress_frame = tk.LabelFrame(
            parent,
            text="İşlem Durumu",
            font=("Arial", 12, "bold"),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_main'],
            relief=tk.GROOVE,
            bd=2
        )
        progress_frame.pack(fill=tk.X, pady=(0, 15))
        
        # İlerleme çubuğu
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            length=300
        )
        self.progress_bar.pack(fill=tk.X, expand=True, padx=10, pady=10)
        
    def create_status_section(self, parent):
        """Durum mesaj alanını oluştur"""
        status_frame = tk.LabelFrame(
            parent,
            text="Durum Mesajları",
            font=("Arial", 12, "bold"),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_main'],
            relief=tk.GROOVE,
            bd=2
        )
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Durum metin alanı
        self.status_text = tk.Text(
            status_frame,
            height=8,
            width=65,
            font=("Arial", 10),
            bg=self.colors['button_secondary'],
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            wrap=tk.WORD
        )
        self.status_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(self.status_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.status_text.yview)
        
    def create_output_selection(self, parent):
        """Çıktı seçim bölümünü oluştur"""
        output_frame = tk.LabelFrame(
            parent,
            text="Çıktı Klasörü Seçimi (Zorunlu)",
            font=("Arial", 12, "bold"),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_main'],
            relief=tk.GROOVE,
            bd=2
        )
        output_frame.pack(fill=tk.X, pady=(0, 15), anchor='n')
        
        # Çıktı yolu gösterimi
        output_path_frame = tk.Frame(output_frame, bg=self.colors['bg_main'])
        output_path_frame.pack(fill=tk.X, padx=10, pady=10)
        
        output_label = tk.Label(
            output_path_frame,
            text="Çıktı Konumu:",
            font=("Arial", 10),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_main']
        )
        output_label.pack(anchor=tk.W)
        
        output_entry = tk.Entry(
            output_path_frame,
            textvariable=self.output_path,
            font=("Arial", 10),
            bg=self.colors['button_secondary'],
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            state='readonly'
        )
        output_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Kaydet butonu
        save_button = tk.Button(
            output_path_frame,
            text="Çıktı Klasörü Seç",
            command=self.browse_output,
            font=("Arial", 11, "bold"),
            bg=self.colors['button_primary'],
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            padx=30,
            pady=5
        )
        save_button.pack(pady=(10, 0))
        
    def browse_file(self):
        """Dosya seçim dialog'u"""
        file_types = [
            ("Tüm Desteklenen Formatlar", "*.txt;*.pdf;*.docx"),
            ("Metin Dosyaları", "*.txt"),
            ("PDF Dosyaları", "*.pdf"),
            ("Word Dosyaları", "*.docx"),
            ("Tüm Dosyalar", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="İşlenecek Dosyayı Seçin",
            filetypes=file_types
        )
        
        if filename:
            self.selected_file_path.set(filename)
            self.update_status(f"Dosya seçildi: {os.path.basename(filename)}")
            
    def browse_output(self):
        """Çıktı klasörü seçim dialog'u"""
        directory = filedialog.askdirectory(
            title="Çıktı Klasörünü Seçin"
        )
        
        if directory:
            self.output_path.set(directory)
            self.update_status(f"Çıktı klasörü seçildi: {directory}")
            
    def update_status(self, message):
        """Durum mesajını güncelle"""
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.root.update_idletasks()
        
    def start_masking(self):
        """Maskeleme işlemini başlat"""
        if not self.selected_file_path.get():
            messagebox.showerror("Hata", "Lütfen bir dosya seçin!")
            return
            
        if not self.output_path.get():
            messagebox.showerror("Hata", "Lütfen çıktı klasörü seçin!")
            return
            
        # Maskeleme işlemini ayrı thread'de başlat
        threading.Thread(target=self.perform_masking, daemon=True).start()
        
    def perform_masking(self):
        """Maskeleme işlemini gerçekleştir"""
        try:
            file_path = self.selected_file_path.get()
            output_dir = self.output_path.get()
            
            # Dosya kontrolü
            if not os.path.exists(file_path):
                self.update_status("Hata: Dosya bulunamadı!")
                return
            
            if not is_supported_file(file_path):
                self.update_status("Hata: Desteklenmeyen dosya formatı!")
                return
            
            self.update_status("Maskeleme işlemi başlatılıyor...")
            self.progress_var.set(10)
            
            # Dosya işleyiciyi al
            processor = get_file_processor(file_path)
            if not processor:
                self.update_status("Hata: Dosya işleyici bulunamadı!")
                return
            
            # Metni çıkar
            self.update_status("Dosya okunuyor...")
            text = processor.extract_text(file_path)
            self.progress_var.set(30)
            
            # Seçilen veri türlerini al
            selected_types = []
            for data_type, var in self.selected_data_types.items():
                if var.get():
                    selected_types.append(data_type)
            
            if not selected_types:
                self.update_status("Hata: Hiç veri türü seçilmedi!")
                return
            
            # Maskeleme işlemini başlat
            self.update_status("Kişisel veriler tespit ediliyor...")
            masker = create_masker()
            
            # Dosya uzantısını al
            _, file_ext = os.path.splitext(file_path)

            # Dosya türüne göre maskeleme yöntemini belirle
            if file_ext.lower() == '.pdf':
                masking_method = "redaction"
            else:
                masking_method = "substitution"
            
            # Veri tespiti
            if file_ext.lower() == '.pdf':
                # PDF dosyaları için, sadece veri tespiti yap, metni değiştirme.
                # Tespit edilen veriler daha sonra redaction için kullanılacak.
                try:
                    detected_items = masker.detector.detect_data_in_pdf(file_path, selected_types)
                    masked_text = text # Raporlama için orijinal metin kullanılır
                    self.update_status(f"PDF içerisinde {len(detected_items)} adet veri bulundu.")
                except Exception as pdf_error:
                    self.update_status(f"PDF işlenirken hata oluştu: {pdf_error}")
                    messagebox.showerror("Hata", f"PDF dosyası işlenemedi:\n{pdf_error}")
                    return # Hata durumunda işlemi sonlandır
            else:
                # Diğer dosya türleri için metni maskele
                masked_text, detected_items = masker.mask_text(text, selected_types, masking_method)
                self.update_status(f"Metin içerisinde {len(detected_items)} adet veri bulundu ve maskelendi.")
            
            self.progress_var.set(60)
            
            # Rapor oluştur
            report = masker.generate_report(detected_items)
            self.update_status("Maskeleme raporu:")
            self.update_status(report)
            
            # Çıktı dosyasını oluştur
            self.update_status("Maskelenmiş dosya kaydediliyor...")
            filename = os.path.basename(file_path)
            name, ext = os.path.splitext(filename)
            output_filename = f"{name}_masked{ext}"
            output_path = os.path.join(output_dir, output_filename)
            
            # PDF için özel redaction işlemi, diğerleri için normal kaydetme
            success = False
            if file_ext.lower() == '.pdf':
                self.update_status("PDF redaction uygulanıyor...")
                # PDF için her zaman redaction kullanılır
                self.update_status("PDF dosyası için 'Karartma' yöntemi kullanılıyor.")
                
                try:
                    if not os.access(output_dir, os.W_OK):
                        self.update_status(f"Hata: Çıktı dizinine yazma yetkisi yok: {output_dir}")
                        messagebox.showerror("Hata", f"Çıktı dizinine yazma yetkisi yok:\n{output_dir}")
                        return

                    if hasattr(processor, 'apply_redaction'):
                        success = processor.apply_redaction(file_path, output_path, detected_items)
                        if not success:
                            self.update_status("PDF redaction başarısız oldu. Detaylar için konsol loglarına bakın.")
                    else:
                        self.update_status("Hata: Mevcut dosya işleyicide 'apply_redaction' metodu bulunamadı.")
                        success = False
                        
                except Exception as redaction_error:
                    import traceback
                    error_details = traceback.format_exc()
                    self.update_status(f"Kritik redaction hatası: {redaction_error}")
                    self.update_status(f"Hata detayları: {error_details}")
                    success = False
            else:
                # Diğer dosya türleri için (TXT, DOCX) normal kaydetme
                self.update_status(f"{file_ext.upper()} dosyası kaydediliyor...")
                try:
                    success = processor.save_masked_content(masked_text, output_path)
                except NotImplementedError:
                    self.update_status(f"Hata: Bu dosya türü ({file_ext}) için kaydetme fonksiyonu tam olarak geliştirilmemiş.")
                    success = False
                except Exception as save_error:
                    self.update_status(f"Dosya kaydetme hatası: {save_error}")
                    success = False
            
            self.progress_var.set(90)
            
            if success:
                self.update_status(f"Maskelenmiş dosya kaydedildi: {output_filename}")
                self.progress_var.set(100)
                self.update_status("Maskeleme işlemi başarıyla tamamlandı!")
                
                # Başarı mesajı göster
                messagebox.showinfo("Başarılı", 
                    f"Maskeleme işlemi tamamlandı!\n\n"
                    f"Tespit edilen veri sayısı: {len(detected_items)}\n"
                    f"Çıktı dosyası: {output_filename}")
            else:
                self.update_status("Hata: Dosya kaydedilemedi!")
                messagebox.showerror("Hata", "Maskelenmiş dosya kaydedilemedi!")
                
        except Exception as e:
            self.update_status(f"Hata oluştu: {str(e)}")
            messagebox.showerror("Hata", f"Maskeleme işlemi sırasında hata oluştu:\n{str(e)}")
        finally:
            self.progress_var.set(0)

def main():
    """Ana uygulama fonksiyonu"""
    root = tk.Tk()
    app = DataMaskerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
