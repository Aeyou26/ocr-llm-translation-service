import { InvoiceData, DocumentData } from '../types';

/**
 * Call the Python backend for OCR and Translation
 * @param file The image file to upload
 * @param lang The language code for OCR (default: 'ch')
 *             Common codes: ch, en, k, japan, french, german, korean
 */
export async function performOCR(file: File, lang: string = 'ch'): Promise<InvoiceData> {
  const formData = new FormData();
  formData.append('file', file);
  
  // Use relative URL to leverage Vite proxy
  const url = new URL('/api/ocr', window.location.origin);
  url.searchParams.append('lang', lang);

  try {
    const response = await fetch(url.toString(), {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("Server Error Details:", errorText);
      throw new Error(`Server error: ${response.status} - ${response.statusText}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Backend OCR Error:", error);
    // Rethrow original error to see details in UI if possible, or keep generic message but log details
    if (error instanceof Error) {
        throw new Error(`识别失败: ${error.message}`);
    }
    throw new Error("识别失败，请检查后端服务是否启动");
  }
}

/**
 * Call the Python backend for Document Translation (PDF, Word, Excel)
 * @param file The document file to upload
 */
export async function performDocumentTranslation(file: File): Promise<DocumentData> {
  const formData = new FormData();
  formData.append('file', file);
  
  // Use relative URL to leverage Vite proxy
  const url = new URL('/api/document', window.location.origin);

  try {
    const response = await fetch(url.toString(), {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("Server Error Details:", errorText);
      throw new Error(`Server error: ${response.status} - ${response.statusText}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Backend Document Translation Error:", error);
    if (error instanceof Error) {
        throw new Error(`翻译失败: ${error.message}`);
    }
    throw new Error("翻译失败，请检查后端服务是否启动");
  }
}

