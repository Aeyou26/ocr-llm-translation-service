import { InvoiceData } from './types';

export const MOCK_INVOICES: InvoiceData[] = [
  {
    id: 'inv-001',
    name: '英文发票示例 (English)',
    language: '英语',
    imageUrl: 'https://picsum.photos/seed/invoice1/800/1000',
    results: [
      {
        id: '1',
        text: 'INVOICE',
        translation: '发票',
        bbox: { x: 10, y: 5, width: 20, height: 5 },
      },
      {
        id: '2',
        text: 'Accommodation Fees',
        translation: '住宿费',
        bbox: { x: 10, y: 20, width: 30, height: 4 },
      },
      {
        id: '3',
        text: 'Ride-hailing Service',
        translation: '网约车服务',
        bbox: { x: 10, y: 26, width: 35, height: 4 },
      },
      {
        id: '4',
        text: 'Parking Fee',
        translation: '停车费',
        bbox: { x: 10, y: 32, width: 20, height: 4 },
      },
      {
        id: '5',
        text: 'Total Amount: $250.00',
        translation: '总金额: 250.00 美元',
        bbox: { x: 60, y: 85, width: 30, height: 5 },
      },
    ],
  },
  {
    id: 'inv-002',
    name: '西班牙语发票 (Spanish)',
    language: '西班牙语',
    imageUrl: 'https://picsum.photos/seed/invoice2/800/1000',
    results: [
      {
        id: 's1',
        text: 'FACTURA',
        translation: '发票',
        bbox: { x: 10, y: 5, width: 20, height: 5 },
      },
      {
        id: 's2',
        text: 'Gastos de Alojamiento',
        translation: '住宿费用',
        bbox: { x: 10, y: 20, width: 35, height: 4 },
      },
      {
        id: 's3',
        text: 'Servicio de Transporte',
        translation: '交通服务',
        bbox: { x: 10, y: 26, width: 35, height: 4 },
      },
      {
        id: 's4',
        text: 'Importe Total: €180.00',
        translation: '总计金额: 180.00 欧元',
        bbox: { x: 60, y: 85, width: 30, height: 5 },
      },
    ],
  },
];
