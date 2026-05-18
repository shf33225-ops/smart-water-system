from typing import List, Tuple, Optional, Dict, Any
import json
import re
from sqlalchemy.orm import Session
from app.models.models import SchemeSession, SchemeParameter, Scheme, Knowledge
from app.services.ai_service import AIService

# 方案类型定义
SCHEME_TYPES = {
    "灌溉工程": ["农田灌溉", "果园灌溉", "温室灌溉", "草坪灌溉"],
    "供水工程": ["村镇供水", "农村饮水", "小区供水", "厂区供水"],
    "水库工程": ["小型水库", "塘坝", "蓄水池"],
    "排水工程": ["农田排涝", "雨水排水", "污水排水"],
}

# 各类型方案的必填参数
REQUIRED_PARAMS = {
    "灌溉工程": [
        {"name": "灌溉面积", "unit": "亩", "question": "灌溉面积是多少亩？"},
        {"name": "作物类型", "unit": None, "question": "主要种植什么作物？（水稻/小麦/玉米/蔬菜/果树）", "options": ["水稻", "小麦", "玉米", "蔬菜", "果树", "其他"]},
        {"name": "水源条件", "unit": None, "question": "水源条件如何？（河流/水库/地下水/湖泊）", "options": ["河流", "水库", "地下水", "湖泊", "其他"]},
        {"name": "地形条件", "unit": None, "question": "项目所在地地形？（平原/丘陵/山地）", "options": ["平原", "丘陵", "山地"]},
        {"name": "预算范围", "unit": "万元", "question": "预算范围大概多少万元？"},
    ],
    "供水工程": [
        {"name": "供水人口", "unit": "人", "question": "供水人口多少人？"},
        {"name": "水源类型", "unit": None, "question": "水源类型？（地表水/地下水）", "options": ["地表水", "地下水"]},
        {"name": "用水定额", "unit": "L/人·天", "question": "人均日用水定额多少升？（一般 80-150 L/人·天）"},
        {"name": "输水距离", "unit": "km", "question": "输水距离大概多少公里？"},
        {"name": "预算范围", "unit": "万元", "question": "预算范围大概多少万元？"},
    ],
    "水库工程": [
        {"name": "库容", "unit": "万 m³", "question": "设计库容多少万立方米？"},
        {"name": "坝址条件", "unit": None, "question": "坝址地形条件？（峡谷/开阔地）", "options": ["峡谷", "开阔地"]},
        {"name": "防洪标准", "unit": None, "question": "防洪标准？（10 年一遇/20 年一遇/50 年一遇）", "options": ["10 年一遇", "20 年一遇", "50 年一遇", "100 年一遇"]},
        {"name": "工程等级", "unit": None, "question": "工程等级？（Ⅰ等/Ⅱ等/Ⅲ等/Ⅳ等/Ⅴ等）", "options": ["Ⅰ等", "Ⅱ等", "Ⅲ等", "Ⅳ等", "Ⅴ等"]},
        {"name": "预算范围", "unit": "万元", "question": "预算范围大概多少万元？"},
    ],
    "排水工程": [
        {"name": "排水面积", "unit": "亩", "question": "排水面积多少亩？"},
        {"name": "排水类型", "unit": None, "question": "排水类型？（农田排涝/雨水排水/污水排水）", "options": ["农田排涝", "雨水排水", "污水排水"]},
        {"name": "降雨强度", "unit": "mm/h", "question": "设计降雨强度多少 mm/h？"},
        {"name": "地形条件", "unit": None, "question": "地形条件？（平原/丘陵/低洼地）", "options": ["平原", "丘陵", "低洼地"]},
        {"name": "预算范围", "unit": "万元", "question": "预算范围大概多少万元？"},
    ],
}

# 阶段定义
STAGES = {
    1: "类型识别",
    2: "参数收集",
    3: "大纲确认",
    4: "内容生成",
    5: "评审修改",
    6: "定稿导出",
}


class SchemeGeneratorService:
    """方案生成服务"""

    def __init__(self, db: Session):
        self.db = db
        self.ai_service = AIService()

    # ==================== 会话管理 ====================

    def create_session(self, user_id: int, scheme_type: Optional[str] = None) -> SchemeSession:
        """创建方案会话"""
        session = SchemeSession(
            user_id=user_id,
            scheme_type=scheme_type,
            status="collecting" if scheme_type else "collecting",
            current_stage=1 if not scheme_type else 2,
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def get_session(self, session_id: int) -> Optional[SchemeSession]:
        """获取会话"""
        return self.db.query(SchemeSession).filter(SchemeSession.session_id == session_id).first()

    def update_session_status(self, session_id: int, status: str, current_stage: int = None):
        """更新会话状态"""
        session = self.get_session(session_id)
        if session:
            session.status = status
            if current_stage:
                session.current_stage = current_stage
            self.db.commit()

    # ==================== 参数管理 ====================

    def get_collected_params(self, session_id: int) -> List[SchemeParameter]:
        """获取已收集的参数"""
        return self.db.query(SchemeParameter).filter(
            SchemeParameter.session_id == session_id
        ).all()

    def save_parameter(self, session_id: int, param_name: str, param_value: str, 
                       param_unit: Optional[str] = None, is_confirmed: bool = True) -> SchemeParameter:
        """保存参数"""
        # 检查是否已存在该参数，存在则更新
        existing = self.db.query(SchemeParameter).filter(
            SchemeParameter.session_id == session_id,
            SchemeParameter.param_name == param_name
        ).first()
        
        if existing:
            existing.param_value = param_value
            existing.param_unit = param_unit
            existing.is_confirmed = is_confirmed
            self.db.commit()
            self.db.refresh(existing)
            return existing
        
        param = SchemeParameter(
            session_id=session_id,
            param_name=param_name,
            param_value=param_value,
            param_unit=param_unit,
            is_confirmed=is_confirmed
        )
        self.db.add(param)
        self.db.commit()
        self.db.refresh(param)
        return param

    def get_missing_params(self, session_id: int, scheme_type: str) -> List[Dict]:
        """获取未收集的必填参数"""
        collected = self.get_collected_params(session_id)
        collected_names = {p.param_name for p in collected}
        
        required = REQUIRED_PARAMS.get(scheme_type, [])
        missing = []
        for param in required:
            if param["name"] not in collected_names:
                missing.append(param)
        
        return missing

    def get_next_question(self, session_id: int, scheme_type: str) -> Optional[Dict]:
        """获取下一个要问的问题"""
        missing = self.get_missing_params(session_id, scheme_type)
        if not missing:
            return None
        # 返回第一个缺失的参数问题
        return missing[0]

    # ==================== 类型识别 ====================

    async def identify_scheme_type(self, user_message: str) -> Tuple[str, Optional[str]]:
        """
        识别方案类型
        返回：(scheme_type, sub_type) 或 (None, None) 如果不明确
        """
        # 关键词匹配
        type_keywords = {
            "灌溉工程": ["灌溉", "浇灌", "农田", "浇水", "滴灌", "喷灌"],
            "供水工程": ["供水", "饮水", "自来水", "水厂", "净水"],
            "水库工程": ["水库", "大坝", "蓄水", "坝址", "库容"],
            "排水工程": ["排水", "排涝", "雨水", "污水", "排污"],
        }
        
        matched_types = []
        for scheme_type, keywords in type_keywords.items():
            if any(kw in user_message for kw in keywords):
                matched_types.append(scheme_type)
        
        # 匹配到一个类型
        if len(matched_types) == 1:
            return matched_types[0], None
        
        # 匹配到多个类型，需要追问
        if len(matched_types) > 1:
            return None, "multiple"
        
        # 没有匹配到，使用 AI 识别
        prompt = f"""请分析用户需求，判断属于哪种水利工程类型。

用户需求：{user_message}

可选类型：
1. 灌溉工程 - 农田、果园等灌溉
2. 供水工程 - 村镇、农村饮水供水
3. 水库工程 - 小型水库、塘坝建设
4. 排水工程 - 农田排涝、雨水排水

请只回复类型名称（灌溉工程/供水工程/水库工程/排水工程），如果不属于以上任何类型，回复"其他"。
"""
        try:
            response = await self.ai_service._call_qwen_api([{"role": "user", "content": prompt}])
            response = response.strip()
            
            for scheme_type in type_keywords.keys():
                if scheme_type in response:
                    return scheme_type, None
            
            return None, "unclear"
        except Exception as e:
            print(f"AI 识别失败：{e}")
            return None, "error"

    # ==================== 大纲生成 ====================

    async def generate_outline(self, session_id: int) -> Tuple[List[Dict], str]:
        """生成方案大纲"""
        session = self.get_session(session_id)
        if not session:
            raise ValueError("会话不存在")
        
        params = self.get_collected_params(session_id)
        params_dict = {p.param_name: p.param_value + (p.param_unit or "") for p in params}
        
        # 获取相关知识
        knowledge = self._get_relevant_knowledge(session.scheme_type)
        
        prompt = f"""你是水利工程设计专家，请根据以下项目信息生成方案大纲。

【项目信息】
- 方案类型：{session.scheme_type}
{chr(10).join([f"- {p.param_name}: {p.param_value}{p.param_unit or ''}" for p in params])}

【相关知识】
{knowledge}

【大纲要求】
1. 符合相关水利规范标准
2. 包含以下核心章节：工程概况、水源工程、输配水系统、设备选型、投资估算
3. 输出 JSON 数组格式，每个元素包含 title（章节标题）和 description（章节简介）

示例格式：
[
    {{"title": "一、工程概况", "description": "项目背景、设计依据、基本参数"}},
    {{"title": "二、水源工程设计", "description": "取水口、泵站设计"}},
    ...
]

请生成方案大纲（只返回 JSON 数组）：
"""
        try:
            response = await self.ai_service._call_qwen_api([{"role": "user", "content": prompt}])
            
            # 解析 JSON
            outline = self._parse_json_response(response)
            
            # 保存到会话
            session.outline = json.dumps(outline, ensure_ascii=False)
            self.db.commit()
            
            return outline, "大纲生成成功，请确认是否满意"
            
        except Exception as e:
            print(f"大纲生成失败：{e}")
            # 返回默认大纲
            default_outline = self._get_default_outline(session.scheme_type)
            session.outline = json.dumps(default_outline, ensure_ascii=False)
            self.db.commit()
            return default_outline, "大纲生成成功（使用默认模板）"

    def _get_default_outline(self, scheme_type: str) -> List[Dict]:
        """获取默认大纲模板"""
        outlines = {
            "灌溉工程": [
                {"title": "一、工程概况", "description": "项目背景、设计依据、基本参数"},
                {"title": "二、水源工程设计", "description": "取水口、泵站设计"},
                {"title": "三、输配水管网设计", "description": "管网布局、管径计算"},
                {"title": "四、灌溉设备选型", "description": "灌溉方式、设备清单"},
                {"title": "五、投资估算", "description": "工程总投资、分项投资"},
            ],
            "供水工程": [
                {"title": "一、工程概况", "description": "项目背景、设计依据、供水规模"},
                {"title": "二、水源工程", "description": "水源地选择、取水构筑物"},
                {"title": "三、净水工程", "description": "净水工艺、构筑物设计"},
                {"title": "四、输配水管网", "description": "管网布置、水力计算"},
                {"title": "五、投资估算", "description": "工程总投资、运行成本"},
            ],
            "水库工程": [
                {"title": "一、工程概况", "description": "项目背景、工程等级、防洪标准"},
                {"title": "二、坝址选择", "description": "地形地质、坝址比选"},
                {"title": "三、大坝设计", "description": "坝型选择、结构设计"},
                {"title": "四、泄水建筑物", "description": "溢洪道、放水设施"},
                {"title": "五、投资估算", "description": "工程总投资、工期安排"},
            ],
            "排水工程": [
                {"title": "一、工程概况", "description": "项目背景、排水标准"},
                {"title": "二、排水系统布局", "description": "排水分区、系统形式"},
                {"title": "三、排水管道设计", "description": "管径计算、管道布置"},
                {"title": "四、排水泵站", "description": "泵站选址、设备选型"},
                {"title": "五、投资估算", "description": "工程总投资、运行费用"},
            ],
        }
        return outlines.get(scheme_type, outlines["灌溉工程"])

    # ==================== 内容生成 ====================

    async def generate_chapter_content(self, session_id: int, chapter_index: Optional[int] = None) -> str:
        """生成章节内容"""
        session = self.get_session(session_id)
        if not session or not session.outline:
            raise ValueError("会话不存在或大纲未生成")

        outline = json.loads(session.outline)
        params = self.get_collected_params(session_id)
        knowledge = self._get_relevant_knowledge(session.scheme_type)

        # 如果指定了章节索引，只生成该章节；否则生成全部
        if chapter_index is not None and 0 <= chapter_index < len(outline):
            chapters = [outline[chapter_index]]
        else:
            # 优化：只生成前 3 个章节，减少超时风险
            chapters = outline[:3]

        full_content = f"# {session.scheme_type}方案\n\n"

        for i, chapter in enumerate(chapters):
            prompt = f"""你是水利工程设计专家，请生成以下章节的详细内容。

【章节信息】
- 章节：{chapter['title']}
- 简介：{chapter['description']}

【项目参数】
{chr(10).join([f"- {p.param_name}: {p.param_value}{p.param_unit or ''}" for p in params])}

【相关知识】
{knowledge}

【内容要求】
1. 专业、详细、结构化
2. 包含必要的计算过程和公式
3. 引用相关规范标准
4. 使用 Markdown 格式
5. 内容长度控制在 800 字以内

请生成内容：
"""
            try:
                print(f"[方案生成] 正在生成章节：{chapter['title']}")
                print(f"[方案生成] Prompt 长度：{len(prompt)} 字符")
                response = await self.ai_service._call_qwen_api([{"role": "user", "content": prompt}])
                print(f"[方案生成] 响应长度：{len(response)} 字符")
                full_content += f"\n## {chapter['title']}\n\n{response}\n\n"
            except Exception as e:
                print(f"[方案生成] 章节 {chapter['title']} 生成失败：{e}")
                import traceback
                traceback.print_exc()
                full_content += f"\n## {chapter['title']}\n\n（内容生成失败）\n\n"
        
        return full_content

    # ==================== 方案保存 ====================

    def save_scheme(self, session_id: int, title: str, content: str, 
                    is_final: int = 0, status: int = 0) -> Scheme:
        """保存方案"""
        session = self.get_session(session_id)
        if not session:
            raise ValueError("会话不存在")
        
        # 检查是否已有方案，有则增加版本号
        existing = self.db.query(Scheme).filter(
            Scheme.session_id == session_id
        ).order_by(Scheme.version.desc()).first()
        
        version = (existing.version + 1) if existing else 1
        
        scheme = Scheme(
            session_id=session_id,
            user_id=session.user_id,
            title=title,
            content=content,
            version=version,
            is_final=is_final,
            status=status
        )
        self.db.add(scheme)
        
        # 更新会话状态
        session.status = "completed"
        session.current_stage = 6
        
        self.db.commit()
        self.db.refresh(scheme)
        return scheme

    # ==================== 工具方法 ====================

    def _get_relevant_knowledge(self, scheme_type: str) -> str:
        """获取相关知识"""
        type_keywords = {
            "灌溉工程": ["灌溉", "节水"],
            "供水工程": ["供水", "饮水", "水质"],
            "水库工程": ["水库", "大坝"],
            "排水工程": ["排水", "排涝"],
        }
        
        keywords = type_keywords.get(scheme_type, [])
        if not keywords:
            return ""
        
        # 查询相关知识
        knowledge_list = []
        for kw in keywords:
            items = self.db.query(Knowledge).filter(
                Knowledge.content.like(f"%{kw}%")
            ).limit(3).all()
            for item in items:
                knowledge_list.append(f"- 《{item.title}》：{item.content}")
        
        return "\n".join(knowledge_list[:5]) if knowledge_list else "暂无相关知识"

    def _parse_json_response(self, response: str) -> List[Dict]:
        """解析 JSON 响应"""
        # 尝试提取 JSON 部分
        match = re.search(r'\[.*\]', response, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
        # 解析失败返回空列表
        return []
