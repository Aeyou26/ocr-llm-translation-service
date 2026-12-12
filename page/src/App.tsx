/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import { 
  Upload, 
  FileText, 
  Languages, 
  ArrowRight, 
  CheckCircle2, 
  Search, 
  History,
  Info,
  ChevronRight,
  Maximize2,
  MousePointer2
} from 'lucide-react';
import { MOCK_INVOICES } from './constants';
import { InvoiceData, OCRResult } from './types';
import { performOCR } from './services/ocrService';
import DocumentTranslator from './components/DocumentTranslator';

export default function App() {
  const [activeTab, setActiveTab] = useState<'ocr' | 'document'>('ocr');
  const [selectedInvoice, setSelectedInvoice] = useState<InvoiceData | null>(MOCK_INVOICES[0]);
  const [hoveredResultId, setHoveredResultId] = useState<string | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [showMapping, setShowMapping] = useState(true);
  const [showOverlayTranslation, setShowOverlayTranslation] = useState(false);
  const [hoverSource, setHoverSource] = useState<'image' | 'list' | null>(null);
  const [ocrLang, setOcrLang] = useState('ch');

  const leftPaneRef = useRef<HTMLDivElement>(null);
  const rightPaneRef = useRef<HTMLDivElement>(null);

  // Scroll to translation item when hovering over image bbox
  useEffect(() => {
    if (hoveredResultId && hoverSource === 'image' && rightPaneRef.current) {
      const element = document.getElementById(`translation-${hoveredResultId}`);
      if (element) {
        const container = rightPaneRef.current;
        
        // Calculate the element's position relative to the container
        // offsetTop gives the distance from the top of the offsetParent (which should be the container if it's positioned)
        // If the container is not the offsetParent, we need to subtract the container's offsetTop
        let elementTop = element.offsetTop;
        
        // Ensure we are calculating relative to the scrollable container
        // Simple centering logic:
        // ScrollTop = ElementTop - (ContainerHeight / 2) + (ElementHeight / 2)
        
        const targetScrollTop = elementTop - (container.clientHeight / 2) + (element.clientHeight / 2);

        container.scrollTo({
          top: targetScrollTop,
          behavior: 'smooth'
        });
      }
    }
  }, [hoveredResultId, hoverSource]);

  // Function to handle file upload simulation
  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    // Check file type
    const fileExtension = file.name.split('.').pop()?.toLowerCase();
    if (['xlsx', 'xls', 'docx', 'doc'].includes(fileExtension || '')) {
      alert('检测到文档文件。请切换到顶部“文档翻译 (Doc)”标签页进行处理。');
      setActiveTab('document');
      return;
    }

    setIsUploading(true);
    try {
      const result = await performOCR(file, ocrLang);
      setSelectedInvoice(result);
    } catch (error) {
      console.error('OCR Error:', error);
      alert(error instanceof Error ? error.message : '识别失败');
    } finally {
      setIsUploading(false);
      // Reset input value to allow re-uploading same file
      e.target.value = '';
    }
  };

  return (
    <div className="h-screen flex flex-col font-sans bg-slate-50 overflow-hidden">
      {/* Header */}
      <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 sticky top-0 z-50 shrink-0">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-sunwoda-blue rounded-lg flex items-center justify-center text-white font-bold text-xl">
            S
          </div>
          <div>
            <h1 className="text-lg font-bold text-slate-900 tracking-tight">欣旺达财经共享平台</h1>
            <p className="text-xs text-slate-500 font-medium">智能翻译演示系统 v1.0</p>
          </div>
        </div>
        
        <div className="flex items-center gap-6">
          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600">
            <button 
              onClick={() => setActiveTab('ocr')} 
              className={`transition-colors pb-1 ${activeTab === 'ocr' ? 'text-sunwoda-blue border-b-2 border-sunwoda-blue font-bold' : 'hover:text-sunwoda-blue'}`}
            >
              单据识别 (OCR)
            </button>
            <button 
              onClick={() => setActiveTab('document')} 
              className={`transition-colors pb-1 ${activeTab === 'document' ? 'text-sunwoda-blue border-b-2 border-sunwoda-blue font-bold' : 'hover:text-sunwoda-blue'}`}
            >
              文档翻译 (Doc)
            </button>
            <a href="#" className="hover:text-sunwoda-blue transition-colors">财务报表</a>
          </nav>
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-full bg-slate-200 flex items-center justify-center">
              <History size={16} className="text-slate-600" />
            </div>
            <div className="w-8 h-8 rounded-full bg-sunwoda-blue/10 flex items-center justify-center">
              <span className="text-xs font-bold text-sunwoda-blue">FT</span>
            </div>
          </div>
        </div>
      </header>

      <main className="flex-1 flex overflow-hidden relative">
        {activeTab === 'ocr' ? (
          <>
        {/* Sidebar */}
        <aside className="w-72 bg-white border-r border-slate-200 flex flex-col hidden lg:flex shrink-0">
          <div className="p-4 border-b border-slate-100">
            <label className="w-full flex flex-col items-center justify-center h-32 border-2 border-dashed border-slate-200 rounded-xl hover:border-sunwoda-blue hover:bg-blue-50 transition-all cursor-pointer group">
              <div className="flex flex-col items-center justify-center pt-5 pb-6">
                <Upload className="w-8 h-8 text-slate-400 group-hover:text-sunwoda-blue mb-2" />
                <p className="text-xs text-slate-500 group-hover:text-sunwoda-blue font-medium">点击或拖拽上传发票</p>
                <p className="text-[10px] text-slate-400 mt-1">支持 PNG, JPG, PDF</p>
              </div>
              <input type="file" className="hidden" accept=".jpg,.jpeg,.png,.pdf" onChange={handleUpload} />
            </label>
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            <div className="flex items-center justify-between text-xs font-bold text-slate-400 uppercase tracking-wider">
              <span>历史记录</span>
              <Search size={14} />
            </div>
            
            <div className="space-y-2">
              {MOCK_INVOICES.map((inv) => (
                <button
                  key={inv.id}
                  onClick={() => setSelectedInvoice(inv)}
                  className={`w-full flex items-center gap-3 p-3 rounded-xl transition-all text-left ${
                    selectedInvoice?.id === inv.id 
                      ? 'bg-sunwoda-blue text-white shadow-lg shadow-blue-200' 
                      : 'hover:bg-slate-50 text-slate-700'
                  }`}
                >
                  <FileText size={18} className={selectedInvoice?.id === inv.id ? 'text-white' : 'text-slate-400'} />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-semibold truncate">{inv.name}</p>
                    <p className={`text-[10px] ${selectedInvoice?.id === inv.id ? 'text-blue-100' : 'text-slate-400'}`}>
                      {inv.language} • 2024-03-06
                    </p>
                  </div>
                  <ChevronRight size={14} className="opacity-50" />
                </button>
              ))}
            </div>
          </div>

          <div className="p-4 bg-slate-50 m-4 rounded-xl border border-slate-200">
            <div className="flex items-center gap-2 mb-2">
              <Info size={14} className="text-sunwoda-blue" />
              <span className="text-xs font-bold text-slate-700">演示说明</span>
            </div>
            <p className="text-[10px] text-slate-500 leading-relaxed">
              本系统采用 PaddleOCR-VL 视觉大模型进行结构化提取，支持多语言实时翻译与财务合规性校验。
            </p>
          </div>
        </aside>

        {/* Main Content Area */}
        <div className="flex-1 flex flex-col overflow-hidden relative">
          {/* Toolbar */}
          <div className="h-12 bg-white border-b border-slate-200 flex items-center justify-between px-6">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2 text-sm font-medium text-slate-600">
                <Languages size={16} className="text-sunwoda-blue" />
                <span>源语言: 
                  <select 
                    value={ocrLang} 
                    onChange={(e) => setOcrLang(e.target.value)}
                    className="ml-2 bg-slate-50 border border-slate-200 rounded px-2 py-0.5 text-xs font-bold text-slate-700 focus:outline-none focus:border-sunwoda-blue"
                  >
                    <option value="ch">中英文混合 (Default)</option>
                    <option value="en">English (英文)</option>
                    <option value="japan">Japanese (日语)</option>
                    <option value="korean">Korean (韩语)</option>
                    <option value="french">French (法语)</option>
                    <option value="german">German (德语)</option>
                    <option value="hi">Hindi (印地语)</option>
                    <option value="vi">Vietnamese (越南语)</option>
                  </select>
                </span>
              </div>
              <ArrowRight size={14} className="text-slate-300" />
              <div className="flex items-center gap-2 text-sm font-medium text-slate-600">
                <CheckCircle2 size={16} className="text-emerald-500" />
                <span>目标语言: <span className="text-slate-900">中文 (简体)</span></span>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button 
                onClick={() => setShowOverlayTranslation(!showOverlayTranslation)}
                className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                  showOverlayTranslation ? 'bg-sunwoda-blue text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                <Languages size={14} />
                译文回填: {showOverlayTranslation ? '开启' : '关闭'}
              </button>
              <button 
                onClick={() => setShowMapping(!showMapping)}
                className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                  showMapping ? 'bg-sunwoda-blue text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                <MousePointer2 size={14} />
                连线对照: {showMapping ? '开启' : '关闭'}
              </button>
              <button className="p-1.5 hover:bg-slate-100 rounded-lg text-slate-500">
                <Maximize2 size={16} />
              </button>
            </div>
          </div>

          {/* Dual Pane View */}
          <div className="flex-1 flex overflow-hidden p-6 gap-6 bg-slate-50 relative">
            {isUploading && (
              <div className="absolute inset-0 z-50 bg-white/80 backdrop-blur-sm flex flex-col items-center justify-center">
                <motion.div 
                  animate={{ rotate: 360 }}
                  transition={{ repeat: Infinity, duration: 1, ease: "linear" }}
                  className="w-12 h-12 border-4 border-sunwoda-blue border-t-transparent rounded-full mb-4"
                />
                <p className="text-sm font-bold text-slate-700">正在进行智能 OCR 识别与翻译...</p>
              </div>
            )}

            {/* Left Pane: Original Image */}
            <div className="flex-1 bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden flex flex-col relative group min-h-0">
              <div className="p-3 border-b border-slate-100 flex items-center justify-between bg-white sticky top-0 z-10 shrink-0">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">原始单据</span>
                <div className="flex gap-1">
                  <div className="w-2 h-2 rounded-full bg-slate-200"></div>
                  <div className="w-2 h-2 rounded-full bg-slate-200"></div>
                  <div className="w-2 h-2 rounded-full bg-slate-200"></div>
                </div>
              </div>
              
              <div 
                ref={leftPaneRef}
                className="flex-1 overflow-auto p-8 relative scrollbar-hide"
              >
                <div className="relative inline-block min-w-full">
                  <img 
                    src={selectedInvoice?.imageUrl} 
                    alt="Invoice" 
                    className="max-w-full h-auto rounded shadow-lg"
                    referrerPolicy="no-referrer"
                  />
                  
                  {/* OCR Bounding Boxes Overlay / Translation Overlay */}
                  <div className="absolute inset-0 w-full h-full pointer-events-none">
                    {selectedInvoice?.results.map((res) => (
                      <div key={res.id} className="absolute" style={{
                        left: `${res.bbox.x}%`,
                        top: `${res.bbox.y}%`,
                        width: `${res.bbox.width}%`,
                        height: `${res.bbox.height}%`
                      }}>
                        {showOverlayTranslation ? (
                          <div 
                            className="w-full h-full bg-white/90 flex items-center justify-center overflow-hidden p-0.5 border border-slate-200 shadow-sm pointer-events-auto hover:z-50 hover:scale-110 hover:shadow-md transition-all cursor-default"
                            title={`原文: ${res.text}`}
                          >
                            <span className="text-[8px] md:text-[10px] font-bold text-slate-900 leading-tight text-center line-clamp-2">
                              {res.translation}
                            </span>
                          </div>
                        ) : (
                          <div
                            className={`w-full h-full border transition-all duration-300 pointer-events-auto cursor-pointer relative ${
                              hoveredResultId === res.id 
                                ? 'bg-sunwoda-blue/20 border-sunwoda-blue border-2' 
                                : 'bg-transparent border-sunwoda-blue/30 border hover:border-sunwoda-blue/60'
                            }`}
                            title={res.text}
                            onMouseEnter={() => {
                              setHoveredResultId(res.id);
                              setHoverSource('image');
                            }}
                            onMouseLeave={() => {
                              setHoveredResultId(null);
                              setHoverSource(null);
                            }}
                          >
                            {hoveredResultId === res.id && (
                              <div className="absolute left-0 -top-8 bg-slate-900/90 text-white text-xs px-2 py-1 rounded shadow-lg whitespace-nowrap z-50 pointer-events-none">
                                {res.text}
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* Right Pane: Translation Results */}
            <div className="flex-1 bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden flex flex-col relative min-h-0">
              <div className="p-3 border-b border-slate-100 flex items-center justify-between bg-white sticky top-0 z-10 shrink-0">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">翻译结果</span>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-bold px-2 py-0.5 bg-emerald-100 text-emerald-700 rounded-full">已校验</span>
                </div>
              </div>

              <div 
                ref={rightPaneRef}
                className="flex-1 overflow-y-auto p-6 space-y-4 relative"
              >
                <AnimatePresence mode="popLayout">
                  {selectedInvoice?.results.map((res, index) => (
                    <motion.div
                      key={res.id}
                      initial={{ opacity: 0, x: 20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: index * 0.1 }}
                      onMouseEnter={() => {
                        setHoveredResultId(res.id);
                        setHoverSource('list');
                      }}
                      onMouseLeave={() => {
                        setHoveredResultId(null);
                        setHoverSource(null);
                      }}
                      className={`p-4 rounded-xl border transition-all duration-300 cursor-pointer ${
                        hoveredResultId === res.id 
                          ? 'border-sunwoda-blue bg-blue-50 shadow-md ring-1 ring-sunwoda-blue/20' 
                          : 'border-slate-100 hover:border-slate-200 bg-slate-50/50'
                      }`}
                      id={`translation-${res.id}`}
                    >
                      <div className="flex items-start justify-between mb-2">
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-tighter">原文</span>
                        <div className="w-5 h-5 rounded-full bg-white border border-slate-200 flex items-center justify-center text-[10px] font-bold text-slate-400">
                          {index + 1}
                        </div>
                      </div>
                      <p className="text-xs font-mono text-slate-500 mb-3 break-words">{res.text}</p>
                      
                      <div className="h-px bg-slate-200 w-full mb-3"></div>
                      
                      <div className="flex items-start justify-between mb-1">
                        <span className="text-[10px] font-bold text-sunwoda-blue uppercase tracking-tighter">译文</span>
                      </div>
                      <p className="text-sm font-bold text-slate-900 leading-relaxed">{res.translation}</p>
                    </motion.div>
                  ))}
                </AnimatePresence>
              </div>
            </div>

            {/* Dynamic Connecting Lines (SVG Overlay) */}
            {showMapping && hoveredResultId && (
              <ConnectingLines 
                hoveredId={hoveredResultId} 
                invoice={selectedInvoice} 
                leftPaneRef={leftPaneRef}
                rightPaneRef={rightPaneRef}
              />
            )}
          </div>
        </div>
          </>
        ) : (
          <DocumentTranslator />
        )}
      </main>

      {/* Footer / Status Bar */}
      <footer className="h-8 bg-white border-t border-slate-200 px-6 flex items-center justify-between text-[10px] font-medium text-slate-400">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1.5">
            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500"></div>
            <span>OCR 引擎已就绪 (PaddleOCR-VL)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500"></div>
            <span>翻译服务已连接 (Sunwoda-LLM)</span>
          </div>
        </div>
        <div>
          © 2024 欣旺达财经共享平台 • 数字化转型部
        </div>
      </footer>
    </div>
  );
}

// Sub-component for drawing the connecting Bezier curves
function ConnectingLines({ 
  hoveredId, 
  invoice, 
  leftPaneRef, 
  rightPaneRef 
}: { 
  hoveredId: string, 
  invoice: InvoiceData | null, 
  leftPaneRef: React.RefObject<HTMLDivElement | null>,
  rightPaneRef: React.RefObject<HTMLDivElement | null>
}) {
  const [coords, setCoords] = useState<{ x1: number, y1: number, x2: number, y2: number } | null>(null);

  useEffect(() => {
    const updateCoords = () => {
      if (!hoveredId || !invoice || !leftPaneRef.current || !rightPaneRef.current) return;

      const result = invoice.results.find(r => r.id === hoveredId);
      if (!result) return;

      // Get left point (center of the bounding box)
      const leftPane = leftPaneRef.current;
      const img = leftPane.querySelector('img');
      if (!img) return;

      const imgRect = img.getBoundingClientRect();
      const paneRect = leftPane.parentElement?.getBoundingClientRect();
      if (!paneRect) return;

      const x1 = imgRect.left + (result.bbox.x + result.bbox.width) * imgRect.width / 100;
      const y1 = imgRect.top + (result.bbox.y + result.bbox.height / 2) * imgRect.height / 100;

      // Get right point (left edge of the translation card)
      const targetCard = document.getElementById(`translation-${hoveredId}`);
      if (!targetCard) return;

      const cardRect = targetCard.getBoundingClientRect();
      const x2 = cardRect.left;
      const y2 = cardRect.top + cardRect.height / 2;

      // Convert to relative coordinates for the overlay SVG
      const overlayRect = leftPane.parentElement?.parentElement?.getBoundingClientRect();
      if (!overlayRect) return;

      setCoords({
        x1: x1 - overlayRect.left,
        y1: y1 - overlayRect.top,
        x2: x2 - overlayRect.left,
        y2: y2 - overlayRect.top
      });
    };

    updateCoords();
    window.addEventListener('resize', updateCoords);
    // Also update on scroll of panes
    const leftPane = leftPaneRef.current;
    const rightPane = rightPaneRef.current;
    leftPane?.addEventListener('scroll', updateCoords);
    rightPane?.addEventListener('scroll', updateCoords);

    return () => {
      window.removeEventListener('resize', updateCoords);
      leftPane?.removeEventListener('scroll', updateCoords);
      rightPane?.removeEventListener('scroll', updateCoords);
    };
  }, [hoveredId, invoice, leftPaneRef, rightPaneRef]);

  if (!coords) return null;

  const { x1, y1, x2, y2 } = coords;
  const cp1x = x1 + (x2 - x1) * 0.5;
  const cp2x = x1 + (x2 - x1) * 0.5;

  return (
    <svg className="absolute inset-0 w-full h-full pointer-events-none z-40">
      <defs>
        <linearGradient id="lineGradient" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stopColor="#0052D9" stopOpacity="0.8" />
          <stop offset="100%" stopColor="#0052D9" stopOpacity="0.4" />
        </linearGradient>
        <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="2" result="blur" />
          <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
      </defs>
      <motion.path
        initial={{ pathLength: 0, opacity: 0 }}
        animate={{ pathLength: 1, opacity: 1 }}
        d={`M ${x1} ${y1} C ${cp1x} ${y1}, ${cp2x} ${y2}, ${x2} ${y2}`}
        stroke="url(#lineGradient)"
        strokeWidth="3"
        fill="none"
        filter="url(#glow)"
      />
      <motion.circle
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        cx={x1}
        cy={y1}
        r="4"
        fill="#0052D9"
      />
      <motion.circle
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        cx={x2}
        cy={y2}
        r="4"
        fill="#0052D9"
      />
    </svg>
  );
}

