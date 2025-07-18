#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dosya İşleme Modülü
Kişisel Veri Maskeleme Aracı
"""

import os
import re
from typing import List, Dict, Tuple, Optional
from abc import ABC, abstractmethod

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

try:
    from docx import Document
except ImportError:
    Document = None

class FileProcessor(ABC):
    """Soyut dosya işleyici sınıfı"""
    
    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """Dosyadan metin çıkar"""
        pass
    
    @abstractmethod
    def save_masked_content(self, content: str, output_path: str) -> bool:
        """Maskelenmiş içeriği kaydet"""
        pass
    
    @abstractmethod
    def get_supported_extensions(self) -> List[str]:
        """Desteklenen dosya uzantılarını döndür"""
        pass

class TxtProcessor(FileProcessor):
    """TXT dosya işleyici"""
    
    def extract_text(self, file_path: str) -> str:
        """TXT dosyasından metin çıkar"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # UTF-8 başarısız olursa, diğer encoding'leri dene
            encodings = ['latin-1', 'cp1254', 'iso-8859-9']
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        return file.read()
                except UnicodeDecodeError:
                    continue
            raise ValueError(f"Dosya encoding'i tespit edilemedi: {file_path}")
    
    def save_masked_content(self, content: str, output_path: str) -> bool:
        """Maskelenmiş metni TXT dosyası olarak kaydet"""
        try:
            with open(output_path, 'w', encoding='utf-8') as file:
                file.write(content)
            return True
        except Exception as e:
            print(f"TXT kaydetme hatası: {e}")
            return False
    
    def get_supported_extensions(self) -> List[str]:
        return ['.txt']

class PdfProcessor(FileProcessor):
    """PDF dosya işleyici"""
    
    def __init__(self):
        if fitz is None:
            raise ImportError("PyMuPDF (fitz) kütüphanesi yüklü değil")
    
    def extract_text(self, file_path: str) -> str:
        """PDF dosyasından metin çıkar"""
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                page_text = page.get_text()
                if page_text.strip():  # Sayfa metin içeriyorsa
                    text += page_text + "\n"
            
            doc.close()
            
            if not text.strip():
                raise ValueError("PDF dosyası metin içermiyor. Bu dosya taranmış (image-based) olabilir.")
            
            return text
        except Exception as e:
            if "metin içermiyor" in str(e):
                raise ValueError(f"PDF okuma hatası: {e}")
            else:
                raise ValueError(f"PDF dosyası açılamadı veya okunamadı: {e}")
    
    def save_masked_content(self, content: str, output_path: str) -> bool:
        """Maskelenmiş içeriği PDF olarak kaydet (redaction ile)"""
        try:
            # Bu fonksiyon artık kullanılmıyor
            # Bunun yerine apply_redaction() kullanılmalı
            raise NotImplementedError("PDF maskeleme için apply_redaction() fonksiyonunu kullanın.")
        except Exception as e:
            print(f"PDF kaydetme hatası: {e}")
            return False
    
    def apply_redaction(self, input_path: str, output_path: str,
                       detected_items: List) -> bool:
        """PDF'de redaction uygula - sayfa bazlı ve detaylı loglama ile"""
        doc = None
        try:
            print("[DEBUG] apply_redaction başlatıldı.")
            output_dir = os.path.dirname(output_path) or "."
            if not os.access(output_dir, os.W_OK):
                print(f"[ERROR] Yazma yetkisi yok: {output_dir}")
                return False

            doc = fitz.open(input_path)
            total_redactions = 0
            print(f"[DEBUG] PDF açıldı. Toplam {len(doc)} sayfa.")

            items_by_page = {}
            for item in detected_items:
                if item.page_num is not None:
                    items_by_page.setdefault(item.page_num, []).append(item)
            
            print(f"[DEBUG] Veriler sayfalara göre gruplandı: {len(items_by_page)} sayfa etkilenecek.")

            for page_num, items_on_page in items_by_page.items():
                if page_num < len(doc):
                    page = doc[page_num]
                    page_redactions = 0
                    print(f"\n[DEBUG] Sayfa {page_num} işleniyor. {len(items_on_page)} veri aranacak.")
                    
                    for item in items_on_page:
                        print(f"  - Aranıyor: '{item.value}'")
                        areas = page.search_for(item.value)
                        if areas:
                            print(f"    [+] Bulundu! {len(areas)} alanda.")
                            for rect in areas:
                                page.add_redact_annot(rect, fill=(0, 0, 0))
                                page_redactions += 1
                        else:
                            print(f"    [-] Bulunamadı: '{item.value}'")
                    
                    if page_redactions > 0:
                        print(f"  [INFO] Sayfa {page_num} için {page_redactions} redaksiyon uygulanıyor...")
                        page.apply_redactions()
                        total_redactions += page_redactions
                        print(f"  [SUCCESS] Sayfa {page_num} redaksiyonları tamamlandı.")
                    else:
                        print(f"  [INFO] Sayfa {page_num} için redakte edilecek alan bulunamadı.")

            print(f"\n[INFO] Toplam {total_redactions} redaksiyon yapıldı.")
            
            if total_redactions == 0:
                print("[WARNING] Hiçbir veri redakte edilmedi. Dosya yine de kaydedilecek.")

            print(f"[DEBUG] Dosya kaydediliyor: {output_path}")
            doc.save(output_path, garbage=4, deflate=True, clean=True)
            print("[SUCCESS] Dosya başarıyla kaydedildi.")
            
            return True

        except Exception as e:
            print(f"[FATAL] PDF redaction sırasında kritik hata: {e}")
            import traceback
            print(f"[FATAL] Traceback: {traceback.format_exc()}")
            return False
        finally:
            if doc:
                doc.close()
                print("[DEBUG] PDF dosyası kapatıldı.")
    
    def find_text_positions(self, input_path: str, detected_items: List) -> List[Dict]:
        """PDF'de tespit edilen metinlerin pozisyonlarını bul - GÜNCELLENDİ"""
        doc = None
        try:
            doc = fitz.open(input_path)
            redaction_data = []

            items_by_page = {}
            for item in detected_items:
                if item.page_num is not None:
                    items_by_page.setdefault(item.page_num, []).append(item)

            for page_num, items_on_page in items_by_page.items():
                if page_num < len(doc):
                    page = doc[page_num]
                    for item in items_on_page:
                        areas = page.search_for(item.value)
                        for rect in areas:
                            redaction_data.append({
                                'page': page_num,
                                'rect': rect,
                                'data_type': item.data_type,
                                'value': item.value
                            })
            
            return redaction_data
        except Exception as e:
            print(f"Metin pozisyonu bulma hatası: {e}")
            return []
        finally:
            if doc:
                doc.close()
    
    def get_supported_extensions(self) -> List[str]:
        return ['.pdf']

class DocxProcessor(FileProcessor):
    """DOCX dosya işleyici"""
    
    def __init__(self):
        if Document is None:
            raise ImportError("python-docx kütüphanesi yüklü değil")
    
    def extract_text(self, file_path: str) -> str:
        """DOCX dosyasından metin çıkar"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            raise ValueError(f"DOCX okuma hatası: {e}")
    
    def save_masked_content(self, content: str, output_path: str) -> bool:
        """Maskelenmiş içeriği DOCX olarak kaydet"""
        try:
            doc = Document()
            paragraphs = content.split('\n')
            
            for paragraph_text in paragraphs:
                if paragraph_text.strip():
                    doc.add_paragraph(paragraph_text)
            
            doc.save(output_path)
            return True
        except Exception as e:
            print(f"DOCX kaydetme hatası: {e}")
            return False
    
    def get_supported_extensions(self) -> List[str]:
        return ['.docx']

class FileProcessorFactory:
    """Dosya işleyici fabrikası"""
    
    _processors = {}
    
    @classmethod
    def register_processor(cls, processor: FileProcessor):
        """İşleyici kaydet"""
        for ext in processor.get_supported_extensions():
            cls._processors[ext] = processor
    
    @classmethod
    def get_processor(cls, file_path: str) -> Optional[FileProcessor]:
        """Dosya uzantısına göre uygun işleyiciyi döndür"""
        _, ext = os.path.splitext(file_path.lower())
        return cls._processors.get(ext)
    
    @classmethod
    def get_supported_extensions(cls) -> List[str]:
        """Tüm desteklenen uzantıları döndür"""
        return list(cls._processors.keys())

# İşleyicileri kaydet
try:
    FileProcessorFactory.register_processor(TxtProcessor())
except Exception as e:
    print(f"TXT işleyici kayıt hatası: {e}")

try:
    FileProcessorFactory.register_processor(PdfProcessor())
except Exception as e:
    print(f"PDF işleyici kayıt hatası: {e}")

try:
    FileProcessorFactory.register_processor(DocxProcessor())
except Exception as e:
    print(f"DOCX işleyici kayıt hatası: {e}")

def get_file_processor(file_path: str) -> Optional[FileProcessor]:
    """Dosya yolu için uygun işleyiciyi döndür"""
    return FileProcessorFactory.get_processor(file_path)

def is_supported_file(file_path: str) -> bool:
    """Dosyanın desteklenip desteklenmediğini kontrol et"""
    return FileProcessorFactory.get_processor(file_path) is not None

def get_supported_file_types() -> List[str]:
    """Desteklenen dosya türlerini döndür"""
    return FileProcessorFactory.get_supported_extensions()
