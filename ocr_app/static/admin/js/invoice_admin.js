/**
 * Invoice OCR Admin JavaScript
 * 增强文件上传体验
 */

(function($) {
    'use strict';
    
    $(document).ready(function() {
        // 文件上传处理
        $('input[type="file"]').on('change', function() {
            var file = this.files[0];
            if (file) {
                // 显示文件信息
                var fileName = file.name;
                var fileSize = formatFileSize(file.size);
                var filePath = 'media/invoices/' + fileName;
                
                // 更新隐藏字段
                $('#id_file_name').val(fileName);
                $('#id_file_path').val(filePath);
                $('#id_file_size').val(file.size);
                
                // 显示文件信息
                showFileInfo(fileName, fileSize, filePath);
            }
        });
        
        // 显示文件信息
        function showFileInfo(name, size, path) {
            var infoHtml = '<div class="file-info" style="margin-top: 10px; padding: 10px; background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 4px;">' +
                '<h4>文件信息</h4>' +
                '<p><strong>文件名:</strong> ' + name + '</p>' +
                '<p><strong>文件大小:</strong> ' + size + '</p>' +
                '<p><strong>文件路径:</strong> ' + path + '</p>' +
                '</div>';
            
            // 移除之前的文件信息
            $('.file-info').remove();
            
            // 添加新的文件信息
            $('input[type="file"]').after(infoHtml);
        }
        
        // 格式化文件大小
        function formatFileSize(bytes) {
            if (bytes === 0) return '0 Bytes';
            var k = 1024;
            var sizes = ['Bytes', 'KB', 'MB', 'GB'];
            var i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
        }
        
        // 处理配置建议
        $('select[name="ocr_engine"]').on('change', function() {
            var engine = $(this).val();
            var llmProvider = $('select[name="llm_provider"]');
            
            // 根据OCR引擎推荐LLM提供商
            if (engine === 'google_document_ai') {
                llmProvider.val('google');
            } else if (engine === 'aws_textract') {
                llmProvider.val('aws');
            } else {
                llmProvider.val('openai');
            }
        });
        
        // 添加处理按钮
        if ($('#id_status').length && $('#id_status').val() === 'pending') {
            var processButton = '<button type="button" class="btn btn-primary" id="process-invoice-btn" style="margin-top: 10px;">开始处理发票</button>';
            $('input[name="_save"]').after(processButton);
            
            $('#process-invoice-btn').on('click', function() {
                if (confirm('确定要开始处理这个发票吗？')) {
                    // 这里可以添加AJAX调用来启动处理
                    alert('处理已开始，请稍后查看结果');
                }
            });
        }
    });
})(django.jQuery);
