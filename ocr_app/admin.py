"""
Django admin configuration for OCR app.
"""

import os
from django.contrib import admin
from django.utils.html import format_html
from django import forms
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
from services.csv_export_service import CSVExportService
from .models import (
    InvoiceProcessingJob,
    InvoiceData,
    PartyInfo,
    LineItem,
    ProcessingLog
)


class InvoiceProcessingJobForm(forms.ModelForm):
    """Custom form for InvoiceProcessingJob with file upload support."""
    
    file_upload = forms.FileField(
        label="上传发票文件",
        help_text="支持 PDF, JPG, PNG, TIFF, BMP 格式，最大 10MB",
        required=False,
        widget=forms.FileInput(attrs={
            'accept': '.pdf,.jpg,.jpeg,.png,.tiff,.bmp',
            'class': 'file-input'
        })
    )
    
    class Meta:
        model = InvoiceProcessingJob
        fields = [
            'user', 'file_upload', 'file_name', 'file_path', 'file_size',
            'ocr_engine', 'llm_provider', 'llm_model', 'status'
        ]
        widgets = {
            'file_name': forms.TextInput(attrs={'readonly': True}),
            'file_path': forms.TextInput(attrs={'readonly': True}),
            'file_size': forms.NumberInput(attrs={'readonly': True}),
        }

    OCR_ENGINE_CHOICES = [
        ('tesseract', 'Tesseract'),
        ('paddleocr', 'PaddleOCR'),
        ('google_document_ai', 'Google Document AI'),
        ('aws_textract', 'AWS Textract'),
    ]

    ocr_engine = forms.ChoiceField(
        choices=OCR_ENGINE_CHOICES,
        label='OCR Engine',
        help_text='选择要使用的OCR引擎'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 如果是新建，隐藏只读字段
        if not self.instance.pk:
            self.fields['file_name'].widget.attrs['style'] = 'display:none'
            self.fields['file_path'].widget.attrs['style'] = 'display:none'
            self.fields['file_size'].widget.attrs['style'] = 'display:none'
    
    def clean_file_upload(self):
        """验证上传的文件"""
        file = self.cleaned_data.get('file_upload')
        if file:
            # 检查文件大小 (10MB)
            if file.size > 10 * 1024 * 1024:
                raise forms.ValidationError("文件大小不能超过 10MB")
            
            # 检查文件扩展名
            allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.bmp']
            file_extension = os.path.splitext(file.name)[1].lower()
            if file_extension not in allowed_extensions:
                raise forms.ValidationError(
                    f"不支持的文件格式。支持的格式: {', '.join(allowed_extensions)}"
                )
        return file
    
    def save(self, commit=True):
        """保存时处理文件上传"""
        instance = super().save(commit=False)
        
        # 处理文件上传
        uploaded_file = self.cleaned_data.get('file_upload')
        if uploaded_file:
            # 创建上传目录
            upload_dir = os.path.join(settings.MEDIA_ROOT, 'invoices')
            os.makedirs(upload_dir, exist_ok=True)
            
            # 保存文件
            file_path = os.path.join(upload_dir, uploaded_file.name)
            with open(file_path, 'wb') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            
            # 自动填充字段
            instance.file_name = uploaded_file.name
            instance.file_path = file_path
            instance.file_size = uploaded_file.size
        
        if commit:
            instance.save()
        return instance


@admin.register(InvoiceProcessingJob)
class InvoiceProcessingJobAdmin(admin.ModelAdmin):
    form = InvoiceProcessingJobForm
    list_display = [
        'id', 'file_name', 'status', 'ocr_engine', 'llm_provider',
        'progress', 'created_at', 'completed_at'
    ]
    list_filter = ['status', 'ocr_engine', 'llm_provider', 'created_at']
    search_fields = ['file_name', 'file_path']
    readonly_fields = ['created_at', 'updated_at', 'started_at', 'completed_at']
    actions = ['export_selected_invoices_csv']
    
    fieldsets = (
        ('文件上传', {
            'fields': ('user', 'file_upload'),
            'description': '选择要处理的发票文件，系统将自动填充文件名、路径和大小'
        }),
        ('文件信息', {
            'fields': ('file_name', 'file_path', 'file_size'),
            'classes': ('collapse',)
        }),
        ('处理配置', {
            'fields': ('ocr_engine', 'llm_provider', 'llm_model')
        }),
        ('状态信息', {
            'fields': ('status', 'progress', 'error_message')
        }),
        ('时间戳', {
            'fields': ('created_at', 'updated_at', 'started_at', 'completed_at'),
            'classes': ('collapse',)
        }),
        ('OCR结果', {
            'fields': ('ocr_text', 'ocr_confidence', 'ocr_processing_time'),
            'classes': ('collapse',)
        }),
        ('元数据', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
    )
    
    def get_form(self, request, obj=None, **kwargs):
        """根据是否为新建对象调整表单"""
        form = super().get_form(request, obj, **kwargs)
        if obj is None:  # 新建对象
            # 隐藏文件信息字段，因为会通过上传自动填充
            form.base_fields['file_name'].widget.attrs['style'] = 'display:none'
            form.base_fields['file_path'].widget.attrs['style'] = 'display:none'
            form.base_fields['file_size'].widget.attrs['style'] = 'display:none'
        return form
    
    def save_model(self, request, obj, form, change):
        """保存模型时自动启动处理任务"""
        super().save_model(request, obj, form, change)
        
        # 如果是新创建的任务且状态为pending，启动真实处理任务
        if not change and obj.status == 'pending':
            from tasks.invoice_processing import process_invoice_task
            process_invoice_task.delay(obj.id)
            self.message_user(request, f"发票处理任务已启动 (Job ID: {obj.id})，正在进行OCR与LLM解析")

    def export_selected_invoices_csv(self, request, queryset):
        """Admin 动作：导出所选任务的发票数据为 CSV（含行项目与参与方）。"""
        service = CSVExportService()
        return service.export_invoices(
            jobs=queryset,
            include_line_items=True,
            include_parties=True,
            include_processing_info=True
        )
    export_selected_invoices_csv.short_description = '导出所选为 CSV（含明细与参与方）'
    
    class Media:
        js = ('admin/js/invoice_admin.js',)
        css = {
            'all': ('admin/css/invoice_admin.css',)
        }


@admin.register(InvoiceData)
class InvoiceDataAdmin(admin.ModelAdmin):
    list_display = [
        'unique_invoice_number', 'invoice_file_name', 'invoice_date',
        'total_payable_value', 'invoice_currency_code', 'created_at'
    ]
    list_filter = ['invoice_currency_code', 'created_at']
    search_fields = ['unique_invoice_number', 'invoice_file_name']
    readonly_fields = ['created_at', 'updated_at', 'job']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('job')
    
    def has_add_permission(self, request):
        """禁止手动添加InvoiceData，只能通过处理任务自动创建"""
        return False
    
    def get_readonly_fields(self, request, obj=None):
        """所有字段都设为只读，因为这是解析结果"""
        if obj:  # 编辑现有对象
            return [f.name for f in self.model._meta.fields]
        return self.readonly_fields


@admin.register(PartyInfo)
class PartyInfoAdmin(admin.ModelAdmin):
    list_display = ['party_type', 'name', 'country_code', 'tax_id_no']
    list_filter = ['party_type', 'country_code']
    search_fields = ['name', 'tax_id_no', 'registration_no']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('invoice_data')

    def get_readonly_fields(self, request, obj=None):
        """在编辑已有对象时，将 Party type 显示为只读文本；新建时可选择。"""
        if obj:
            return ['party_type']
        return []


@admin.register(LineItem)
class LineItemAdmin(admin.ModelAdmin):
    list_display = [
        'product_description', 'quantity_shipped', 'unit_price',
        'total_value_incl_tax', 'order'
    ]
    list_filter = ['classification', 'tax_rate']
    search_fields = ['product_description', 'product_number', 'serial_number']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('invoice_data')


@admin.register(ProcessingLog)
class ProcessingLogAdmin(admin.ModelAdmin):
    list_display = ['level', 'message_short', 'timestamp', 'job_id']
    list_filter = ['level', 'timestamp']
    search_fields = ['message', 'module', 'function']
    readonly_fields = ['timestamp']
    
    def message_short(self, obj):
        return obj.message[:100] + '...' if len(obj.message) > 100 else obj.message
    message_short.short_description = 'Message'
    
    def job_id(self, obj):
        return obj.job.id
    job_id.short_description = 'Job ID'
