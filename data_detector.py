#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kişisel Veri Tanıma ve Maskeleme Modülü
Kişisel Veri Maskeleme Aracı
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class DetectedData:
    """Tespit edilen veri bilgisi"""
    data_type: str
    value: str
    start_pos: int
    end_pos: int
    line_number: int
    context: str
    page_num: Optional[int] = None

class DataDetector:
    """Kişisel veri tanıma sınıfı"""
    
    def __init__(self):
        # RegEx pattern'ları
        self.patterns = {
            'tckn': {
                'pattern': r'\b[1-9]\d{10}\b',
                'description': 'TC Kimlik Numarası',
                'mask_template': '***********'
            },
            'iban': {
                'pattern': r'\bTR\d{2}(\s?\d{4}){5}\s?\d{2}\b',
                'description': 'IBAN',
                'mask_template': 'TR** **** **** **** **** **** **'
            },
            'phone': {
                'pattern': r'(?<!\d)((\+90|0)?\s?\(?\d{3}\)?\s?\d{3}\s?\d{2}\s?\d{2})\b',
                'description': 'Telefon Numarası',
                'mask_template': '*** *** ** **'
            },
            'email': {
                'pattern': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
                'description': 'E-posta Adresi',
                'mask_template': '***@***.***'
            }
        }
    
    def detect_data(self, text: str, data_types: List[str] = None) -> List[DetectedData]:
        """Metinde kişisel verileri tespit et"""
        if data_types is None:
            data_types = list(self.patterns.keys())
        
        detected_items = []
        lines = text.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for data_type in data_types:
                if data_type not in self.patterns:
                    continue
                
                pattern = self.patterns[data_type]['pattern']
                matches = re.finditer(pattern, line, re.IGNORECASE)
                
                for match in matches:
                    # Bağlam oluştur (eşleşme öncesi ve sonrası 20 karakter)
                    start_context = max(0, match.start() - 20)
                    end_context = min(len(line), match.end() + 20)
                    context = line[start_context:end_context]
                    
                    detected_item = DetectedData(
                        data_type=data_type,
                        value=match.group(),
                        start_pos=match.start(),
                        end_pos=match.end(),
                        line_number=line_num,
                        context=context
                    )
                    detected_items.append(detected_item)
        
        return detected_items
    
    def detect_data_in_pdf(self, file_path: str, data_types: List[str] = None) -> List[DetectedData]:
        """PDF dosyasında kişisel verileri tespit et - sayfa bazlı"""
        if data_types is None:
            data_types = list(self.patterns.keys())
        
        detected_items = []
        
        try:
            import fitz
            doc = fitz.open(file_path)
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                page_text = page.get_text()
                lines = page_text.split('\n')
                
                for line_num, line in enumerate(lines, 1):
                    for data_type in data_types:
                        if data_type not in self.patterns:
                            continue
                        
                        pattern = self.patterns[data_type]['pattern']
                        matches = re.finditer(pattern, line, re.IGNORECASE)
                        
                        for match in matches:
                            # Bağlam oluştur
                            start_context = max(0, match.start() - 20)
                            end_context = min(len(line), match.end() + 20)
                            context = line[start_context:end_context]
                            
                            detected_item = DetectedData(
                                data_type=data_type,
                                value=match.group(),
                                start_pos=match.start(),
                                end_pos=match.end(),
                                line_number=line_num,
                                context=context,
                                page_num=page_num
                            )
                            detected_items.append(detected_item)
            
            doc.close()
        except Exception as e:
            print(f"PDF veri tespit hatası: {e}")
        
        return detected_items
    
    def get_pattern_info(self, data_type: str) -> Optional[Dict]:
        """Veri türü için pattern bilgisini döndür"""
        return self.patterns.get(data_type)
    
    def validate_tckn(self, tckn: str) -> bool:
        """TCKN doğrulama (basit algoritma)"""
        if not tckn.isdigit() or len(tckn) != 11:
            return False
        
        # İlk hane 0 olamaz
        if tckn[0] == '0':
            return False
        
        # Basit checksum kontrolü (gerçek TCKN algoritması daha karmaşıktır)
        digits = [int(d) for d in tckn]
        
        # 1, 3, 5, 7, 9. hanelerin toplamının 7 katından, 2, 4, 6, 8. hanelerin toplamı çıkartılıp 10'a bölümünden kalan 10. haneyi verir
        odd_sum = sum(digits[i] for i in range(0, 9, 2))
        even_sum = sum(digits[i] for i in range(1, 8, 2))
        
        if (odd_sum * 7 - even_sum) % 10 != digits[9]:
            return False
        
        # İlk 10 hanenin toplamının 10'a bölümünden kalan 11. haneyi verir
        if sum(digits[:10]) % 10 != digits[10]:
            return False
        
        return True
    
    def validate_iban(self, iban: str) -> bool:
        """IBAN doğrulama (basit format kontrolü)"""
        # Boşlukları kaldır
        iban_clean = re.sub(r'\s', '', iban.upper())
        
        # Türkiye IBAN formatı kontrolü
        if not iban_clean.startswith('TR') or len(iban_clean) != 26:
            return False
        
        # Sadece rakam ve harf kontrolü
        if not iban_clean[2:].isdigit():
            return False
        
        return True

class DataMasker:
    """Kişisel veri maskeleme sınıfı"""
    
    def __init__(self):
        self.detector = DataDetector()
    
    def mask_text(self, text: str, data_types: List[str], 
                  masking_method: str = "substitution") -> Tuple[str, List[DetectedData]]:
        """Metni maskele"""
        # Verileri tespit et
        detected_items = self.detector.detect_data(text, data_types)
        
        if masking_method == "substitution":
            return self._apply_substitution(text, detected_items), detected_items
        elif masking_method == "redaction":
            return self._apply_redaction(text, detected_items), detected_items
        else:
            return text, detected_items
    
    def _apply_substitution(self, text: str, detected_items: List[DetectedData]) -> str:
        """Yerine koyma maskeleme uygula"""
        # Tespit edilen öğeleri pozisyonlarına göre sırala (ters sıra)
        sorted_items = sorted(detected_items, key=lambda x: x.start_pos, reverse=True)
        
        masked_text = text
        
        for item in sorted_items:
            pattern_info = self.detector.get_pattern_info(item.data_type)
            if pattern_info:
                mask_value = pattern_info['mask_template']
                masked_text = masked_text[:item.start_pos] + mask_value + masked_text[item.end_pos:]
        
        return masked_text
    
    def _apply_redaction(self, text: str, detected_items: List[DetectedData]) -> str:
        """Redaction maskeleme uygula (metin için siyah dikdörtgen simülasyonu)"""
        # Redaction için metin dosyalarında [REDACTED] kullan
        sorted_items = sorted(detected_items, key=lambda x: x.start_pos, reverse=True)
        
        masked_text = text
        
        for item in sorted_items:
            mask_value = f"[REDACTED_{item.data_type.upper()}]"
            masked_text = masked_text[:item.start_pos] + mask_value + masked_text[item.end_pos:]
        
        return masked_text
    
    def generate_report(self, detected_items: List[DetectedData]) -> str:
        """Tespit edilen veriler için rapor oluştur"""
        if not detected_items:
            return "Hiç kişisel veri tespit edilmedi."
        
        report_lines = ["=== KİŞİSEL VERİ TESPİT RAPORU ===", ""]
        
        # Veri türlerine göre grupla
        by_type = {}
        for item in detected_items:
            if item.data_type not in by_type:
                by_type[item.data_type] = []
            by_type[item.data_type].append(item)
        
        for data_type, items in by_type.items():
            pattern_info = self.detector.get_pattern_info(data_type)
            description = pattern_info['description'] if pattern_info else data_type
            
            report_lines.append(f"{description} ({len(items)} adet):")
            for item in items:
                report_lines.append(f"  - Satır {item.line_number}: {item.value}")
                report_lines.append(f"    Bağlam: ...{item.context}...")
            report_lines.append("")
        
        report_lines.append(f"Toplam {len(detected_items)} kişisel veri tespit edildi.")
        
        return "\n".join(report_lines)

def create_masker() -> DataMasker:
    """DataMasker örneği oluştur"""
    return DataMasker()

def get_supported_data_types() -> List[str]:
    """Desteklenen veri türlerini döndür"""
    detector = DataDetector()
    return list(detector.patterns.keys())

def get_data_type_description(data_type: str) -> str:
    """Veri türü açıklamasını döndür"""
    detector = DataDetector()
    pattern_info = detector.get_pattern_info(data_type)
    return pattern_info['description'] if pattern_info else data_type
