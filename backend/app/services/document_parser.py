"""
文档解析服务 - 支持 PDF、Word、TXT 等格式
"""
import os
from typing import Optional, Tuple


class DocumentParser:
    """文档解析器"""

    @staticmethod
    def parse_file(file_path: str) -> Tuple[str, str]:
        """
        解析文件，返回 (标题，内容)
        
        支持的格式：
        - .pdf - PDF 文档
        - .docx - Word 文档
        - .txt - 文本文件
        - .md - Markdown 文件
        """
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            return DocumentParser._parse_pdf(file_path)
        elif ext == '.docx':
            return DocumentParser._parse_docx(file_path)
        elif ext == '.txt' or ext == '.md':
            return DocumentParser._parse_txt(file_path)
        else:
            raise ValueError(f"不支持的文件格式：{ext}")

    @staticmethod
    def _parse_pdf(file_path: str) -> Tuple[str, str]:
        """解析 PDF 文件"""
        try:
            from PyPDF2 import PdfReader
            
            reader = PdfReader(file_path)
            text_parts = []
            
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    text_parts.append(f"--- 第 {i+1} 页 ---\n{text}")
            
            content = "\n\n".join(text_parts)
            title = os.path.basename(file_path)
            
            return (title, content)
        except Exception as e:
            raise Exception(f"PDF 解析失败：{e}")

    @staticmethod
    def _parse_docx(file_path: str) -> Tuple[str, str]:
        """解析 Word 文件"""
        try:
            from docx import Document
            
            doc = Document(file_path)
            
            # 提取标题（第一个非空段落）
            title = os.path.basename(file_path)
            for para in doc.paragraphs:
                if para.text.strip():
                    title = para.text.strip()
                    break
            
            # 提取正文内容
            content_parts = []
            for para in doc.paragraphs:
                if para.text.strip():
                    content_parts.append(para.text)
            
            # 提取表格内容
            for table in doc.tables:
                content_parts.append("\n【表格内容】")
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    if row_text:
                        content_parts.append(row_text)
            
            content = "\n\n".join(content_parts)
            return (title, content)
        except Exception as e:
            raise Exception(f"Word 文档解析失败：{e}")

    @staticmethod
    def _parse_txt(file_path: str) -> Tuple[str, str]:
        """解析文本文件"""
        try:
            # 尝试不同编码读取
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                        title = os.path.basename(file_path)
                        # 第一行作为标题
                        lines = content.strip().split('\n')
                        if lines and lines[0].strip():
                            title = lines[0].strip()
                        return (title, content)
                except UnicodeDecodeError:
                    continue
            
            raise Exception("无法识别文件编码")
        except Exception as e:
            raise Exception(f"文本文件解析失败：{e}")

    @staticmethod
    def get_supported_formats() -> list:
        """返回支持的文件格式"""
        return ['.pdf', '.docx', '.txt', '.md']
