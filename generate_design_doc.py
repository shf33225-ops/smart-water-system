from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

# 设置文档默认字体
doc.styles['Normal'].font.name = u'宋体'
doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), u'宋体')
doc.styles['Normal'].font.size = Pt(10.5)

# 标题
title = doc.add_heading('智慧水利应用系统详细设计报告', level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# 版本控制信息表
doc.add_heading('版本控制信息', level=1)
version_table = doc.add_table(rows=5, cols=4)
version_table.style = 'Table Grid'

headers = ['版本号', '修改作者', '修改日期', '修改说明']
for i, header in enumerate(headers):
    cell = version_table.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].font.bold = True

versions = [
    ['V1.0.0', '沈', '2026-04-20', '初稿完成'],
    ['V1.0.1', '开发团队', '2026-04-21', '补充数据库设计'],
    ['V1.0.2', '开发团队', '2026-04-22', '完善接口设计'],
    ['V1.0.3', '开发团队', '2026-04-23', '最终审核版'],
]
for i, v in enumerate(versions):
    for j, text in enumerate(v):
        version_table.rows[i+1].cells[j].text = text

doc.add_page_break()

# 目录
doc.add_heading('目录', level=1)
sections = [
    '一、功能模块设计',
    '二、类设计',
    '三、接口设计',
    '四、数据库设计',
    '五、业务流程细化',
    '六、算法设计',
    '七、异常处理设计',
    '八、安全设计',
    '九、可扩展性设计',
    '十、性能优化策略',
    '十一、测试方案设计',
]
for section in sections:
    doc.add_paragraph(section)

doc.add_page_break()

# 一、功能模块设计
doc.add_heading('一、功能模块设计', level=1)

doc.add_heading('1.1 系统总体架构', level=2)
doc.add_paragraph('系统采用前后端分离的分层架构，自顶向下分为五层：')
arch_list = [
    '表示层：Vue3 前端界面，负责用户交互与数据展示',
    '业务逻辑层：FastAPI 后端，处理对话、检索、生成核心逻辑',
    '数据访问层：MySQL+SQLAlchemy，负责结构化数据存储与访问',
    '大模型服务层：对接通义千问 LLM，提供文本生成能力',
    '检索增强层：基于知识库的 RAG 检索，实现专业知识召回',
]
for item in arch_list:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('1.2 核心功能模块', level=2)

modules = [
    {
        'name': '1.2.1 用户认证模块（auth）',
        'desc': '负责用户注册、登录、身份验证与权限管理',
        'functions': [
            '用户注册：创建新用户账号，密码加密存储',
            '用户登录：验证用户名密码，生成 JWT Token',
            '权限验证：解析 Token，验证用户身份与角色权限',
            '日志记录：记录登录、注册等关键操作'
        ],
        'dataflow': '用户输入→参数校验→数据库查询→密码验证→Token 生成→返回凭证',
    },
    {
        'name': '1.2.2 对话交互模块（chat）',
        'desc': '负责多轮自然语言对话管理与 AI 回复生成',
        'functions': [
            '对话创建：初始化新对话会话',
            '消息处理：接收用户消息，保存对话历史',
            'AI 调用：调用大模型服务生成智能回复',
            '上下文管理：维护多轮对话上下文'
        ],
        'dataflow': '用户消息→对话历史加载→AI 服务调用→回复生成→保存对话→返回结果',
    },
    {
        'name': '1.2.3 知识库管理模块（knowledge）',
        'desc': '负责水利专业知识的录入、存储、检索与管理',
        'functions': [
            '知识录入：添加新的水利规范、案例、数据',
            '知识查询：按类型、关键词检索知识',
            '知识审核：管理员审核知识内容',
            '状态管理：控制知识的发布/草稿状态'
        ],
        'dataflow': '知识输入→格式校验→数据库存储→索引建立→检索服务',
    },
    {
        'name': '1.2.4 AI 服务模块（ai_service）',
        'desc': '负责对接大模型 API，提供智能问答能力',
        'functions': [
            'API 调用：调用通义千问大模型接口',
            'Prompt 构建：构建系统提示与对话消息',
            '响应处理：解析 API 返回，提取关键信息',
            '降级处理：API 失败时提供规则匹配回复'
        ],
        'dataflow': '对话消息→Prompt 构建→API 调用→响应解析→结果返回',
    },
    {
        'name': '1.2.5 数据持久化模块（db）',
        'desc': '负责数据库连接、会话管理与数据 CRUD 操作',
        'functions': [
            '连接管理：维护数据库连接池',
            '会话管理：提供数据库会话对象',
            'ORM 映射：SQLAlchemy 模型映射',
            '事务处理：支持事务提交与回滚'
        ],
        'dataflow': '请求到达→会话获取→数据操作→事务提交→会话关闭',
    },
]

for mod in modules:
    doc.add_heading(mod['name'], level=3)
    doc.add_paragraph(mod['desc'])
    doc.add_paragraph('功能列表：')
    for func in mod['functions']:
        doc.add_paragraph(func, style='List Bullet')
    doc.add_paragraph('数据流：' + mod['dataflow'])

doc.add_heading('1.3 模块调用关系', level=2)
doc.add_paragraph('模块间调用关系：')
doc.add_paragraph('前端 → 认证模块 → 数据访问层 → 数据库', style='List Bullet')
doc.add_paragraph('前端 → 对话模块 → AI 服务模块 → 外部 API', style='List Bullet')
doc.add_paragraph('前端 → 知识库模块 → 数据访问层 → 数据库', style='List Bullet')

doc.add_page_break()

# 二、类设计
doc.add_heading('二、类设计', level=1)

doc.add_heading('2.1 数据模型类（Models）', level=2)
doc.add_paragraph('所有模型类继承自 SQLAlchemy Base，定义如下：')

models_code = """
class User(Base):
    \"\"\"用户表模型\"\"\"
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(Integer, default=0, comment="0:普通用户 1:管理员")
    create_time = Column(DateTime, server_default=func.now())

class Dialog(Base):
    \"\"\"对话表模型\"\"\"
    __tablename__ = "dialogs"
    dialog_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    content = Column(Text, nullable=False, comment="多轮对话内容 JSON")
    context = Column(Text, comment="上下文信息")
    create_time = Column(DateTime, server_default=func.now())

class Knowledge(Base):
    \"\"\"知识库表模型\"\"\"
    __tablename__ = "knowledge"
    know_id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    type = Column(String(50), comment="规范/案例/数据")
    content = Column(Text, nullable=False)
    status = Column(Integer, default=1, comment="0:草稿 1:已发布")
    create_time = Column(DateTime, server_default=func.now())

class Scheme(Base):
    \"\"\"方案表模型\"\"\"
    __tablename__ = "schemes"
    scheme_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    status = Column(Integer, default=0, comment="0:草稿 1:已完成")
    create_time = Column(DateTime, server_default=func.now())

class Log(Base):
    \"\"\"操作日志表模型\"\"\"
    __tablename__ = "logs"
    log_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    operation = Column(String(100), nullable=False)
    result = Column(Integer, comment="0:失败 1:成功")
    create_time = Column(DateTime, server_default=func.now())
"""
doc.add_paragraph(models_code)

doc.add_heading('2.2 数据模式类（Schemas）', level=2)
doc.add_paragraph('使用 Pydantic 定义请求/响应数据结构：')

schemas_code = """
class UserCreate(UserBase):
    \"\"\"用户创建请求\"\"\"
    username: str (min_length=3, max_length=50)
    password: str (min_length=6)

class UserLogin(BaseModel):
    \"\"\"用户登录请求\"\"\"
    username: str
    password: str

class UserResponse(UserBase):
    \"\"\"用户响应\"\"\"
    user_id: int
    role: int
    create_time: datetime

class Token(BaseModel):
    \"\"\"Token 响应\"\"\"
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class ChatRequest(BaseModel):
    \"\"\"对话请求\"\"\"
    message: str
    dialog_id: Optional[int] = None

class ChatResponse(BaseModel):
    \"\"\"对话响应\"\"\"
    response: str
    dialog_id: int
    sources: Optional[List[str]] = None

class KnowledgeCreate(BaseModel):
    \"\"\"知识创建请求\"\"\"
    title: str
    type: str
    content: str

class KnowledgeResponse(BaseModel):
    \"\"\"知识响应\"\"\"
    know_id: int
    title: str
    type: str
    content: str
    status: int
    create_time: datetime
"""
doc.add_paragraph(schemas_code)

doc.add_heading('2.3 服务类（Services）', level=2)

ai_service_code = """
class AIService:
    \"\"\"AI 服务类 - 通义千问版\"\"\"
    
    属性:
        api_key: str - API 密钥
        base_url: str - API 基础 URL
        model: str - 模型名称
        system_prompt: str - 系统提示词
    
    方法:
        __init__() -> None
            初始化服务，加载配置
            
        async generate_response(messages, user_id) -> Tuple[str, List[str]]
            生成 AI 回复
            参数：messages - 对话历史，user_id - 用户 ID
            返回：(回复文本，参考来源)
            
        async _call_qwen_api(messages) -> str
            调用通义千问 API
            参数：messages - 对话消息列表
            返回：AI 生成的回复
            
        _extract_sources(response) -> List[str]
            从回复中提取参考来源
            
        _generate_simple_response(user_message) -> str
            生成规则匹配回复（降级方案）
"""
doc.add_paragraph(ai_service_code)

doc.add_heading('2.4 核心配置类', level=2)

config_code = """
class Settings(BaseSettings):
    \"\"\"系统配置类\"\"\"
    
    属性:
        DATABASE_URL: str - 数据库连接 URL
        DB_HOST: str - 数据库主机
        DB_PORT: int - 数据库端口
        DB_USER: str - 数据库用户
        DB_PASSWORD: str - 数据库密码
        DB_NAME: str - 数据库名称
        
        SECRET_KEY: str - JWT 密钥
        ALGORITHM: str - JWT 算法 (默认 HS256)
        ACCESS_TOKEN_EXPIRE_MINUTES: int - Token 过期时间
        
        DASHSCOPE_API_KEY: str - 通义千问 API 密钥
        DASHSCOPE_BASE_URL: str - API 基础 URL
        LLM_MODEL: str - 模型名称 (默认 qwen-plus)
"""
doc.add_paragraph(config_code)

doc.add_page_break()

# 三、接口设计
doc.add_heading('三、接口设计', level=1)

doc.add_heading('3.1 认证接口', level=2)
auth_api = """
POST /api/auth/register
  描述：用户注册
  请求体：UserCreate {username: str, password: str}
  响应：UserResponse {user_id, username, role, create_time}
  错误：400 用户名已存在

POST /api/auth/login
  描述：用户登录
  请求体：UserLogin {username: str, password: str}
  响应：Token {access_token, token_type, user}
  错误：401 用户名或密码错误
"""
doc.add_paragraph(auth_api)

doc.add_heading('3.2 对话接口', level=2)
chat_api = """
POST /api/chat/chat
  描述：AI 对话
  请求头：Authorization: Bearer <token>
  请求体：ChatRequest {message: str, dialog_id: int?}
  响应：ChatResponse {response: str, dialog_id: int, sources: str[]?}
  错误：401 未授权

GET /api/chat/dialogs
  描述：获取对话历史
  请求头：Authorization: Bearer <token>
  参数：skip=0, limit=20
  响应：DialogResponse[]
  错误：401 未授权

DELETE /api/chat/dialogs/{dialog_id}
  描述：删除对话
  请求头：Authorization: Bearer <token>
  响应：{message: str}
  错误：404 对话不存在
"""
doc.add_paragraph(chat_api)

doc.add_heading('3.3 知识库接口', level=2)
knowledge_api = """
POST /api/knowledge/
  描述：创建知识（仅管理员）
  请求头：Authorization: Bearer <token>
  请求体：KnowledgeCreate {title: str, type: str, content: str}
  响应：KnowledgeResponse
  错误：403 权限不足

GET /api/knowledge/
  描述：获取知识列表
  参数：skip=0, limit=50, type?
  响应：KnowledgeResponse[]

GET /api/knowledge/{know_id}
  描述：获取知识详情
  响应：KnowledgeResponse
  错误：404 知识不存在
"""
doc.add_paragraph(knowledge_api)

doc.add_heading('3.4 错误码定义', level=2)
error_codes = """
200 OK - 请求成功
400 Bad Request - 请求参数错误
401 Unauthorized - 未授权，Token 无效或缺失
403 Forbidden - 权限不足
404 Not Found - 资源不存在
500 Internal Server Error - 服务器内部错误
"""
doc.add_paragraph(error_codes)

doc.add_page_break()

# 四、数据库设计
doc.add_heading('四、数据库设计', level=1)

doc.add_heading('4.1 数据库表结构', level=2)

db_tables = """
1. users（用户表）
   字段：user_id(PK,INT,AI), username(VARCHAR(50),UNIQUE,NN), 
        password(VARCHAR(255),NN), role(INT,DEFAULT 0), 
        create_time(DATETIME,DEFAULT NOW())
   索引：idx_username(username)

2. dialogs（对话表）
   字段：dialog_id(PK,INT,AI), user_id(INT,FK,NN), 
        content(TEXT,NN), context(TEXT), 
        create_time(DATETIME,DEFAULT NOW())
   索引：idx_user_id(user_id)
   外键：user_id -> users(user_id) ON DELETE CASCADE

3. knowledge（知识库表）
   字段：know_id(PK,INT,AI), title(VARCHAR(200),NN), 
        type(VARCHAR(50)), content(TEXT,NN), 
        status(INT,DEFAULT 1), create_time(DATETIME,DEFAULT NOW())
   索引：idx_type(type), idx_status(status)

4. schemes（方案表）
   字段：scheme_id(PK,INT,AI), user_id(INT,FK,NN), 
        title(VARCHAR(200),NN), content(TEXT,NN), 
        status(INT,DEFAULT 0), create_time(DATETIME,DEFAULT NOW())
   索引：idx_user_id(user_id)
   外键：user_id -> users(user_id) ON DELETE CASCADE

5. logs（操作日志表）
   字段：log_id(PK,INT,AI), user_id(INT,FK), 
        operation(VARCHAR(100),NN), result(INT), 
        create_time(DATETIME,DEFAULT NOW())
   索引：idx_user_id(user_id), idx_create_time(create_time)
   外键：user_id -> users(user_id) ON DELETE SET NULL
"""
doc.add_paragraph(db_tables)

doc.add_heading('4.2 缓存策略', level=2)
cache_strategy = """
1. JWT Token 缓存
   - Token 有效期 1440 分钟（24 小时）
   - 前端 localStorage 存储，避免重复登录

2. 数据库连接池
   - pool_pre_ping=True：连接前验证
   - pool_recycle=3600：1 小时回收连接

3. 热点数据缓存（扩展）
   - 知识库热点数据可缓存至 Redis
   - 对话历史可缓存最近 10 条
"""
doc.add_paragraph(cache_strategy)

doc.add_page_break()

# 五、业务流程细化
doc.add_heading('五、业务流程细化', level=1)

doc.add_heading('5.1 用户注册流程', level=2)
register_flow = """
流程图：
[开始] → [输入用户名密码] → [参数校验] → [检查用户名是否存在]
    ↓
[存在：返回错误]  [不存在：密码加密]
    ↓
[创建用户记录] → [记录操作日志] → [返回用户信息] → [结束]

业务规则：
- 用户名：3-50 字符，唯一
- 密码：至少 6 字符，加密存储（bcrypt）
- 角色：默认普通用户（role=0）
"""
doc.add_paragraph(register_flow)

doc.add_heading('5.2 用户登录流程', level=2)
login_flow = """
流程图：
[开始] → [输入用户名密码] → [查询用户] → [验证密码]
    ↓
[失败：记录日志，返回错误]  [成功：生成 JWT Token]
    ↓
[记录登录日志] → [返回 Token 和用户信息] → [结束]

业务规则：
- Token 有效期 24 小时
- 登录失败记录日志
- Token 包含 user_id（字符串类型）
"""
doc.add_paragraph(login_flow)

doc.add_heading('5.3 AI 对话流程', level=2)
chat_flow = """
流程图：
[开始] → [验证 Token] → [获取 dialog_id] → [加载历史对话]
    ↓
[添加用户消息] → [调用 AI 服务] → [生成回复]
    ↓
[保存对话历史] → [返回回复和来源] → [结束]

业务规则：
- 多轮对话保存完整上下文（JSON 格式）
- AI 调用超时 60 秒
- 支持降级规则匹配回复
"""
doc.add_paragraph(chat_flow)

doc.add_heading('5.4 知识管理流程', level=2)
knowledge_flow = """
流程图：
[开始] → [验证管理员权限] → [接收知识数据] → [参数校验]
    ↓
[保存到数据库] → [设置状态为已发布] → [返回知识信息] → [结束]

业务规则：
- 仅管理员可创建/修改知识
- 知识状态：0=草稿，1=已发布
- 支持按类型分类：规范/案例/数据
"""
doc.add_paragraph(knowledge_flow)

doc.add_page_break()

# 六、算法设计
doc.add_heading('六、算法设计', level=1)

doc.add_heading('6.1 JWT 认证算法', level=2)
jwt_algo = """
算法说明：
- 采用 HS256（HMAC-SHA256）对称加密
- Payload 包含：sub(user_id), exp(过期时间)
- 签名：HMACSHA256(base64UrlEncode(header) + "." + base64UrlEncode(payload), secret)

时间复杂度：O(1)
空间复杂度：O(1)
"""
doc.add_paragraph(jwt_algo)

doc.add_heading('6.2 密码加密算法', level=2)
bcrypt_algo = """
算法说明：
- 采用 bcrypt 算法，带盐值哈希
- 盐值 rounds=12（passlib 默认）
- 验证：bcrypt.checkpw(plain_password, hashed_password)

时间复杂度：O(n)，n 为密码长度
空间复杂度：O(1)
安全性：抗彩虹表攻击，抗暴力破解
"""
doc.add_paragraph(bcrypt_algo)

doc.add_heading('6.3 AI 回复生成算法', level=2)
ai_algo = """
算法说明：
1. 构建 Prompt：system_prompt + 对话历史
2. 调用通义千问 API（qwen-plus 模型）
3. 解析响应，提取内容和参考来源
4. 降级处理：API 失败时使用规则匹配

规则匹配算法：
- 关键词匹配（灌溉、供水、水库等）
- 预定义模板回复
- 时间复杂度：O(n*m)，n 为关键词数，m 为消息长度

性能指标：
- API 调用：响应时间<30 秒
- 规则匹配：响应时间<1 秒
"""
doc.add_paragraph(ai_algo)

doc.add_heading('6.4 数据库查询优化', level=2)
db_optimize = """
优化策略：
1. 索引设计：
   - users.username：唯一索引，加速登录查询
   - dialogs.user_id：加速用户对话历史查询
   - knowledge.type/status：加速知识筛选
   
2. 外键约束：
   - ON DELETE CASCADE：用户删除时级联删除对话/方案
   - ON DELETE SET NULL：用户删除时日志保留

3. 查询优化：
   - 分页查询：offset/limit 限制结果集
   - 按需查询：只查询必要字段
"""
doc.add_paragraph(db_optimize)

doc.add_page_break()

# 七、异常处理设计
doc.add_heading('七、异常处理设计', level=1)

doc.add_heading('7.1 异常类型定义', level=2)
exceptions = """
1. HTTPException（FastAPI）
   - 400：参数错误
   - 401：认证失败
   - 403：权限不足
   - 404：资源不存在
   
2. JWTError
   - Token 解析失败
   - Token 过期
   - Token 格式错误
   
3. SQLAlchemyError
   - 数据库连接失败
   - SQL 执行错误
   - 事务回滚
   
4. ValueError
   - 类型转换错误
   - 数据格式错误
"""
doc.add_paragraph(exceptions)

doc.add_heading('7.2 异常处理机制', level=2)
handle_mech = """
1. 全局异常捕获（FastAPI）
   - 统一返回 JSON 格式错误
   - 不暴露技术细节
   
2. 业务异常处理
   - 参数校验：Pydantic 自动校验
   - 认证异常：OAuth2PasswordBearer 拦截
   - 数据库异常：try-except-finally
   
3. 降级处理
   - AI API 失败 → 规则匹配回复
   - 数据库失败 → 返回缓存数据
"""
doc.add_paragraph(handle_mech)

doc.add_heading('7.3 日志管理', level=2)
log_design = """
日志策略：
1. 操作日志（数据库存储）
   - 表：logs
   - 记录：user_id, operation, result, create_time
   - 用途：审计、追溯、分析
   
2. 系统日志（文件存储）
   - 后端启动日志
   - API 调用日志
   - 异常堆栈日志
   
3. 日志级别
   - INFO：正常操作
   - WARNING：可恢复异常
   - ERROR：严重错误
"""
doc.add_paragraph(log_design)

doc.add_page_break()

# 八、安全设计
doc.add_heading('八、安全设计', level=1)

doc.add_heading('8.1 身份认证', level=2)
auth_security = """
1. JWT Token 认证
   - 登录成功后发放 Token
   - Token 有效期 24 小时
   - 每次请求携带 Token 验证
   
2. OAuth2 Password Bearer
   - 标准 OAuth2 协议
   - 支持自动刷新 Token（扩展）
   
3. 权限控制（RBAC）
   - 普通用户：使用核心功能
   - 管理员：管理知识库、查看日志
"""
doc.add_paragraph(auth_security)

doc.add_heading('8.2 数据加密', level=2)
data_security = """
1. 密码加密
   - 算法：bcrypt
   - 盐值：自动生成
   - 存储：$2b$12$...（60 字符）
   
2. Token 签名
   - 算法：HS256
   - 密钥：SECRET_KEY（环境变量）
   
3. 敏感数据保护
   - 不暴露密码、Token 原文
   - 日志脱敏处理
"""
doc.add_paragraph(data_security)

doc.add_heading('8.3 常见攻击防护', level=2)
attack_prevention = """
1. SQL 注入防护
   - 使用 ORM（SQLAlchemy）
   - 参数化查询，禁止拼接 SQL
   
2. XSS 防护
   - 前端自动转义用户输入
   - 后端清洗危险标签
   
3. CSRF 防护
   - Token 验证请求来源
   - 敏感操作二次确认（扩展）
   
4. 越权访问防护
   - 验证 user_id 匹配
   - 管理员权限检查
"""
doc.add_paragraph(attack_prevention)

doc.add_heading('8.4 CORS 配置', level=2)
cors_config = """
跨域配置：
- allow_origins: ["*"]（开发环境）
- allow_credentials: True
- allow_methods: ["*"]
- allow_headers: ["*"]

生产环境建议：
- 限制具体域名
- 启用 HTTPS
"""
doc.add_paragraph(cors_config)

doc.add_page_break()

# 九、可扩展性设计
doc.add_heading('九、可扩展性设计', level=1)

doc.add_heading('9.1 模块化设计', level=2)
modular_design = """
1. 低耦合高内聚
   - 模块间通过标准 API 通信
   - 单一模块专注单一职责
   
2. 依赖注入
   - get_db()：数据库会话注入
   - get_current_user()：用户认证注入
   
3. 配置分离
   - .env 文件管理配置
   - 支持多环境切换
"""
doc.add_paragraph(modular_design)

doc.add_heading('9.2 扩展点预留', level=2)
extension_points = """
1. RAG 向量检索（待实现）
   - 接入 FAISS 向量库
   - 实现语义检索
   
2. 方案导出功能（待实现）
   - 导出 Word/PDF
   - python-docx + ReportLab
   
3. 多模型支持
   - 支持切换 LLM 模型
   - 配置 LLM_MODEL 参数
   
4. Redis 缓存（待实现）
   - 缓存热点数据
   - 会话管理
"""
doc.add_paragraph(extension_points)

doc.add_heading('9.3 部署扩展', level=2)
deploy_extension = """
1. 单机部署（当前）
   - 前端：Vite Dev Server
   - 后端：Uvicorn
   - 数据库：MySQL 本地
   
2. 生产部署（扩展）
   - 前端：Nginx 静态服务
   - 后端：Gunicorn + Uvicorn workers
   - 数据库：MySQL 主从复制
   
3. 容器化部署（扩展）
   - Docker 容器封装
   - Docker Compose 编排
"""
doc.add_paragraph(extension_points)

doc.add_page_break()

# 十、性能优化策略
doc.add_heading('十、性能优化策略', level=1)

doc.add_heading('10.1 数据库优化', level=2)
db_perf = """
1. 索引优化
   - 主键索引：所有表
   - 唯一索引：users.username
   - 外键索引：dialogs.user_id, schemes.user_id
   - 业务索引：knowledge.type/status
   
2. 查询优化
   - 分页查询限制结果集
   - 按需查询减少 IO
   
3. 连接池配置
   - pool_pre_ping=True
   - pool_recycle=3600
"""
doc.add_paragraph(db_perf)

doc.add_heading('10.2 异步处理', level=2)
async_perf = """
1. FastAPI 异步接口
   - async/await 异步 IO
   - 非阻塞请求处理
   
2. AI 调用异步
   - 避免阻塞主线程
   - 超时控制 60 秒
   
3. 前端异步加载
   - Axios 异步请求
   - 加载状态提示
"""
doc.add_paragraph(async_perf)

doc.add_heading('10.3 性能指标', level=2)
perf_metrics = """
性能目标：
- 登录响应：<1 秒
- 对话响应：<30 秒（AI 生成）
- 知识查询：<2 秒
- 并发用户：20+

优化手段：
- 数据库索引
- 连接池复用
- 异步非阻塞
- 超时控制
"""
doc.add_paragraph(perf_metrics)

doc.add_page_break()

# 十一、测试方案设计
doc.add_heading('十一、测试方案设计', level=1)

doc.add_heading('11.1 单元测试', level=2)
unit_test = """
测试范围：
1. 密码加密验证
   - test_verify_password()
   - test_get_password_hash()
   
2. Token 生成验证
   - test_create_access_token()
   - test_jwt_sub_string()
   
3. AI 服务测试
   - test_ai_service_init()
   - test_generate_simple_response()

测试工具：pytest
覆盖率目标：>70%
"""
doc.add_paragraph(unit_test)

doc.add_heading('11.2 接口测试', level=2)
api_test = """
测试接口：
1. 认证接口
   - POST /api/auth/register
   - POST /api/auth/login
   
2. 对话接口
   - POST /api/chat/chat
   - GET /api/chat/dialogs
   - DELETE /api/chat/dialogs/{id}
   
3. 知识库接口
   - GET /api/knowledge/
   - POST /api/knowledge/

测试工具：httpx + pytest
"""
doc.add_paragraph(api_test)

doc.add_heading('11.3 集成测试', level=2)
integration_test = """
测试场景：
1. 完整登录流程
   注册 → 登录 → 获取 Token → 访问受保护接口
   
2. 多轮对话流程
   登录 → 发起对话 → 多轮交互 → 保存历史 → 删除对话
   
3. 知识管理流程
   登录管理员 → 创建知识 → 查询知识 → 验证状态

测试工具：Postman / Swagger UI
"""
doc.add_paragraph(integration_test)

doc.add_heading('11.4 性能测试', level=2)
perf_test = """
测试内容：
1. 响应时间测试
   - 登录接口：<1 秒
   - 对话接口：<30 秒
   - 知识查询：<2 秒
   
2. 并发测试
   - 模拟 20 用户同时在线
   - 无明显卡顿
   
3. 稳定性测试
   - 连续运行 24 小时
   - 无内存泄漏、无崩溃

测试工具：locust / jmeter（扩展）
"""
doc.add_paragraph(perf_test)

# 保存文档
output_path = r'C:\Users\沈\Desktop\智慧水利应用\smart-water-system\详细设计报告.docx'
doc.save(output_path)
print(f'文档保存成功！路径：{output_path}')
