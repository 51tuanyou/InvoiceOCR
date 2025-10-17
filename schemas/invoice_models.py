"""
Pydantic models for invoice data structure.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class LineItem(BaseModel):
    """单一行项目的详细信息"""
    classification: Optional[str] = Field(None, description="商品分类，如 'COMPUTER, SMARTPHONE'")
    product_description: str = Field(..., description="产品描述，如 'MBA 15 MDN/10C CPU/10C GPU/24GB/1TB/KB-US/ITP' 或 'ThinkPad T16 G3'")
    product_number: Optional[str] = Field(None, description="产品编号/SKU，如 'Z1DH' 或 '21MN0065MY'")
    quantity_shipped: int = Field(..., description="发货数量")
    serial_number: Optional[str] = Field(None, description="产品序列号，如 'FG9216QWO7'")
    unit_price: float = Field(..., description="单价 (Value Per Unit/Unit Price)")
    extended_value: float = Field(..., description="行项目不含税总价值 (Extended Value)")
    tax_rate: float = Field(..., description="行项目税率，如 0.00%")
    tax_value: float = Field(..., description="行项目税值")
    total_value_incl_tax: float = Field(..., description="行项目含税总价值")


class PartyInfo(BaseModel):
    """供应商、买方或收件人的通用信息结构"""
    name: str = Field(..., description="名称 (Supplier Name / Buyer Name / Recipient Name)")
    address_line1: str = Field(..., description="地址第一行（街道/楼层）")
    address_line2: Optional[str] = Field(None, description="地址第二行（城市/区域）")
    postal_code: Optional[str] = Field(None, description="邮政编码")
    country_code: Optional[str] = Field(None, description="国家代码，如 'MY'")
    tax_id_no: Optional[str] = Field(None, description="税务识别号/TIN/SST No.")
    registration_no: Optional[str] = Field(None, description="公司注册号")
    contact_number: Optional[str] = Field(None, description="联系电话")


class InvoiceData(BaseModel):
    """完整的发票数据结构"""
    
    # --- 基础信息 ---
    invoice_file_name: str = Field(..., description="来源文件名称")
    unique_invoice_number: str = Field(..., description="唯一的发票号码，如 '90N4RSST8MVC799ETMHBS17K10' 或 'H121058044'")
    invoice_date: str = Field(..., description="发票日期和时间，格式如 '08/10/2025 08:00:00' 或 '14-Aug-2025'")
    due_date: str = Field(..., description="发票到期日")
    purchase_order_number: Optional[str] = Field(None, description="采购订单号 (PO No)，如 'R7422213857268'")
    
    # --- 交易方信息 ---
    supplier_info: PartyInfo = Field(..., description="供应商信息")
    buyer_info: PartyInfo = Field(..., description="买方/账单信息 (Sold To / Invoice To)")
    ship_to_info: PartyInfo = Field(..., description="收货人/送货信息 (Ship To)")
    
    # --- 交易明细 ---
    invoice_currency_code: str = Field(..., description="发票币种代码，如 'MYR'")
    line_items: List[LineItem] = Field(..., description="所有行项目列表")
    
    # --- 财务汇总 ---
    total_value_excl_tax: float = Field(..., description="总价（不含税）")
    total_tax_value: float = Field(..., description="总税额")
    total_payable_value: float = Field(..., description="应付总金额 (Total Value Incl Tax / Amount Payable)")


class OCRResult(BaseModel):
    """OCR处理结果"""
    text: str = Field(..., description="提取的文本内容")
    confidence: float = Field(..., description="置信度分数")
    engine: str = Field(..., description="使用的OCR引擎")
    processing_time: float = Field(..., description="处理时间（秒）")


class ProcessingStatus(BaseModel):
    """处理状态"""
    status: str = Field(..., description="处理状态: pending, processing, completed, failed")
    message: Optional[str] = Field(None, description="状态消息")
    progress: int = Field(0, description="处理进度百分比")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class InvoiceProcessingRequest(BaseModel):
    """发票处理请求"""
    file_path: str = Field(..., description="文件路径")
    ocr_engine: str = Field(..., description="OCR引擎")
    llm_provider: str = Field(..., description="LLM提供商")
    model_name: Optional[str] = Field(None, description="模型名称")
    language: str = Field(default="en", description="语言代码")


class InvoiceProcessingResponse(BaseModel):
    """发票处理响应"""
    success: bool = Field(..., description="是否成功")
    invoice_data: Optional[InvoiceData] = Field(None, description="解析的发票数据")
    ocr_result: Optional[OCRResult] = Field(None, description="OCR结果")
    error_message: Optional[str] = Field(None, description="错误消息")
    processing_time: float = Field(..., description="总处理时间（秒）")
