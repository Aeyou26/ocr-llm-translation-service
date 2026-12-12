export interface OCRResult {
  id: string;
  text: string;
  translation: string;
  bbox: {
    x: number; // percentage 0-100
    y: number; // percentage 0-100
    width: number; // percentage 0-100
    height: number; // percentage 0-100
  };
}

export interface InvoiceData {
  id: string;
  name: string;
  imageUrl: string;
  language: string;
  results: OCRResult[];
}

export interface DocumentContent {
  original: string;
  translation: string;
  page?: number; // For PDF
}

export interface ExcelRow {
  original: string;
  translation: string;
}

export interface ExcelSheet {
  name: string;
  rows: ExcelRow[][];
}

export interface DocumentData {
  id: string;
  name: string;
  type: 'docx' | 'doc' | 'pdf' | 'xlsx' | 'xls';
  content?: DocumentContent[]; // For PDF/Word
  sheets?: ExcelSheet[]; // For Excel
}
