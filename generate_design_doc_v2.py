#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智慧水利应用系统 - 详细设计报告 V2 生成脚本
生成工具：python-docx
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

def set_cell_border(cell, **kwargs):
    """设置单元格边框"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    
    # 创建边框元素
    tcBorders = tcPr.first_child_found_in('w:tcBorders')
    if tcBorders is None:
        tcBorders = parse_xml(r'<w:tcBorders %s/>' % nsdecls('w'))
        tcPr.append(tcBorders)
    
    for edge in ('top', 'left', 'bottom', 'right'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = parse_xml(r'<w:{} {}/>'.format(edge, nsdecls('w')))
                tcBorders.append(element)
            
            for key in edge_data:
                element.set(qn('w:{}'.format(key)), str(edge_data[key]))

def generate_document():
    """生成详细设计报告文档"""
    doc = Document()
    
    # 设置文档样式
    doc.styles['Normal'].font.name = '宋体'
    doc.styles['Normal'].font.size = Pt(12)
    doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    # ==================== 封面 ====================
    title = doc.add_heading('智慧水利应用系统', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_paragraph('详细设计报告（V2.0）')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size = Pt(16)
    
    doc.add_paragraph('\n\n\n\n\n')
    
    info_table = doc.add_table(rows=6, cols=2)
    info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_table.style = 'Table Grid'
    
    info_data = [
        ('项目名称：', '智慧水利应用系统'),
        ('副标题：', '基于大语言模型的多轮智能水利方案生成系统'),
        ('版本号：', 'V2.0'),
        ('开发团队：', '第 21 组'),
        ('生成日期：', '2026 年 4 月'),
        ('密级：', '内部公开'),
    ]
    
    for i, (label, value) in enumerate(info_data):
        info_table.rows[i].cells[0].text = label
        info_table.rows[i].cells[1].text = value
        info_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
    
    doc.add_page_break()
    
    # ==================== 修订记录 ====================
    doc.add_heading('修订记录', level=1)
    
    revision_table = doc.add_table(rows=3, cols=5)
    revision_table.style = 'Table Grid'
    
    headers = ['版本', '日期', '作者', '修订内容', '审核状态']
    for i, header in enumerate(headers):
        revision_table.rows[0].cells[i].text = header
        revision_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    revisions = [
        ('V1.0', '2026-03-15', '张三', '初稿', '已通过'),
        ('V2.0', '2026-04-29', '第 21 组', '补充 API 接口定义、错误码、数据库设计、业务逻辑、AI 算法、测试设计', '待审核'),
    ]
    
    for i, rev in enumerate(revisions):
        for j, cell_data in enumerate(rev):
            revision_table.rows[i+1].cells[j].text = cell_data
    
    doc.add_page_break()
    
    # ==================== 目录 ====================
    doc.add_heading('目录', level=1)
    doc.add_paragraph('（本文档采用多级标题结构，详见正文）')
    doc.add_page_break()
    
    # ==================== 第 1 章 引言 ====================
    doc.add_heading('第 1 章 引言', level=1)
    
    doc.add_heading('1.1 项目背景', level=2)
    doc.add_paragraph(
        '水利工程是国家基础设施建设的重要组成部分，涉及农田灌溉、城乡供水、水库建设、'
        '排水防涝等多个领域。传统的水利工程设计过程存在以下痛点：\n\n'
        '1. 设计周期长：一个完整的水利工程设计方案需要查阅大量规范标准、历史案例，'
        '通常需要 2-4 周时间才能完成。\n\n'
        '2. 专业知识门槛高：设计人员需要熟悉多项国家标准（GB）、水利行业标准（SL），'
        '新人培养周期长。\n\n'
        '3. 方案质量参差不齐：不同设计人员的经验水平差异导致方案质量不稳定。\n\n'
        '4. 知识复用率低：历史优秀方案难以有效沉淀和复用。\n\n'
        '基于上述背景，本项目开发了"智慧水利应用系统"，利用大语言模型（LLM）+ 检索增强生成（RAG）技术，'
        '实现智能水利方案生成，提高设计效率，降低专业门槛。'
    )
    
    doc.add_heading('1.2 系统目标', level=2)
    doc.add_paragraph(
        '本系统旨在实现以下目标：\n\n'
        '1. 智能对话交互：通过多轮对话引导用户完成方案参数收集\n'
        '2. 自动化方案生成：基于收集到的参数自动生成完整设计方案\n'
        '3. 知识库检索增强：检索水利规范、案例、数据，确保方案专业性\n'
        '4. 方案版本管理：支持多版本方案对比和迭代优化\n'
        '5. 用户权限管理：区分普通用户和管理员，保护核心知识资产'
    )
    
    doc.add_heading('1.3 术语定义', level=2)
    term_table = doc.add_table(rows=6, cols=2)
    term_table.style = 'Table Grid'
    terms = [
        ('LLM', '大语言模型（Large Language Model），本项目使用 DeepSeek AI'),
        ('RAG', '检索增强生成（Retrieval-Augmented Generation），结合知识库检索和 LLM 生成'),
        ('RAG', '检索增强生成（Retrieval-Augmented Generation），结合知识库检索和 LLM 生成'),
        ('方案会话', '用户与系统进行方案生成的一次完整交互过程'),
        ('方案阶段', '方案生成过程中的状态节点，共 6 个阶段'),
        ('知识库', '存储水利规范、案例、数据的专业数据库'),
    ]
    for i, (term, definition) in enumerate(terms):
        term_table.rows[i].cells[0].text = term
        term_table.rows[i].cells[1].text = definition
        term_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
    
    doc.add_page_break()
    
    # ==================== 第 2 章 系统架构 ====================
    doc.add_heading('第 2 章 系统架构', level=1)
    
    doc.add_heading('2.1 技术架构', level=2)
    doc.add_paragraph('本系统采用前后端分离的 B/S 架构，技术栈如下：')
    
    tech_table = doc.add_table(rows=5, cols=3)
    tech_table.style = 'Table Grid'
    tech_headers = ['层次', '技术选型', '说明']
    for i, h in enumerate(tech_headers):
        tech_table.rows[0].cells[i].text = h
        tech_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    tech_data = [
        ('前端', 'Vue 3 + Vite + Element Plus', '响应式单页应用'),
        ('后端', 'FastAPI (Python)', '高性能异步 Web 框架'),
        ('数据库', 'MySQL 8.0', '关系型数据库'),
        ('AI 服务', 'DeepSeek API + LangChain', '大模型调用和 RAG 实现'),
        ('认证', 'JWT (python-jose)', '无状态令牌认证'),
    ]
    for i, row_data in enumerate(tech_data):
        for j, cell_data in enumerate(row_data):
            tech_table.rows[i+1].cells[j].text = cell_data
    
    doc.add_heading('2.2 系统架构图', level=2)
    doc.add_paragraph(
        '┌─────────────────────────────────────────────────────────────┐\n'
        '│                        用户层                               │\n'
        '│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │\n'
        '│  │  PC 浏览器    │  │  移动端浏览器 │  │  平板设备    │        │\n'
        '│  └─────────────┘  └─────────────┘  └─────────────┘        │\n'
        '└─────────────────────────────────────────────────────────────┘\n'
        '                              │\n'
        '                              ▼\n'
        '┌─────────────────────────────────────────────────────────────┐\n'
        '│                      前端应用层                             │\n'
        '│  ┌─────────────────────────────────────────────────────┐   │\n'
        '│  │  Vue 3 + Pinia + Vue Router + Axios                 │   │\n'
        '│  │  组件：登录页、对话页、方案生成页、知识库页、历史页   │   │\n'
        '│  └─────────────────────────────────────────────────────┘   │\n'
        '└─────────────────────────────────────────────────────────────┘\n'
        '                              │\n'
        '                              ▼\n'
        '┌─────────────────────────────────────────────────────────────┐\n'
        '│                      后端 API 层                              │\n'
        '│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │\n'
        '│  │  认证模块    │  │  对话模块    │  │  方案生成模块 │        │\n'
        '│  │  /api/auth  │  │  /api/chat  │  │  /api/scheme│        │\n'
        '│  └─────────────┘  └─────────────┘  └─────────────┘        │\n'
        '│  ┌─────────────┐  ┌─────────────┐                         │\n'
        '│  │  知识库模块  │  │  上传模块    │                         │\n'
        '│  │  /api/knowledge│ │  /api/upload│                         │\n'
        '│  └─────────────┘  └─────────────┘                         │\n'
        '└─────────────────────────────────────────────────────────────┘\n'
        '                              │\n'
        '                              ▼\n'
        '┌─────────────────────────────────────────────────────────────┐\n'
        '│                      业务服务层                             │\n'
        '│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │\n'
        '│  │  AIService  │  │SchemeGenerator│ │  安全服务   │        │\n'
        '│  │  AI 对话服务  │  │ 方案生成服务 │  │  JWT 认证   │        │\n'
        '│  └─────────────┘  └─────────────┘  └─────────────┘        │\n'
        '└─────────────────────────────────────────────────────────────┘\n'
        '                              │\n'
        '                              ▼\n'
        '┌─────────────────────────────────────────────────────────────┐\n'
        '│                      数据访问层                             │\n'
        '│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │\n'
        '│  │  SQLAlchemy │  │  MySQL 8.0   │  │  DeepSeek API│        │\n'
        '│  │  ORM 映射     │  │  数据库     │  │  外部服务    │        │\n'
        '│  └─────────────┘  └─────────────┘  └─────────────┘        │\n'
        '└─────────────────────────────────────────────────────────────┘'
    )
    
    doc.add_page_break()
    
    # ==================== 第 3 章 数据库设计 ====================
    doc.add_heading('第 3 章 数据库设计', level=1)
    
    doc.add_heading('3.1 数据库概述', level=2)
    doc.add_paragraph(
        '数据库名称：smart_water\n'
        '字符集：utf8mb4\n'
        '排序规则：utf8mb4_unicode_ci\n'
        '存储引擎：InnoDB\n\n'
        '本系统共设计 7 张数据表，包括用户表、对话表、知识库表、方案会话表、'
        '方案参数表、方案表和操作日志表。'
    )
    
    doc.add_heading('3.2 数据表详细设计', level=2)
    
    # 3.2.1 用户表
    doc.add_heading('3.2.1 users - 用户表', level=3)
    doc.add_paragraph('存储系统用户信息，支持角色权限管理。')
    
    table1 = doc.add_table(rows=7, cols=5)
    table1.style = 'Table Grid'
    headers1 = ['字段名', '类型', '长度', '约束', '说明']
    for i, h in enumerate(headers1):
        table1.rows[0].cells[i].text = h
        table1.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    data1 = [
        ('user_id', 'INT', '11', 'PRIMARY KEY, AUTO_INCREMENT', '用户 ID'),
        ('username', 'VARCHAR', '50', 'UNIQUE, NOT NULL', '用户名'),
        ('password', 'VARCHAR', '255', 'NOT NULL', '密码（bcrypt 加密）'),
        ('role', 'INT', '11', 'DEFAULT 0', '角色：0-普通用户，1-管理员'),
        ('create_time', 'DATETIME', '-', 'DEFAULT CURRENT_TIMESTAMP', '创建时间'),
    ]
    for i, row in enumerate(data1):
        for j, cell in enumerate(row):
            table1.rows[i+1].cells[j].text = cell
    
    # 3.2.2 对话表
    doc.add_heading('3.2.2 dialogs - 对话表', level=3)
    doc.add_paragraph('存储用户与 AI 的多轮对话历史记录。')
    
    table2 = doc.add_table(rows=7, cols=5)
    table2.style = 'Table Grid'
    for i, h in enumerate(headers1):
        table2.rows[0].cells[i].text = h
        table2.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    data2 = [
        ('dialog_id', 'INT', '11', 'PRIMARY KEY, AUTO_INCREMENT', '对话 ID'),
        ('user_id', 'INT', '11', 'FOREIGN KEY, NOT NULL', '用户 ID（关联 users）'),
        ('content', 'TEXT', '-', 'NOT NULL', '对话内容（JSON 格式）'),
        ('context', 'TEXT', '-', 'NULL', '上下文信息'),
        ('create_time', 'DATETIME', '-', 'DEFAULT CURRENT_TIMESTAMP', '创建时间'),
    ]
    for i, row in enumerate(data2):
        for j, cell in enumerate(row):
            table2.rows[i+1].cells[j].text = cell
    
    # 3.2.3 知识库表
    doc.add_heading('3.2.3 knowledge - 知识库表', level=3)
    doc.add_paragraph('存储水利规范、案例、数据等专业知识。')
    
    table3 = doc.add_table(rows=8, cols=5)
    table3.style = 'Table Grid'
    for i, h in enumerate(headers1):
        table3.rows[0].cells[i].text = h
        table3.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    data3 = [
        ('know_id', 'INT', '11', 'PRIMARY KEY, AUTO_INCREMENT', '知识 ID'),
        ('title', 'VARCHAR', '200', 'NOT NULL', '知识标题'),
        ('type', 'VARCHAR', '50', 'NULL', '类型：规范/案例/数据'),
        ('content', 'TEXT', '-', 'NOT NULL', '知识内容'),
        ('status', 'INT', '11', 'DEFAULT 1', '状态：0-草稿，1-已发布'),
        ('create_time', 'DATETIME', '-', 'DEFAULT CURRENT_TIMESTAMP', '创建时间'),
    ]
    for i, row in enumerate(data3):
        for j, cell in enumerate(row):
            table3.rows[i+1].cells[j].text = cell
    
    # 3.2.4 方案会话表
    doc.add_heading('3.2.4 scheme_sessions - 方案会话表', level=3)
    doc.add_paragraph('存储方案生成会话状态，支持多轮交互式方案生成。')
    
    table4 = doc.add_table(rows=10, cols=5)
    table4.style = 'Table Grid'
    for i, h in enumerate(headers1):
        table4.rows[0].cells[i].text = h
        table4.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    data4 = [
        ('session_id', 'INT', '11', 'PRIMARY KEY, AUTO_INCREMENT', '会话 ID'),
        ('user_id', 'INT', '11', 'FOREIGN KEY, NOT NULL', '用户 ID'),
        ('scheme_type', 'VARCHAR', '50', 'NULL', '方案类型：灌溉/供水/水库/排水'),
        ('status', 'VARCHAR', '20', 'DEFAULT collecting', '状态：collecting/outline_confirming/generating/completed'),
        ('current_stage', 'INT', '11', 'DEFAULT 1', '当前阶段：1-类型识别，2-参数收集，3-大纲确认，4-内容生成，5-评审修改，6-定稿'),
        ('title', 'VARCHAR', '200', 'NULL', '方案标题'),
        ('outline', 'TEXT', '-', 'NULL', '方案大纲（JSON）'),
        ('created_at', 'DATETIME', '-', 'DEFAULT CURRENT_TIMESTAMP', '创建时间'),
        ('updated_at', 'DATETIME', '-', 'DEFAULT CURRENT_TIMESTAMP ON UPDATE', '更新时间'),
    ]
    for i, row in enumerate(data4):
        for j, cell in enumerate(row):
            table4.rows[i+1].cells[j].text = cell
    
    # 3.2.5 方案参数表
    doc.add_heading('3.2.5 scheme_parameters - 方案参数表', level=3)
    doc.add_paragraph('存储方案生成过程中收集的关键参数。')
    
    table5 = doc.add_table(rows=8, cols=5)
    table5.style = 'Table Grid'
    for i, h in enumerate(headers1):
        table5.rows[0].cells[i].text = h
        table5.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    data5 = [
        ('param_id', 'INT', '11', 'PRIMARY KEY, AUTO_INCREMENT', '参数 ID'),
        ('session_id', 'INT', '11', 'FOREIGN KEY, NOT NULL', '会话 ID'),
        ('param_name', 'VARCHAR', '100', 'NOT NULL', '参数名称'),
        ('param_value', 'TEXT', '-', 'NULL', '参数值'),
        ('param_unit', 'VARCHAR', '20', 'NULL', '单位'),
        ('is_confirmed', 'TINYINT', '1', 'DEFAULT 0', '是否已确认'),
        ('created_at', 'DATETIME', '-', 'DEFAULT CURRENT_TIMESTAMP', '创建时间'),
    ]
    for i, row in enumerate(data5):
        for j, cell in enumerate(row):
            table5.rows[i+1].cells[j].text = cell
    
    # 3.2.6 方案表
    doc.add_heading('3.2.6 schemes - 方案表', level=3)
    doc.add_paragraph('存储生成的完整方案文档。')
    
    table6 = doc.add_table(rows=10, cols=5)
    table6.style = 'Table Grid'
    for i, h in enumerate(headers1):
        table6.rows[0].cells[i].text = h
        table6.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    data6 = [
        ('scheme_id', 'INT', '11', 'PRIMARY KEY, AUTO_INCREMENT', '方案 ID'),
        ('session_id', 'INT', '11', 'FOREIGN KEY', '会话 ID'),
        ('user_id', 'INT', '11', 'FOREIGN KEY, NOT NULL', '用户 ID'),
        ('title', 'VARCHAR', '200', 'NOT NULL', '方案标题'),
        ('content', 'TEXT', '-', 'NOT NULL', '方案内容'),
        ('version', 'INT', '11', 'DEFAULT 1', '版本号'),
        ('is_final', 'INT', '11', 'DEFAULT 0', '是否最终版：0-否，1-是'),
        ('status', 'INT', '11', 'DEFAULT 0', '状态：0-草稿，1-已完成'),
        ('create_time', 'DATETIME', '-', 'DEFAULT CURRENT_TIMESTAMP', '创建时间'),
    ]
    for i, row in enumerate(data6):
        for j, cell in enumerate(row):
            table6.rows[i+1].cells[j].text = cell
    
    # 3.2.7 日志表
    doc.add_heading('3.2.7 logs - 操作日志表', level=3)
    doc.add_paragraph('记录用户操作日志，用于审计和问题追溯。')
    
    table7 = doc.add_table(rows=7, cols=5)
    table7.style = 'Table Grid'
    for i, h in enumerate(headers1):
        table7.rows[0].cells[i].text = h
        table7.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    data7 = [
        ('log_id', 'INT', '11', 'PRIMARY KEY, AUTO_INCREMENT', '日志 ID'),
        ('user_id', 'INT', '11', 'FOREIGN KEY', '用户 ID'),
        ('operation', 'VARCHAR', '100', 'NOT NULL', '操作类型'),
        ('result', 'INT', '11', 'NULL', '结果：0-失败，1-成功'),
        ('create_time', 'DATETIME', '-', 'DEFAULT CURRENT_TIMESTAMP', '创建时间'),
    ]
    for i, row in enumerate(data7):
        for j, cell in enumerate(row):
            table7.rows[i+1].cells[j].text = cell
    
    doc.add_heading('3.3 数据库关系图（ER 图）', level=2)
    doc.add_paragraph(
        '┌──────────────┐       ┌──────────────┐\n'
        '│    users     │       │   knowledge  │\n'
        '│──────────────│       │──────────────│\n'
        '│ PK user_id   │       │ PK know_id   │\n'
        '│    username  │       │    title     │\n'
        '│    password  │       │    type      │\n'
        '│    role      │       │    content   │\n'
        '│    create_time│      │    status    │\n'
        '└──────┬───────┘       └──────────────┘\n'
        '       │ 1\n'
        '       │\n'
        '       │ N\n'
        '   ┌───┴────────────────────────────┐\n'
        '   │         dialogs                │\n'
        '   │────────────────────────────────│\n'
        '   │ PK dialog_id                   │\n'
        '   │ FK user_id ────────────────────│──┐\n'
        '   │    content                     │  │\n'
        '   │    context                     │  │\n'
        '   └────────────────────────────────┘  │\n'
        '                                       │\n'
        '   ┌────────────────────────────┐      │\n'
        '   │    scheme_sessions         │      │\n'
        '   │────────────────────────────│      │\n'
        '   │ PK session_id              │      │\n'
        '   │ FK user_id ────────────────│──────┘\n'
        '   │    scheme_type             │\n'
        '   │    status                  │\n'
        '   │    current_stage           │\n'
        '   │    outline                 │\n'
        '   └──────┬─────────────────────┘\n'
        '          │ 1\n'
        '          │\n'
        '          │ N\n'
        '   ┌──────┴────────────────────┐\n'
        '   │   scheme_parameters       │\n'
        '   │───────────────────────────│\n'
        '   │ PK param_id               │\n'
        '   │ FK session_id             │\n'
        '   │    param_name             │\n'
        '   │    param_value            │\n'
        '   └───────────────────────────┘\n'
        '\n'
        '   ┌────────────────────────────┐\n'
        '   │        schemes             │\n'
        '   │────────────────────────────│\n'
        '   │ PK scheme_id               │\n'
        '   │ FK session_id ─────────────│──┐\n'
        '   │ FK user_id ────────────────│──┼──► users\n'
        '   │    title                   │  │\n'
        '   │    content                 │  │\n'
        '   │    version                 │  │\n'
        '   └────────────────────────────┘  │\n'
        '\n'
        '   ┌────────────────────────────┐\n'
        '   │         logs               │\n'
        '   │────────────────────────────│\n'
        '   │ PK log_id                  │\n'
        '   │ FK user_id ────────────────│──┘\n'
        '   │    operation               │\n'
        '   │    result                  │\n'
        '   └────────────────────────────┘'
    )
    
    doc.add_page_break()
    
    # ==================== 第 4 章 API 接口设计 ====================
    doc.add_heading('第 4 章 API 接口设计', level=1)
    
    doc.add_heading('4.1 接口规范', level=2)
    doc.add_paragraph(
        '基础路径：/api\n'
        '认证方式：JWT Bearer Token\n'
        '数据格式：application/json\n'
        '字符编码：UTF-8\n\n'
        '响应格式：\n'
        '成功：HTTP 200/201，返回数据对象\n'
        '失败：HTTP 4xx/5xx，返回 { "detail": "错误信息" }'
    )
    
    doc.add_heading('4.2 错误码定义', level=2)
    
    error_table = doc.add_table(rows=13, cols=4)
    error_table.style = 'Table Grid'
    error_headers = ['错误码', 'HTTP 状态码', '说明', '处理建议']
    for i, h in enumerate(error_headers):
        error_table.rows[0].cells[i].text = h
        error_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    error_data = [
        ('ERR_AUTH_001', '400', '用户名或密码为空', '检查请求参数'),
        ('ERR_AUTH_002', '400', '用户名已存在', '更换用户名'),
        ('ERR_AUTH_003', '401', '用户名或密码错误', '检查凭证'),
        ('ERR_AUTH_004', '401', 'Token 无效或过期', '重新登录'),
        ('ERR_AUTH_005', '403', '权限不足', '申请管理员权限'),
        ('ERR_CHAT_001', '404', '对话不存在', '检查 dialog_id'),
        ('ERR_SCHEME_001', '404', '方案会话不存在', '检查 session_id'),
        ('ERR_SCHEME_002', '403', '无权访问该会话', '验证用户归属'),
        ('ERR_SCHEME_003', '400', '会话已完成', '创建新会话'),
        ('ERR_AI_001', '500', 'AI 服务调用失败', '检查 API Key 和网络'),
        ('ERR_AI_002', '500', '知识库检索失败', '检查数据库连接'),
        ('ERR_SYS_001', '500', '服务器内部错误', '联系管理员'),
    ]
    for i, row in enumerate(error_data):
        for j, cell in enumerate(row):
            error_table.rows[i+1].cells[j].text = cell
    
    doc.add_heading('4.3 认证接口', level=2)
    
    doc.add_heading('4.3.1 POST /api/auth/register - 用户注册', level=3)
    reg_table = doc.add_table(rows=3, cols=3)
    reg_table.style = 'Table Grid'
    reg_table.rows[0].cells[0].text = '请求参数'
    reg_table.rows[0].cells[1].text = '类型'
    reg_table.rows[0].cells[2].text = '说明'
    reg_table.rows[1].cells = ['username', 'string', '用户名（3-50 字符）']
    reg_table.rows[1].cells[0].text = 'username'
    reg_table.rows[1].cells[1].text = 'string'
    reg_table.rows[1].cells[2].text = '用户名（3-50 字符）'
    reg_table.rows[2].cells[0].text = 'password'
    reg_table.rows[2].cells[1].text = 'string'
    reg_table.rows[2].cells[2].text = '密码（最小 6 字符）'
    
    doc.add_paragraph('响应示例：\n{\n  "user_id": 1,\n  "username": "testuser",\n  "role": 0,\n  "create_time": "2026-04-29T10:00:00"\n}')
    
    doc.add_heading('4.3.2 POST /api/auth/login - 用户登录', level=3)
    login_table = doc.add_table(rows=3, cols=3)
    login_table.style = 'Table Grid'
    login_table.rows[0].cells[0].text = '请求参数'
    login_table.rows[0].cells[1].text = '类型'
    login_table.rows[0].cells[2].text = '说明'
    login_table.rows[1].cells[0].text = 'username'
    login_table.rows[1].cells[1].text = 'string'
    login_table.rows[1].cells[2].text = '用户名'
    login_table.rows[2].cells[0].text = 'password'
    login_table.rows[2].cells[1].text = 'string'
    login_table.rows[2].cells[2].text = '密码'
    
    doc.add_paragraph('响应示例：\n{\n  "access_token": "eyJhbGciOiJIUzI1NiIs...",\n  "token_type": "bearer",\n  "user": { ... }\n}')
    
    doc.add_heading('4.4 对话接口', level=2)
    
    doc.add_heading('4.4.1 POST /api/chat/chat - AI 对话', level=3)
    chat_table = doc.add_table(rows=4, cols=3)
    chat_table.style = 'Table Grid'
    chat_table.rows[0].cells[0].text = '请求参数'
    chat_table.rows[0].cells[1].text = '类型'
    chat_table.rows[0].cells[2].text = '说明'
    chat_table.rows[1].cells[0].text = 'message'
    chat_table.rows[1].cells[1].text = 'string'
    chat_table.rows[1].cells[2].text = '用户消息内容'
    chat_table.rows[2].cells[0].text = 'dialog_id'
    chat_table.rows[2].cells[1].text = 'integer'
    chat_table.rows[2].cells[2].text = '对话 ID（可选，用于继续对话）'
    chat_table.rows[3].cells[0].text = 'Headers'
    chat_table.rows[3].cells[1].text = 'string'
    chat_table.rows[3].cells[2].text = 'Authorization: Bearer {token}'
    
    doc.add_paragraph('响应示例：\n{\n  "response": "AI 回复内容...",\n  "dialog_id": 1,\n  "sources": ["《灌溉与排水工程设计规范》GB 50288"]\n}')
    
    doc.add_heading('4.4.2 GET /api/chat/dialogs - 获取对话列表', level=3)
    doc.add_paragraph('参数：skip（跳过数量）, limit（返回数量）\n响应：对话列表数组')
    
    doc.add_heading('4.4.3 DELETE /api/chat/dialogs/{dialog_id} - 删除对话', level=3)
    doc.add_paragraph('响应：{ "message": "删除成功" }')
    
    doc.add_heading('4.5 方案生成接口', level=2)
    
    doc.add_heading('4.5.1 POST /api/scheme/sessions - 创建方案会话', level=3)
    doc.add_paragraph('请求参数：scheme_type（方案类型，可选）\n响应：方案会话对象')
    
    doc.add_heading('4.5.2 GET /api/scheme/sessions - 获取会话列表', level=3)
    doc.add_paragraph('参数：skip, limit\n响应：会话列表数组')
    
    doc.add_heading('4.5.3 GET /api/scheme/sessions/{session_id} - 获取会话详情', level=3)
    doc.add_paragraph('响应：会话详情对象')
    
    doc.add_heading('4.5.4 POST /api/scheme/sessions/{session_id}/chat - 方案对话', level=3)
    doc.add_paragraph(
        '核心接口，用于多轮交互式方案生成。\n\n'
        '请求参数：\n'
        '- message: 用户消息\n\n'
        '响应示例：\n'
        '{\n'
        '  "session_id": 1,\n'
        '  "current_stage": 2,\n'
        '  "status": "collecting",\n'
        '  "message": "好的，已记录灌溉面积：100 亩。接下来，作物类型是什么？",\n'
        '  "data": { "collected_param": "灌溉面积" }\n'
        '}'
    )
    
    doc.add_heading('4.5.5 GET /api/scheme/sessions/{session_id}/parameters - 获取参数列表', level=3)
    doc.add_paragraph('响应：参数列表数组')
    
    doc.add_heading('4.5.6 POST /api/scheme/sessions/{session_id}/parameters - 添加参数', level=3)
    doc.add_paragraph(
        '请求参数：\n'
        '- param_name: 参数名称\n'
        '- param_value: 参数值\n'
        '- param_unit: 单位（可选）'
    )
    
    doc.add_heading('4.5.7 GET /api/scheme/schemes - 获取方案列表', level=3)
    doc.add_paragraph('参数：skip, limit\n响应：方案列表数组')
    
    doc.add_heading('4.5.8 GET /api/scheme/schemes/{scheme_id} - 获取方案详情', level=3)
    doc.add_paragraph('响应：方案详情对象')
    
    doc.add_heading('4.6 知识库接口', level=2)
    
    doc.add_heading('4.6.1 GET /api/knowledge/ - 获取知识列表', level=3)
    doc.add_paragraph('参数：type（类型过滤）, status（状态过滤）\n响应：知识列表数组')
    
    doc.add_heading('4.6.2 GET /api/knowledge/{know_id} - 获取知识详情', level=3)
    doc.add_paragraph('响应：知识详情对象')
    
    doc.add_heading('4.6.3 POST /api/knowledge/ - 创建知识（管理员）', level=3)
    doc.add_paragraph(
        '请求参数：\n'
        '- title: 标题\n'
        '- type: 类型\n'
        '- content: 内容\n'
        '- status: 状态（可选）'
    )
    
    doc.add_page_break()
    
    # ==================== 第 5 章 业务逻辑设计 ====================
    doc.add_heading('第 5 章 业务逻辑设计', level=1)
    
    doc.add_heading('5.1 用户认证流程', level=2)
    doc.add_paragraph(
        '┌─────────┐    输入账号密码    ┌─────────┐\n'
        '│  用户   │ ───────────────► │  登录页  │\n'
        '└─────────┘                   └────┬────┘\n'
        '                                  │\n'
        '                                  │ POST /api/auth/login\n'
        '                                  ▼\n'
        '                           ┌─────────────┐\n'
        '                           │ 验证用户名密码 │\n'
        '                           └──────┬──────┘\n'
        '                                  │\n'
        '                    ┌─────────────┴─────────────┐\n'
        '                    │                           │\n'
        '              验证成功                     验证失败\n'
        '                    │                           │\n'
        '                    ▼                           ▼\n'
        '           ┌─────────────────┐         ┌──────────────┐\n'
        '           │ 生成 JWT Token   │         │ 返回 401 错误   │\n'
        '           │ 记录登录日志    │         └──────────────┘\n'
        '           └────────┬────────┘\n'
        '                    │\n'
        '                    ▼\n'
        '           ┌─────────────────┐\n'
        '           │ 返回 Token 给用户 │\n'
        '           │ 存储到 localStorage │\n'
        '           └─────────────────┘'
    )
    
    doc.add_heading('5.2 智能对话流程', level=2)
    doc.add_paragraph(
        '┌─────────┐    发送消息    ┌─────────┐\n'
        '│  用户   │ ───────────► │  ChatView │\n'
        '└─────────┘              └────┬─────┘\n'
        '                             │\n'
        '                             │ POST /api/chat/chat\n'
        '                             ▼\n'
        '                      ┌──────────────┐\n'
        '                      │ chat 路由    │\n'
        '                      └──────┬───────┘\n'
        '                             │\n'
        '                             ▼\n'
        '                      ┌──────────────┐\n'
        '                      │ AIService    │\n'
        '                      │ 1. 检索知识库 │\n'
        '                      │ 2. 调用 LLM   │\n'
        '                      └──────┬───────┘\n'
        '                             │\n'
        '              ┌──────────────┴──────────────┐\n'
        '              │                             │\n'
        '        有 API Key                      无 API Key\n'
        '              │                             │\n'
        '              ▼                             ▼\n'
        '      ┌──────────────┐             ┌──────────────┐\n'
        '      │ 调用 DeepSeek│             │ 规则匹配回复 │\n'
        '      └──────┬───────┘             └──────┬───────┘\n'
        '              │                             │\n'
        '              └──────────────┬──────────────┘\n'
        '                             │\n'
        '                             ▼\n'
        '                      ┌──────────────┐\n'
        '                      │ 保存对话记录 │\n'
        '                      │ 返回 AI 回复   │\n'
        '                      └──────────────┘'
    )
    
    doc.add_heading('5.3 方案生成流程（核心业务）', level=2)
    doc.add_paragraph(
        '方案生成采用 6 阶段流水线模式，通过多轮对话逐步收集参数并生成方案。\n\n'
        '┌─────────────────────────────────────────────────────────────────┐\n'
        '│                    阶段 1: 类型识别                              │\n'
        '│  输入：用户自然语言描述                                           │\n'
        '│  处理：关键词匹配 + AI 意图识别                                    │\n'
        '│  输出：方案类型（灌溉/供水/水库/排水）                             │\n'
        '└─────────────────────────────────────────────────────────────────┘\n'
        '                                │\n'
        '                                ▼\n'
        '┌─────────────────────────────────────────────────────────────────┐\n'
        '│                    阶段 2: 参数收集                              │\n'
        '│  输入：用户回答                                                   │\n'
        '│  处理：按预设参数模板逐个追问                                     │\n'
        '│  输出：参数集合（面积、作物、水源、预算等）                         │\n'
        '└─────────────────────────────────────────────────────────────────┘\n'
        '                                │\n'
        '                                ▼\n'
        '┌─────────────────────────────────────────────────────────────────┐\n'
        '│                    阶段 3: 大纲确认                              │\n'
        '│  输入：参数集合                                                   │\n'
        '│  处理：AI 生成方案大纲，用户确认                                   │\n'
        '│  输出：确认的大纲（JSON）                                        │\n'
        '└─────────────────────────────────────────────────────────────────┘\n'
        '                                │\n'
        '                                ▼\n'
        '┌─────────────────────────────────────────────────────────────────┐\n'
        '│                    阶段 4: 内容生成                              │\n'
        '│  输入：确认的大纲 + 参数集合                                      │\n'
        '│  处理：逐章生成详细内容，引用知识库                               │\n'
        '│  输出：完整方案文档                                              │\n'
        '└─────────────────────────────────────────────────────────────────┘\n'
        '                                │\n'
        '                                ▼\n'
        '┌─────────────────────────────────────────────────────────────────┐\n'
        '│                    阶段 5: 评审修改                              │\n'
        '│  输入：用户修改意见                                               │\n'
        '│  处理：AI 理解意见并调整内容                                      │\n'
        '│  输出：修改后的方案                                              │\n'
        '└─────────────────────────────────────────────────────────────────┘\n'
        '                                │\n'
        '                                ▼\n'
        '┌─────────────────────────────────────────────────────────────────┐\n'
        '│                    阶段 6: 定稿导出                              │\n'
        '│  输入：用户确认                                                   │\n'
        '│  处理：标记最终版，支持导出                                       │\n'
        '│  输出：最终方案文档                                              │\n'
        '└─────────────────────────────────────────────────────────────────┘'
    )
    
    doc.add_heading('5.4 各阶段详细逻辑', level=2)
    
    doc.add_heading('5.4.1 阶段 1 - 类型识别', level=3)
    doc.add_paragraph(
        '算法步骤：\n\n'
        '1. 关键词匹配：\n'
        '   - 灌溉工程：["灌溉", "浇灌", "农田", "浇水", "滴灌", "喷灌"]\n'
        '   - 供水工程：["供水", "饮水", "自来水", "水厂", "净水"]\n'
        '   - 水库工程：["水库", "大坝", "蓄水", "坝址", "库容"]\n'
        '   - 排水工程：["排水", "排涝", "雨水", "污水", "排污"]\n\n'
        '2. 匹配结果处理：\n'
        '   - 匹配到 1 个类型：直接确认\n'
        '   - 匹配到多个类型：追问澄清\n'
        '   - 未匹配到：调用 AI 识别\n\n'
        '3. AI 识别（备用）：\n'
        '   - 构建提示词，调用 DeepSeek API\n'
        '   - 解析返回结果，提取类型'
    )
    
    doc.add_heading('5.4.2 阶段 2 - 参数收集', level=3)
    doc.add_paragraph(
        '参数模板配置（REQUIRED_PARAMS）：\n\n'
        '灌溉工程参数：\n'
        '- 灌溉面积（亩）\n'
        '- 作物类型（水稻/小麦/玉米/蔬菜/果树）\n'
        '- 水源条件（河流/水库/地下水/湖泊）\n'
        '- 地形条件（平原/丘陵/山地）\n'
        '- 预算范围（万元）\n\n'
        '供水工程参数：\n'
        '- 供水人口（人）\n'
        '- 水源类型（地表水/地下水）\n'
        '- 用水定额（L/人·天）\n'
        '- 输水距离（km）\n'
        '- 预算范围（万元）\n\n'
        '收集逻辑：\n'
        '1. 获取当前缺失的第一个参数\n'
        '2. 构造追问问题\n'
        '3. 用户回答后保存参数\n'
        '4. 重复直到所有参数收集完成'
    )
    
    doc.add_heading('5.4.3 阶段 3 - 大纲生成', level=3)
    doc.add_paragraph(
        '大纲生成算法：\n\n'
        '1. 构建提示词：\n'
        '   - 项目信息（类型 + 参数）\n'
        '   - 相关知识（从知识库检索）\n'
        '   - 格式要求（JSON 数组）\n\n'
        '2. 调用 DeepSeek API 生成\n\n'
        '3. JSON 解析：\n'
        '   - 正则提取 JSON 部分\n'
        '   - json.loads 解析\n'
        '   - 解析失败使用默认模板\n\n'
        '4. 保存到会话 outline 字段\n\n'
        '默认大纲模板：\n'
        '- 灌溉工程：工程概况→水源工程→输配水管网→设备选型→投资估算\n'
        '- 供水工程：工程概况→水源工程→净水工程→输配水管网→投资估算\n'
        '- 水库工程：工程概况→坝址选择→大坝设计→泄水建筑物→投资估算\n'
        '- 排水工程：工程概况→排水系统布局→排水管道设计→排水泵站→投资估算'
    )
    
    doc.add_heading('5.4.4 阶段 4 - 内容生成', level=3)
    doc.add_paragraph(
        '内容生成算法：\n\n'
        '1. 遍历大纲章节（优化：只生成前 3 章，减少超时）\n\n'
        '2. 每章生成提示词：\n'
        '   - 章节信息（标题 + 简介）\n'
        '   - 项目参数\n'
        '   - 相关知识\n'
        '   - 内容要求（专业、详细、结构化、引用规范）\n\n'
        '3. 调用 DeepSeek API 生成章节内容\n\n'
        '4. 拼接所有章节内容\n\n'
        '5. 保存方案到 schemes 表\n\n'
        '6. 更新会话状态为 completed，阶段为 5'
    )
    
    doc.add_heading('5.4.5 阶段 5 - 评审修改', level=3)
    doc.add_paragraph(
        '评审修改逻辑：\n\n'
        '1. 用户确认（"确认"/"满意"/"可以"）：\n'
        '   - 标记方案为最终版（is_final=1, status=1）\n'
        '   - 更新会话阶段为 6\n\n'
        '2. 用户提出修改意见：\n'
        '   - 记录意见\n'
        '   - 可选择重新生成内容（当前简化处理）\n\n'
        '3. 用户要求导出：\n'
        '   - 返回方案内容\n'
        '   - 支持 Word/PDF 格式（待实现）'
    )
    
    doc.add_page_break()
    
    # ==================== 第 6 章 核心 AI 算法 ====================
    doc.add_heading('第 6 章 核心 AI 算法设计与实现', level=1)
    
    doc.add_heading('6.1 系统提示词（System Prompt）设计', level=2)
    doc.add_paragraph(
        '系统提示词是 AI 行为的核心约束，本系统设计如下：\n\n'
        '【身份定位】\n'
        '- 身份：智慧水利专家助手\n'
        '- 服务对象：水利工程设计人员、技术人员、基层水利工作者\n'
        '- 核心能力：灌溉、供水、水库、排水工程的方案设计与技术咨询\n\n'
        '【核心职责】\n'
        '1. 工程设计支持：滴灌、喷灌、供水、水库、排水系统设计\n'
        '2. 技术规范解读：GB 国家标准、SL 水利行业标准\n'
        '3. 参数计算选型：灌溉定额、水泵选型、投资估算\n'
        '4. 方案文档生成：通过多轮对话生成完整设计方案\n\n'
        '【知识库使用规则】\n'
        '1. 优先检索知识库：回答技术参数问题时，必须先检索知识库\n'
        '2. 直接引用数据：如果知识库中有具体数值，必须直接使用\n'
        '3. 注明出处：引用后说明"根据知识库中的《XXX》"\n'
        '4. 知识库优先：与大模型知识冲突时，以知识库为准\n'
        '5. 补充说明：知识库不足时，使用大模型知识补充\n\n'
        '【回答格式要求】\n'
        '- 参数必须带单位（如 m³/亩、MPa、L/h）\n'
        '- 引用规范注明标准号（如 GB/T 50363-2023）\n'
        '- 使用 Markdown 格式（标题、列表、表格）\n'
        '- 重要数据加粗显示\n'
        '- 技术对比使用表格呈现'
    )
    
    doc.add_heading('6.2 RAG 检索增强算法', level=2)
    doc.add_paragraph(
        '检索增强生成（RAG）是本系统的核心创新点，实现流程如下：\n\n'
        '┌─────────────────────────────────────────────────────────┐\n'
        '│  步骤 1: 用户问题预处理                                  │\n'
        '│  输入："水稻灌溉定额是多少？"                             │\n'
        '│  处理：提取关键词 ["水稻", "灌溉", "定额"]                  │\n'
        '└─────────────────────────────────────────────────────────┘\n'
        '                            │\n'
        '                            ▼\n'
        '┌─────────────────────────────────────────────────────────┐\n'
        '│  步骤 2: 知识库检索                                      │\n'
        '│  SQL: SELECT * FROM knowledge                           │\n'
        '│       WHERE content LIKE "%灌溉%"                       │\n'
        '│       LIMIT 5                                           │\n'
        '│  返回：5 条相关知识                                       │\n'
        '└─────────────────────────────────────────────────────────┘\n'
        '                            │\n'
        '                            ▼\n'
        '┌─────────────────────────────────────────────────────────┐\n'
        '│  步骤 3: 构建增强提示词                                   │\n'
        '│  system_prompt +                                        │\n'
        '│  "【相关知识库内容】" +                                   │\n'
        '│  检索到的知识内容                                        │\n'
        '└─────────────────────────────────────────────────────────┘\n'
        '                            │\n'
        '                            ▼\n'
        '┌─────────────────────────────────────────────────────────┐\n'
        '│  步骤 4: 调用 LLM 生成                                     │\n'
        '│  DeepSeek API 调用，传入增强提示词                         │\n'
        '└─────────────────────────────────────────────────────────┘\n'
        '                            │\n'
        '                            ▼\n'
        '┌─────────────────────────────────────────────────────────┐\n'
        '│  步骤 5: 返回结果                                       │\n'
        '│  AI 回复（包含知识库引用）                                  │\n'
        '│  "根据知识库中的《农田灌溉工程技术规范》，水稻灌溉定额为..." │\n'
        '└─────────────────────────────────────────────────────────┘\n\n'
        '代码实现（ai_service.py）：\n\n'
        'def _search_knowledge(self, db_session, query: str, limit: int = 5) -> str:\n'
        '    """检索知识库相关内容"""\n'
        '    keywords = []\n'
        '    if "灌溉" in query: keywords.append("灌溉")\n'
        '    if "水稻" in query: keywords.append("水稻")\n'
        '    if "定额" in query: keywords.append("定额")\n'
        '    \n'
        '    results = []\n'
        '    for kw in keywords:\n'
        '        items = db_session.query(Knowledge).filter(\n'
        '            Knowledge.content.like(f"%{kw}%")\n'
        '        ).limit(limit).all()\n'
        '        for item in items:\n'
        '            results.append(f"《{item.title}》：{item.content[:800]}")\n'
        '    \n'
        '    return "\\n\\n".join(list(set(results))[:5])'
    )
    
    doc.add_heading('6.3 DeepSeek API 调用算法', level=2)
    doc.add_paragraph(
        'DeepSeek API 调用是本系统与外部大模型交互的核心接口。\n\n'
        'API 配置：\n'
        '- Base URL: https://api.deepseek.com/v1\n'
        '- 认证：Bearer Token\n'
        '- 模型：deepseek-chat（可配置）\n'
        '- 超时：180 秒\n\n'
        '调用流程：\n\n'
        '1. 构建消息列表：\n'
        '   messages = [\n'
        '       {"role": "system", "content": system_prompt},\n'
        '       {"role": "user", "content": user_message},\n'
        '       ...\n'
        '   ]\n\n'
        '2. 构造请求体：\n'
        '   payload = {\n'
        '       "model": self.model,\n'
        '       "messages": messages,\n'
        '       "temperature": 0.7,\n'
        '       "max_tokens": 4000\n'
        '   }\n\n'
        '3. HTTP POST 请求：\n'
        '   async with httpx.AsyncClient(timeout=180.0) as client:\n'
        '       response = await client.post(\n'
        '           f"{self.base_url}/chat/completions",\n'
        '           headers=headers,\n'
        '           json=payload\n'
        '       )\n\n'
        '4. 响应处理：\n'
        '   - 检查 status_code == 200\n'
        '   - 提取 content = data["choices"][0]["message"]["content"]\n'
        '   - 检查 finish_reason（length 表示被截断）\n\n'
        '5. 异常处理：\n'
        '   - 网络错误：降级到规则匹配回复\n'
        '   - API 错误：记录日志，返回友好提示'
    )
    
    doc.add_heading('6.4 方案生成算法', level=2)
    doc.add_paragraph(
        '方案生成是系统的核心业务价值，采用分阶段流水线生成模式。\n\n'
        '算法伪代码：\n\n'
        'async def generate_scheme(session_id):\n'
        '    # 阶段 1: 类型识别\n'
        '    scheme_type = await identify_type(user_input)\n'
        '    session.scheme_type = scheme_type\n'
        '    \n'
        '    # 阶段 2: 参数收集\n'
        '    required_params = REQUIRED_PARAMS[scheme_type]\n'
        '    for param in required_params:\n'
        '        question = param["question"]\n'
        '        answer = await get_user_answer(question)\n'
        '        save_param(session_id, param["name"], answer)\n'
        '    \n'
        '    # 阶段 3: 大纲生成\n'
        '    prompt = build_outline_prompt(params, knowledge)\n'
        '    outline_json = await call_llm(prompt)\n'
        '    outline = parse_json(outline_json)\n'
        '    session.outline = json.dumps(outline)\n'
        '    \n'
        '    # 阶段 4: 内容生成\n'
        '    full_content = f"# {scheme_type}方案\\n\\n"\n'
        '    for chapter in outline[:3]:  # 优化：只生成前 3 章\n'
        '        prompt = build_chapter_prompt(chapter, params, knowledge)\n'
        '        content = await call_llm(prompt)\n'
        '        full_content += f"## {chapter[\'title\']}\\n{content}\\n\\n"\n'
        '    \n'
        '    # 保存方案\n'
        '    scheme = Scheme(\n'
        '        session_id=session_id,\n'
        '        title=f"{scheme_type}方案",\n'
        '        content=full_content,\n'
        '        version=1\n'
        '    )\n'
        '    db.add(scheme)\n'
        '    db.commit()\n'
        '    \n'
        '    return scheme'
    )
    
    doc.add_heading('6.5 意图识别算法', level=2)
    doc.add_paragraph(
        '意图识别用于理解用户输入的真实需求，本系统采用规则 + AI 混合识别。\n\n'
        '规则识别（优先级高）：\n\n'
        'type_keywords = {\n'
        '    "灌溉工程": ["灌溉", "浇灌", "农田", "浇水", "滴灌", "喷灌"],\n'
        '    "供水工程": ["供水", "饮水", "自来水", "水厂", "净水"],\n'
        '    "水库工程": ["水库", "大坝", "蓄水", "坝址", "库容"],\n'
        '    "排水工程": ["排水", "排涝", "雨水", "污水", "排污"],\n'
        '}\n\n'
        '识别逻辑：\n'
        '1. 遍历类型字典，统计匹配的关键词数量\n'
        '2. 如果只有一个类型匹配 → 确认\n'
        '3. 如果多个类型匹配 → 追问澄清\n'
        '4. 如果没有匹配 → 调用 AI 识别\n\n'
        'AI 识别（备用）：\n\n'
        'prompt = f"""请分析用户需求，判断属于哪种水利工程类型。\n'
        '用户需求：{user_message}\n'
        '可选类型：\n'
        '1. 灌溉工程 - 农田、果园等灌溉\n'
        '2. 供水工程 - 村镇、农村饮水供水\n'
        '3. 水库工程 - 小型水库、塘坝建设\n'
        '4. 排水工程 - 农田排涝、雨水排水\n'
        '请只回复类型名称（灌溉工程/供水工程/水库工程/排水工程）"""\n\n'
        'response = await call_llm(prompt)\n'
        'return extract_type(response)'
    )
    
    doc.add_page_break()
    
    # ==================== 第 7 章 测试设计 ====================
    doc.add_heading('第 7 章 测试设计', level=1)
    
    doc.add_heading('7.1 测试策略', level=2)
    doc.add_paragraph(
        '本系统采用分层测试策略，包括：\n\n'
        '1. 单元测试（Unit Test）：测试独立函数/方法\n'
        '2. 集成测试（Integration Test）：测试模块间交互\n'
        '3. 接口测试（API Test）：测试 REST API 接口\n'
        '4. 端到端测试（E2E Test）：测试完整业务流程\n'
        '5. 性能测试（Performance Test）：测试系统负载能力'
    )
    
    doc.add_heading('7.2 单元测试设计', level=2)
    
    unit_table = doc.add_table(rows=8, cols=4)
    unit_table.style = 'Table Grid'
    unit_headers = ['测试模块', '测试方法', '测试用例', '预期结果']
    for i, h in enumerate(unit_headers):
        unit_table.rows[0].cells[i].text = h
        unit_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    unit_data = [
        ('AIService', 'test_generate_response', '正常输入用户消息', '返回 AI 回复字符串'),
        ('AIService', 'test_search_knowledge', '查询包含"灌溉"的消息', '返回相关知识列表'),
        ('SchemeGenerator', 'test_identify_type', '输入"农田灌溉"', '返回"灌溉工程"'),
        ('SchemeGenerator', 'test_save_parameter', '保存参数到会话', '参数正确存入数据库'),
        ('Security', 'test_password_hash', '密码加密', '相同密码产生相同哈希'),
        ('Security', 'test_jwt_token', '生成和解析 Token', '正确提取 user_id'),
    ]
    for i, row in enumerate(unit_data):
        for j, cell in enumerate(row):
            unit_table.rows[i+1].cells[j].text = cell
    
    doc.add_heading('7.3 集成测试设计', level=2)
    
    integration_table = doc.add_table(rows=6, cols=4)
    integration_table.style = 'Table Grid'
    for i, h in enumerate(unit_headers):
        integration_table.rows[0].cells[i].text = h
        integration_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    integration_data = [
        ('认证 + 对话', 'test_chat_with_auth', '登录后发送消息', '消息保存并返回 AI 回复'),
        ('方案生成全流程', 'test_full_scheme_flow', '创建会话→参数收集→大纲→内容', '生成完整方案'),
        ('知识库检索 +AI 回复', 'test_rag_response', '询问技术参数', '回复引用知识库内容'),
    ]
    for i, row in enumerate(integration_data):
        for j, cell in enumerate(row):
            integration_table.rows[i+1].cells[j].text = cell
    
    doc.add_heading('7.4 接口测试设计', level=2)
    
    api_table = doc.add_table(rows=10, cols=5)
    api_table.style = 'Table Grid'
    api_headers = ['接口', '方法', '测试场景', '输入数据', '预期响应']
    for i, h in enumerate(api_headers):
        api_table.rows[0].cells[i].text = h
        api_table.rows[0].cells[i].paragraphs[0].runs[0].font.bold = True
    
    api_data = [
        ('/api/auth/register', 'POST', '正常注册', 'username/password', '200 + 用户信息'),
        ('/api/auth/register', 'POST', '重复用户名', '已存在的 username', '400 + 错误信息'),
        ('/api/auth/login', 'POST', '正确密码', '正确凭证', '200 + Token'),
        ('/api/auth/login', 'POST', '错误密码', '错误密码', '401 + 错误信息'),
        ('/api/chat/chat', 'POST', '发送消息', '有效 Token+ 消息', '200+AI 回复'),
        ('/api/scheme/sessions', 'POST', '创建会话', '有效 Token', '200+ 会话对象'),
        ('/api/scheme/sessions/{id}/chat', 'POST', '方案对话', '会话 ID+ 消息', '200+ 阶段响应'),
    ]
    for i, row in enumerate(api_data):
        for j, cell in enumerate(row):
            api_table.rows[i+1].cells[j].text = cell
    
    doc.add_heading('7.5 压力测试设计', level=2)
    doc.add_paragraph(
        '压力测试用于评估系统在高并发场景下的性能表现。\n\n'
        '测试工具：Apache JMeter / locust\n\n'
        '测试场景：\n\n'
        '1. 登录接口压力测试\n'
        '   - 并发用户数：10, 50, 100, 500\n'
        '   - 持续时间：5 分钟\n'
        '   - 监控指标：QPS、响应时间、错误率、CPU/内存使用率\n'
        '   - 通过标准：99% 请求响应时间 < 500ms，错误率 < 0.1%\n\n'
        '2. AI 对话接口压力测试\n'
        '   - 并发用户数：5, 10, 20（AI 接口耗时较长）\n'
        '   - 持续时间：10 分钟\n'
        '   - 监控指标：QPS、平均响应时间、DeepSeek API 调用成功率\n'
        '   - 通过标准：95% 请求响应时间 < 30s，API 调用成功率 > 99%\n\n'
        '3. 方案生成接口压力测试\n'
        '   - 并发用户数：3, 5, 10（方案生成最耗时）\n'
        '   - 持续时间：15 分钟\n'
        '   - 监控指标：任务完成率、数据库连接池使用率、超时率\n'
        '   - 通过标准：任务完成率 > 95%，超时率 < 5%\n\n'
        '4. 数据库连接压力测试\n'
        '   - 并发连接数：50, 100, 200\n'
        '   - 操作类型：SELECT, INSERT, UPDATE 混合\n'
        '   - 监控指标：连接池等待时间、查询延迟、死锁次数\n'
        '   - 通过标准：无死锁，连接等待时间 < 1s\n\n'
        '5. 长时间稳定性测试\n'
        '   - 并发用户数：20\n'
        '   - 持续时间：24 小时\n'
        '   - 监控指标：内存泄漏、错误率趋势、响应时间趋势\n'
        '   - 通过标准：无内存泄漏，错误率稳定，响应时间无明显增长\n\n'
        '性能基准指标：\n'
        '- 登录接口：QPS > 100, P95 < 200ms\n'
        '- 对话接口：QPS > 20, P95 < 10s\n'
        '- 方案生成：并发 5 用户，平均完成时间 < 3 分钟\n'
        '- 数据库：连接池大小 20，活跃连接 < 15'
    )
    
    doc.add_heading('7.6 测试用例示例', level=2)
    doc.add_paragraph(
        '用例 1：完整方案生成流程测试\n\n'
        '前置条件：\n'
        '- 用户已登录\n'
        '- 数据库正常连接\n'
        '- DeepSeek API 可用\n\n'
        '测试步骤：\n'
        '1. POST /api/scheme/sessions 创建会话\n'
        '2. 记录返回的 session_id\n'
        '3. POST /api/scheme/sessions/{id}/chat 发送"我想设计一个灌溉工程"\n'
        '4. 验证响应 current_stage == 2（参数收集）\n'
        '5. 循环发送参数回答，直到 current_stage == 3\n'
        '6. 发送"确认"确认大纲，等待 current_stage == 5\n'
        '7. GET /api/scheme/schemes 获取方案列表\n'
        '8. 验证新生成的方案存在\n\n'
        '预期结果：\n'
        '- 所有 API 调用返回 200\n'
        '- 方案正确保存到数据库\n'
        '- 方案内容包含所有章节\n\n'
        '用例 2：知识库检索增强测试\n\n'
        '前置条件：\n'
        '- 知识库中存在"灌溉定额"相关数据\n\n'
        '测试步骤：\n'
        '1. POST /api/chat/chat 发送"水稻灌溉定额是多少？"\n'
        '2. 检查 AI 回复内容\n\n'
        '预期结果：\n'
        '- 回复中包含具体数值（如"400-600 m³/亩"）\n'
        '- 回复中引用知识库来源（如"根据《农田灌溉工程技术规范》"）'
    )
    
    doc.add_page_break()
    
    # ==================== 第 8 章 部署与运维 ====================
    doc.add_heading('第 8 章 部署与运维', level=1)
    
    doc.add_heading('8.1 部署环境要求', level=2)
    deploy_table = doc.add_table(rows=6, cols=2)
    deploy_table.style = 'Table Grid'
    deploy_data = [
        ('操作系统', 'Windows Server 2019+ / Ubuntu 20.04+'),
        ('CPU', '4 核以上（推荐 8 核）'),
        ('内存', '8GB 以上（推荐 16GB）'),
        ('存储', '50GB SSD 以上'),
        ('Python', '3.9+'),
        ('MySQL', '8.0+'),
    ]
    for i, (item, spec) in enumerate(deploy_data):
        deploy_table.rows[i].cells[0].text = item
        deploy_table.rows[i].cells[1].text = spec
        deploy_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
    
    doc.add_heading('8.2 部署步骤', level=2)
    doc.add_paragraph(
        '1. 安装 MySQL 8.0\n'
        '2. 创建数据库：CREATE DATABASE smart_water\n'
        '3. 执行初始化脚本：source database/init.sql\n'
        '4. 安装 Python 依赖：pip install -r requirements.txt\n'
        '5. 配置环境变量：复制.env.example 为.env，修改配置\n'
        '6. 启动后端：python main.py\n'
        '7. 安装前端依赖：npm install\n'
        '8. 启动前端：npm run dev（开发）/ npm run build（生产）\n'
        '9. 配置 Nginx 反向代理（生产环境）'
    )
    
    doc.add_heading('8.3 监控与日志', level=2)
    doc.add_paragraph(
        '监控指标：\n'
        '- API 响应时间（P95、P99）\n'
        '- 错误率（4xx、5xx）\n'
        '- DeepSeek API 调用成功率\n'
        '- 数据库连接池使用率\n'
        '- 服务器 CPU/内存使用率\n\n'
        '日志记录：\n'
        '- 用户登录日志（logs 表）\n'
        '- API 访问日志（uvicorn 日志）\n'
        '- AI 调用日志（控制台输出）\n'
        '- 错误日志（异常堆栈）'
    )
    
    doc.add_page_break()
    
    # ==================== 第 9 章 总结与展望 ====================
    doc.add_heading('第 9 章 总结与展望', level=1)
    
    doc.add_heading('9.1 项目总结', level=2)
    doc.add_paragraph(
        '本项目成功实现了基于大语言模型的多轮智能水利方案生成系统，主要成果包括：\n\n'
        '1. 完成了前后端分离的系统架构\n'
        '2. 实现了 6 阶段方案生成流程\n'
        '3. 集成了 DeepSeek AI 和知识库检索\n'
        '4. 设计了完整的数据库和 API 接口\n'
        '5. 实现了用户认证和权限管理\n\n'
        '系统已具备基本的方案生成能力，能够辅助水利工程设计人员提高工作效率。'
    )
    
    doc.add_heading('9.2 改进方向', level=2)
    doc.add_paragraph(
        '1. AI 能力增强：\n'
        '   - 接入向量数据库（FAISS），实现语义检索\n'
        '   - 优化提示词工程，提高生成质量\n'
        '   - 支持更多水利方案类型\n\n'
        '2. 功能完善：\n'
        '   - 方案导出为 Word/PDF 格式\n'
        '   - 方案版本对比功能\n'
        '   - 知识库管理后台\n\n'
        '3. 性能优化：\n'
        '   - 引入 Redis 缓存热点数据\n'
        '   - 方案生成异步化（Celery）\n'
        '   - 数据库查询优化\n\n'
        '4. 用户体验：\n'
        '   - 方案生成进度可视化\n'
        '   - 支持打断和修改中间过程\n'
        '   - 移动端适配'
    )
    
    doc.add_heading('9.3 技术债务', level=2)
    doc.add_paragraph(
        '1. 当前方案内容只生成前 3 章，需要优化为完整生成\n'
        '2. 知识库检索使用简单关键词匹配，需要升级为向量检索\n'
        '3. 方案生成超时风险，需要实现异步任务\n'
        '4. 缺少完善的测试覆盖，需要补充单元测试和集成测试\n'
        '5. 前端错误处理不够完善，需要统一错误处理机制'
    )
    
    # ==================== 参考文献 ====================
    doc.add_heading('参考文献', level=1)
    refs = [
        '[1] GB 50288-2018, 灌溉与排水工程设计规范 [S].',
        '[2] GB/T 50363-2023, 节水灌溉工程技术规范 [S].',
        '[3] SL 252-2017, 水利水电工程等级划分及洪水标准 [S].',
        '[4] DeepSeek API Documentation. https://platform.deepseek.com/',
        '[5] FastAPI Documentation. https://fastapi.tiangolo.com/',
        '[6] Vue.js Documentation. https://vuejs.org/',
        '[7] SQLAlchemy Documentation. https://www.sqlalchemy.org/',
    ]
    for ref in refs:
        doc.add_paragraph(ref)
    
    # 保存文档
    output_path = 'C:\\Users\\沈\\Desktop\\智慧水利应用\\smart-water-system\\智慧水利系统详细设计报告_V2.docx'
    doc.save(output_path)
    print(f'详细设计报告 V2 已生成：{output_path}')
    return output_path

if __name__ == '__main__':
    generate_document()
