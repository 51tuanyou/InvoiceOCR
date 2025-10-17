# InvoiceOCR 使用指南

## 🎯 正确的使用流程

### ❌ 错误做法
不要直接在 `InvoiceData` 中手动添加数据！这些数据应该通过OCR自动解析生成。

### ✅ 正确做法

#### 1. 创建处理任务
- 访问: http://localhost:8000/admin/ocr_app/invoiceprocessingjob/
- 点击 "Add" 创建新的处理任务
- 上传PDF发票文件
- 选择OCR引擎和LLM提供商
- 保存任务

#### 2. 自动处理流程
系统会自动执行以下步骤：
1. **OCR文字识别**: 从PDF中提取文本
2. **AI结构化解析**: 使用LLM提取结构化数据
3. **保存结果**: 自动创建 `InvoiceData` 记录

#### 3. 查看解析结果
- 访问: http://localhost:8000/admin/ocr_app/invoicedata/
- 查看自动生成的发票数据
- 所有字段都是通过OCR和AI自动填充的

## 📋 数据流程说明

```
PDF文件上传 → InvoiceProcessingJob → OCR处理 → LLM解析 → InvoiceData
     ↓              ↓                    ↓           ↓           ↓
   文件存储      处理任务记录         文本提取    结构化数据   最终结果
```

## 🔧 配置选项

### OCR引擎选择
- **Tesseract**: 免费，适合简单文档
- **PaddleOCR**: 高精度，适合复杂布局
- **Google Document AI**: 云服务，最高精度
- **AWS Textract**: 云服务，企业级

### LLM提供商选择
- **OpenAI**: GPT-4/GPT-3.5，通用性强
- **Google**: Gemini Pro，多语言支持
- **AWS**: Bedrock，企业级服务

## 📊 解析结果字段

系统会自动提取以下信息：

### 基础信息
- 发票号码 (unique_invoice_number)
- 发票日期 (invoice_date)
- 到期日期 (due_date)
- 采购订单号 (purchase_order_number)

### 交易方信息
- 供应商信息 (supplier_info)
- 买方信息 (buyer_info)
- 收货人信息 (ship_to_info)

### 财务信息
- 币种 (invoice_currency_code)
- 不含税总额 (total_value_excl_tax)
- 税额 (total_tax_value)
- 应付总额 (total_payable_value)

### 行项目
- 产品描述 (product_description)
- 数量 (quantity_shipped)
- 单价 (unit_price)
- 税额 (tax_value)

## 🚀 快速开始

1. **启动服务器**: `python manage.py runserver`
2. **访问管理后台**: http://localhost:8000/admin/
3. **登录**: admin / admin123
4. **创建处理任务**: Invoice Processing Jobs → Add
5. **上传PDF文件**: 拖拽或选择文件
6. **等待处理完成**: 查看状态变化
7. **查看结果**: Invoice Data → 查看解析结果

## ⚠️ 注意事项

- `InvoiceData` 是只读的，不能手动编辑
- 所有数据都通过OCR和AI自动生成
- 处理时间取决于文件大小和选择的引擎
- 确保配置了正确的API密钥
