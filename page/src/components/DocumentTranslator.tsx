import React, { useState, useRef, useEffect } from 'react';
import { Upload, FileText, Download, CheckCircle2, AlertCircle, FileSpreadsheet } from 'lucide-react';
import { performDocumentTranslation } from '../services/ocrService';
import { DocumentData } from '../types';

export default function DocumentTranslator() {
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [result, setResult] = useState<DocumentData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeSheet, setActiveSheet] = useState<string | null>(null);

  // Refs for sync scrolling
  const leftPaneRef = useRef<HTMLDivElement>(null);
  const rightPaneRef = useRef<HTMLDivElement>(null);
  const isScrolling = useRef<'left' | 'right' | null>(null);

  const handleScroll = (source: 'left' | 'right') => {
    if (isScrolling.current && isScrolling.current !== source) return;

    isScrolling.current = source;
    const sourceRef = source === 'left' ? leftPaneRef : rightPaneRef;
    const targetRef = source === 'left' ? rightPaneRef : leftPaneRef;

    if (sourceRef.current && targetRef.current) {
      targetRef.current.scrollTop = sourceRef.current.scrollTop;
      targetRef.current.scrollLeft = sourceRef.current.scrollLeft;
    }

    // Reset lock after a small delay
    setTimeout(() => {
      isScrolling.current = null;
    }, 50);
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (!selectedFile) return;

    setFile(selectedFile);
    setIsUploading(true);
    setError(null);
    setResult(null);

    try {
      const data = await performDocumentTranslation(selectedFile);
      setResult(data);
      if (data.type === 'xlsx' || data.type === 'xls') {
        if (data.sheets && data.sheets.length > 0) {
          setActiveSheet(data.sheets[0].name);
        }
      }
    } catch (err) {
      console.error(err);
      setError(err instanceof Error ? err.message : '翻译失败');
    } finally {
      setIsUploading(false);
    }
  };

  const renderContent = () => {
    if (!result) return null;

    if (result.type === 'pdf' || result.type === 'docx' || result.type === 'doc') {
      return (
        <div className="flex-1 flex overflow-hidden gap-4">
          {/* Left Pane: Original */}
          <div 
            ref={leftPaneRef}
            onScroll={() => handleScroll('left')}
            className="flex-1 bg-white rounded-xl shadow-sm border border-slate-200 overflow-auto p-8"
          >
             <h3 className="text-sm font-bold text-slate-500 uppercase mb-4 sticky top-0 bg-white pb-2 border-b">原文</h3>
             <div className="space-y-6">
                {result.content?.map((item, idx) => (
                  <div key={idx} className="text-sm text-slate-700 leading-relaxed whitespace-pre-wrap min-h-[1.5em]">
                    {item.original || <span className="text-slate-300 italic">空</span>}
                  </div>
                ))}
             </div>
          </div>

          {/* Right Pane: Translation */}
          <div 
            ref={rightPaneRef}
            onScroll={() => handleScroll('right')}
            className="flex-1 bg-white rounded-xl shadow-sm border border-slate-200 overflow-auto p-8"
          >
             <h3 className="text-sm font-bold text-sunwoda-blue uppercase mb-4 sticky top-0 bg-white pb-2 border-b">译文</h3>
             <div className="space-y-6">
                {result.content?.map((item, idx) => (
                  <div key={idx} className="text-sm text-slate-900 font-medium leading-relaxed whitespace-pre-wrap min-h-[1.5em]">
                    {item.translation}
                  </div>
                ))}
             </div>
          </div>
        </div>
      );
    }

    if (result.type === 'xlsx' || result.type === 'xls') {
      const currentSheet = result.sheets?.find(s => s.name === activeSheet);
      
      return (
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Sheet Tabs */}
          <div className="flex gap-2 overflow-x-auto pb-2 mb-2 shrink-0">
            {result.sheets?.map(sheet => (
              <button
                key={sheet.name}
                onClick={() => setActiveSheet(sheet.name)}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold whitespace-nowrap transition-colors ${
                  activeSheet === sheet.name
                    ? 'bg-sunwoda-blue text-white'
                    : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
                }`}
              >
                {sheet.name}
              </button>
            ))}
          </div>

          <div className="flex-1 flex overflow-hidden gap-4">
            {/* Left Pane: Original Table */}
            <div 
              ref={leftPaneRef}
              onScroll={() => handleScroll('left')}
              className="flex-1 bg-white rounded-xl shadow-sm border border-slate-200 overflow-auto"
            >
               <div className="p-4 sticky top-0 bg-white border-b z-10">
                 <h3 className="text-sm font-bold text-slate-500 uppercase">原文</h3>
               </div>
               <div className="p-4">
                 <table className="w-full border-collapse text-xs">
                   <tbody>
                     {currentSheet?.rows.map((row, rIdx) => (
                       <tr key={rIdx} className="border-b border-slate-100 h-8">
                         {row.map((cell, cIdx) => (
                           <td key={cIdx} className="p-2 border-r border-slate-100 text-slate-600 min-w-[100px] truncate max-w-[200px]" title={cell.original}>
                             {cell.original}
                           </td>
                         ))}
                       </tr>
                     ))}
                   </tbody>
                 </table>
               </div>
            </div>

            {/* Right Pane: Translated Table */}
            <div 
              ref={rightPaneRef}
              onScroll={() => handleScroll('right')}
              className="flex-1 bg-white rounded-xl shadow-sm border border-slate-200 overflow-auto"
            >
               <div className="p-4 sticky top-0 bg-white border-b z-10">
                 <h3 className="text-sm font-bold text-sunwoda-blue uppercase">译文</h3>
               </div>
               <div className="p-4">
                 <table className="w-full border-collapse text-xs">
                   <tbody>
                     {currentSheet?.rows.map((row, rIdx) => (
                       <tr key={rIdx} className="border-b border-slate-100 h-8">
                         {row.map((cell, cIdx) => (
                           <td key={cIdx} className="p-2 border-r border-slate-100 text-slate-900 font-medium min-w-[100px] truncate max-w-[200px]" title={cell.translation}>
                             {cell.translation}
                           </td>
                         ))}
                       </tr>
                     ))}
                   </tbody>
                 </table>
               </div>
            </div>
          </div>
        </div>
      );
    }
    
    return null;
  };

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden p-6 gap-6 bg-slate-50">
      {/* Upload Area */}
      {!result && !isUploading && (
        <div className="flex-1 flex flex-col items-center justify-center">
          <label className="w-full max-w-2xl flex flex-col items-center justify-center h-64 border-2 border-dashed border-slate-300 rounded-2xl hover:border-sunwoda-blue hover:bg-blue-50/50 transition-all cursor-pointer group bg-white">
            <div className="flex flex-col items-center justify-center pt-5 pb-6">
              <div className="w-16 h-16 bg-blue-50 rounded-full flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                <FileText className="w-8 h-8 text-sunwoda-blue" />
              </div>
              <p className="text-lg font-bold text-slate-700 mb-2">上传文档进行翻译</p>
              <p className="text-sm text-slate-500 mb-6">支持 PDF, Word (.docx), Excel (.xlsx)</p>
              <div className="px-4 py-2 bg-sunwoda-blue text-white rounded-lg text-sm font-bold shadow-sm group-hover:shadow-md transition-all">
                选择文档
              </div>
            </div>
            <input 
              type="file" 
              className="hidden" 
              accept=".pdf,.docx,.doc,.xlsx,.xls" 
              onChange={handleUpload} 
            />
          </label>
        </div>
      )}

      {/* Loading State */}
      {isUploading && (
        <div className="flex-1 flex flex-col items-center justify-center bg-white/50 backdrop-blur-sm rounded-2xl">
          <div className="w-16 h-16 border-4 border-sunwoda-blue border-t-transparent rounded-full animate-spin mb-6"></div>
          <h3 className="text-lg font-bold text-slate-800 mb-2">正在处理文档...</h3>
          <p className="text-slate-500 text-sm">正在提取文本并进行智能翻译</p>
        </div>
      )}

      {/* Error State */}
      {error && (
        <div className="flex items-center gap-3 p-4 bg-red-50 text-red-700 rounded-xl border border-red-200">
          <AlertCircle size={20} />
          <p className="font-medium">{error}</p>
          <button 
            onClick={() => setError(null)} 
            className="ml-auto text-sm font-bold hover:underline"
          >
            重试
          </button>
        </div>
      )}

      {/* Result View */}
      {result && !isUploading && (
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Header */}
          <div className="flex items-center justify-between mb-4 shrink-0">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-white border border-slate-200 rounded-lg">
                {result.type === 'xlsx' || result.type === 'xls' ? (
                  <FileSpreadsheet className="text-green-600" size={20} />
                ) : (
                  <FileText className="text-blue-600" size={20} />
                )}
              </div>
              <div>
                <h2 className="text-lg font-bold text-slate-800">{result.name}</h2>
                <p className="text-xs text-slate-500 uppercase font-bold">{result.type} 文档</p>
              </div>
            </div>
            
            <div className="flex items-center gap-3">
              <button 
                onClick={() => {
                  setResult(null);
                  setFile(null);
                }}
                className="px-4 py-2 text-slate-600 font-bold text-sm hover:bg-slate-100 rounded-lg transition-colors"
              >
                翻译其他文档
              </button>
              <button className="flex items-center gap-2 px-4 py-2 bg-sunwoda-blue text-white rounded-lg text-sm font-bold shadow-sm hover:bg-blue-600 transition-colors">
                <Download size={16} />
                导出结果
              </button>
            </div>
          </div>

          {/* Content */}
          {renderContent()}
        </div>
      )}
    </div>
  );
}
