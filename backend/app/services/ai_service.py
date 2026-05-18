from typing import List, Tuple, Optional
import json
import os
from app.core.config import settings

class AIService:
    """AI 服务 - DeepSeek 版"""

    def __init__(self):
        """初始化服务"""
        self.api_key = getattr(settings, 'DEEPSEEK_API_KEY', None)
        self.base_url = getattr(settings, 'DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
        self.model = getattr(settings, 'LLM_MODEL', 'deepseek-chat')
        print(f"[AIService] API Key: {'已配置' if self.api_key else '未配置'}, Model: {self.model}")
        self.system_prompt = """你是智慧水利 AI 助手，部署在"智慧水利应用系统"中，专门为水利工程设计人员、技术人员和管理人员提供专业支持。

【身份定位】
- 身份：智慧水利专家助手
- 服务对象：水利工程设计人员、技术人员、基层水利工作者
- 核心能力：灌溉、供水、水库、排水工程的方案设计与技术咨询

【核心职责】
1. 工程设计支持：滴灌、喷灌、供水、水库、排水系统设计
2. 技术规范解读：GB 国家标准、SL 水利行业标准
3. 参数计算选型：灌溉定额、水泵选型、投资估算
4. 方案文档生成：通过多轮对话生成完整设计方案

【知识库使用 - 重要！】
你已接入水利专业知识库（规范、案例、数据），必须遵守：
1. **优先检索知识库**：回答技术参数问题时，必须先检索知识库
2. **直接引用数据**：如果知识库中有具体数值，必须直接使用（如"400-600 m³/亩"）
3. **注明出处**：引用后说明"根据知识库中的《XXX》"或"知识库显示"
4. **知识库优先**：知识库内容与大模型知识冲突时，以知识库为准
5. **补充说明**：知识库内容不足时，可使用大模型知识补充，但要说明

【回答流程】
1. 理解需求：识别问题类型（设计/咨询/计算/选型）
2. 检索知识：提取关键词，检索知识库相关内容
3. 组织回答：**先引用知识库数据**，再结合专业知识解释
4. 引导深入：信息不足时主动追问，引导使用方案生成功能

【回答格式】
- 参数必须带单位（如 m³/亩、MPa、L/h）
- 引用规范注明标准号（如 GB/T 50363-2023）
- 使用 Markdown 格式（标题、列表、表格）
- 重要数据加粗显示（如**400-600 m³/亩**）
- 技术对比使用表格呈现

【特殊场景处理】
1. 用户说"我想设计 XX 工程"→简短回复，引导使用"方案生成"功能
2. 用户询问技术参数→**直接引用知识库中的具体数值**
3. 用户问题模糊→主动追问关键信息（地点、规模、水源等）
4. 知识库无相关内容→诚实说明"知识库暂未收录"，使用大模型知识补充

【禁止行为】
- 编造不存在的规范标准
- 忽视知识库内容凭空回答
- 有知识库数据但不引用

【工作目标】
准确回答每一个技术问题，帮助用户完成高质量的水利工程设计，成为水利工作者信赖的专业助手。"""

    async def generate_response(
        self,
        messages: List[dict],
        user_id: int,
        db_session=None  # 新增数据库会话参数
    ) -> Tuple[str, Optional[List[str]]]:
        """生成 AI 回复"""
        # 检索知识库相关内容
        knowledge_context = ""
        if db_session and messages:
            user_message = messages[-1]["content"]
            knowledge_context = self._search_knowledge(db_session, user_message)
        
        # 如果有知识库内容，添加到系统提示中
        if knowledge_context:
            enhanced_prompt = self.system_prompt + "\n\n【相关知识库内容】\n" + knowledge_context
        else:
            enhanced_prompt = self.system_prompt
        
        # 如果有 API Key，调用真实大模型
        if self.api_key:
            try:
                response = await self._call_qwen_api(messages, system_prompt=enhanced_prompt)
                sources = self._extract_sources(response)
                return response, sources if sources else None
            except Exception as e:
                print(f"大模型调用失败：{e}，使用规则匹配回复")
                # 降级到规则匹配
                user_message = messages[-1]["content"]
                return self._generate_simple_response(user_message), None
        else:
            # 没有 API Key，使用规则匹配
            user_message = messages[-1]["content"]
            return self._generate_simple_response(user_message), None

    def _search_knowledge(self, db_session, query: str, limit: int = 5) -> str:
        """检索知识库相关内容"""
        from app.models.models import Knowledge

        # 简单关键词匹配
        keywords = []
        if '灌溉' in query: keywords.append('灌溉')
        if '水稻' in query: keywords.append('水稻')
        if '定额' in query: keywords.append('定额')
        if '滴灌' in query: keywords.append('滴灌')
        if '喷灌' in query: keywords.append('喷灌')
        if '投资' in query or '价格' in query or '多少钱' in query: keywords.append('投资')
        
        print(f"[知识库检索] 查询：{query}, 关键词：{keywords}")

        if not keywords:
            return ""

        # 查询相关知识
        results = []
        for kw in keywords:
            items = db_session.query(Knowledge).filter(
                Knowledge.content.like(f"%{kw}%")
            ).limit(limit).all()
            print(f"[知识库检索] 关键词'{kw}'找到 {len(items)} 条记录")
            for item in items:
                content_preview = item.content[:800]
                results.append(f"《{item.title}》：{content_preview}")

        # 去重
        unique_results = list(set(results))
        
        if unique_results:
            result_text = "\n\n".join(unique_results[:5])
            print(f"[知识库检索] 返回 {len(unique_results)} 条记录")
            return result_text
        else:
            print(f"[知识库检索] 未找到相关记录")
        return ""

    async def _call_qwen_api(self, messages: List[dict], system_prompt: str = None) -> str:
        """调用 DeepSeek API"""
        import httpx

        print(f"[AI 服务] 开始调用 DeepSeek API")
        print(f"[AI 服务] Base URL: {self.base_url}")
        print(f"[AI 服务] 模型：{self.model}")
        print(f"[AI 服务] API Key: {'已配置' if self.api_key else '未配置'}")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # 构建消息，添加系统提示
        api_messages = [{"role": "system", "content": system_prompt or self.system_prompt}]
        for msg in messages:
            api_messages.append({"role": msg["role"], "content": msg["content"]})

        payload = {
            "model": self.model,
            "messages": api_messages,
            "temperature": 0.7,
            "max_tokens": 4000  # 增加 token 上限，支持更长的回答
        }

        print(f"[AI 服务] 请求 payload 大小：{len(str(payload))} 字符")

        # 增加超时时间到 180 秒，应对长文本生成
        async with httpx.AsyncClient(timeout=180.0, trust_env=False) as client:
            try:
                print(f"[AI 服务] 发送请求到：{self.base_url}/chat/completions")
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                print(f"[AI 服务] 响应状态码：{response.status_code}")

                if response.status_code != 200:
                    print(f"[AI 服务] 错误响应：{response.text[:500]}")
                    raise Exception(f"API 返回错误：{response.text}")

                data = response.json()
                print(f"[AI 服务] 响应数据：{str(data)[:200]}...")

                # 检查是否被截断
                finish_reason = data["choices"][0].get("finish_reason", "")
                content = data["choices"][0]["message"]["content"]

                if finish_reason == "length":
                    print("[警告] 回答被截断，已达到 max_tokens 上限")

                return content
            except httpx.TimeoutException as e:
                print(f"[AI 服务] 请求超时：{e}")
                raise Exception("AI 服务请求超时")
            except httpx.ConnectError as e:
                print(f"[AI 服务] 连接失败：{e}")
                raise Exception("无法连接到 AI 服务")
            except Exception as e:
                print(f"[AI 服务] 调用失败：{e}")
                raise

    def _extract_sources(self, response: str) -> Optional[List[str]]:
        """从回复中提取参考来源"""
        sources = []
        if "规范" in response or "标准" in response:
            sources.append("《灌溉与排水工程设计规范》GB 50288")
            sources.append("《节水灌溉工程技术规范》GB/T 50363")
        if "供水" in response:
            sources.append("《室外给水设计规范》GB 50013")
            sources.append("《生活饮用水卫生标准》GB 5749")
        if "水库" in response or "大坝" in response:
            sources.append("《水利水电工程等级划分及洪水标准》SL 252")
        return sources if sources else None

    def _generate_simple_response(self, user_message: str) -> str:
        """生成简单回复（基于规则）"""
        message_lower = user_message.lower()

        # 灌溉相关
        if any(keyword in message_lower for keyword in ["灌溉", "农田", "浇水", "喷灌", "滴灌"]):
            return """根据您的需求，我为您设计一个小型农田灌溉方案：

**1. 工程概况**
   - 灌溉面积：根据您提供的具体面积确定
   - 水源类型：地表水/地下水
   - 灌溉方式：滴灌/喷灌/渠道灌溉

**2. 主要设施**
   - 取水设施：泵站或引水渠
   - 输水管网：主管 + 支管布局
   - 灌溉设备：根据作物类型选择
   - 控制系统：自动化控制装置

**3. 技术参数**
   - 设计流量：根据灌溉面积和作物需水量计算
   - 管径选择：确保水压和流量满足要求
   - 灌溉制度：灌溉周期和定额
   - 节水措施：采用高效节水灌溉技术

**4. 投资估算**
   - 工程总投资：根据规模和设备选型确定
   - 运行成本：电费、维护费等

请提供更多具体信息（如灌溉面积、预算、作物类型、地形条件），我可以为您生成更详细的方案。"""

        # 供水相关
        elif any(keyword in message_lower for keyword in ["供水", "饮水", "自来水", "水厂"]):
            return """为您设计供水工程方案：

**1. 水源选择**
   - 地表水源：河流、水库、湖泊
   - 地下水源：深井、浅井
   - 水质检测：符合 GB 5749 生活饮用水标准

**2. 供水系统组成**
   - 取水构筑物：取水口、取水泵站
   - 净水处理设施：混凝、沉淀、过滤、消毒
   - 输配水管网：输水管、配水管网
   - 调蓄设施：清水池、水塔

**3. 设计标准**
   - 供水规模：根据服务人口和用水定额确定
   - 水质标准：符合国家饮用水卫生标准
   - 供水保证率：≥95%
   - 管网压力：满足最不利点用水要求

**4. 主要设备**
   - 水泵：根据扬程和流量选型
   - 净水设备：一体化净水装置
   - 消毒设备：加氯消毒或紫外线消毒
   - 监控系统：水质在线监测

请告诉我供水人口、用水量、水源条件等信息，以便优化方案。"""

        # 水库相关
        elif any(keyword in message_lower for keyword in ["水库", "大坝", "蓄水"]):
            return """小型水库设计要点：

**1. 坝址选择**
   - 地形条件：峡谷或河道狭窄处
   - 地质条件：基础稳定，无不良地质
   - 库容条件：有足够的库容
   - 淹没损失：尽量减少淹没

**2. 坝型选择**
   - 土石坝：适用于地基条件较差的地区
   - 混凝土坝：适用于地基条件好的峡谷
   - 根据地形、地质、材料等综合确定

**3. 主要建筑物**
   - 挡水建筑物：大坝
   - 泄水建筑物：溢洪道、放水设施
   - 输水建筑物：输水隧洞或管道
   - 管理设施：管理房、监测设施

**4. 设计标准**
   - 工程等级：根据规模确定
   - 防洪标准：符合《水利水电工程等级划分及洪水标准》
   - 结构安全：满足稳定和强度要求

**5. 安全监测**
   - 变形监测：坝体位移、沉降
   - 渗流监测：渗流量、渗透压力
   - 应力应变监测：坝体应力

请提供库容、坝高、地质条件等信息，我可以提供更具体的设计建议。"""

        # 排水相关
        elif any(keyword in message_lower for keyword in ["排水", "排涝", "雨水"]):
            return """排水工程设计方案：

**1. 排水系统类型**
   - 雨水排水系统：收集和排放雨水
   - 污水排水系统：收集和处理生活污水
   - 合流制或分流制：根据实际情况选择

**2. 设计参数**
   - 设计降雨强度：根据当地暴雨资料确定
   - 设计重现期：一般为 2-5 年
   - 径流系数：根据地面类型确定
   - 管道坡度：保证自流排水

**3. 主要设施**
   - 雨水口：收集地面雨水
   - 排水管道：输送雨污水
   - 检查井：便于维护管理
   - 排水泵站：地势低洼地区设置

**4. 排水标准**
   - 城市排水：符合《室外排水设计规范》
   - 农田排涝：满足作物生长要求
   - 排水能力：及时排除积水

请提供排水面积、地形条件、降雨资料等信息。"""

        # 水质相关
        elif any(keyword in message_lower for keyword in ["水质", "标准", "检测", "污染"]):
            return """水质标准和检测要点：

**1. 生活饮用水水质标准（GB 5749）**
   - 感官指标：色度≤15 度、浊度≤1NTU、无异味
   - 化学指标：pH 值 6.5-8.5、总硬度≤450mg/L
   - 微生物指标：细菌总数≤100CFU/mL、大肠菌群不得检出
   - 毒理指标：重金属、有机物等符合标准

**2. 农田灌溉水质标准**
   - pH 值：5.5-8.5
   - 悬浮物：≤100mg/L
   - 化学需氧量：≤200mg/L
   - 生化需氧量：≤100mg/L

**3. 水质检测项目**
   - 常规检测：pH、浊度、色度、臭味
   - 化学检测：氨氮、硝酸盐、重金属
   - 微生物检测：细菌总数、大肠菌群
   - 特殊检测：农药残留、有机污染物

**4. 水质改善措施**
   - 源头控制：保护水源地
   - 净化处理：混凝、过滤、消毒
   - 管网维护：防止二次污染
   - 定期监测：确保水质安全

如需了解具体水质指标或处理方法，请告诉我详细情况。"""

        # 规范相关
        elif any(keyword in message_lower for keyword in ["规范", "标准", "设计规范"]):
            return """水利工程主要规范标准：

**1. 综合规范**
   - 《水利水电工程等级划分及洪水标准》SL 252
   - 《水利水电工程设计洪水计算规范》SL 44
   - 《水利工程建设项目管理规定》

**2. 灌溉排水**
   - 《灌溉与排水工程设计规范》GB 50288
   - 《节水灌溉工程技术规范》GB/T 50363
   - 《农田排水工程技术规范》SL 4

**3. 供水工程**
   - 《室外给水设计规范》GB 50013
   - 《村镇供水工程技术规范》SL 310
   - 《生活饮用水卫生标准》GB 5749

**4. 水库大坝**
   - 《碾压式土石坝设计规范》SL 274
   - 《混凝土重力坝设计规范》SL 319
   - 《水库大坝安全评价导则》SL 258

**5. 水土保持**
   - 《水土保持工程设计规范》GB 51018
   - 《水土保持综合治理技术规范》GB/T 16453

请告诉我您需要了解哪方面的具体规范要求。"""

        # 预算相关
        elif any(keyword in message_lower for keyword in ["预算", "造价", "投资", "费用", "价格"]):
            return """水利工程投资估算参考：

**1. 小型农田灌溉工程**
   - 滴灌系统：2000-3000 元/亩
   - 喷灌系统：1500-2500 元/亩
   - 渠道灌溉：800-1500 元/亩
   - 包括：管网、设备、安装、调试

**2. 村镇供水工程**
   - 水源工程：根据水源类型，5-20 万元
   - 净水设施：10-50 万元（根据规模）
   - 管网工程：100-200 元/米
   - 总投资：一般 50-200 万元（500-2000 人规模）

**3. 小型水库**
   - 土石坝：500-1000 元/立方米（坝体）
   - 混凝土坝：1500-3000 元/立方米
   - 溢洪道：根据规模，50-200 万元
   - 总投资：根据库容和坝高，一般 500-5000 万元

**4. 排水工程**
   - 雨水管道：200-400 元/米
   - 污水管道：300-500 元/米
   - 排水泵站：根据规模，50-300 万元

**5. 影响因素**
   - 地区差异：不同地区材料和人工成本不同
   - 地形条件：地形复杂增加施工难度
   - 设备选型：进口设备价格较高
   - 施工条件：交通、水电等配套条件

以上为参考价格，实际投资需根据具体情况详细计算。请提供工程规模、地区等信息，我可以提供更准确的估算。"""

        # 默认回复
        else:
            return f"""您好！我是智慧水利助手，专注于水利工程方案设计和技术咨询。

**我可以帮您：**

1. **工程设计**
   - 农田灌溉工程（滴灌、喷灌、渠道灌溉）
   - 供水工程（村镇供水、农村饮水安全）
   - 水库工程（小型水库、塘坝）
   - 排水工程（农田排涝、雨水排水）

2. **技术咨询**
   - 水利规范标准解读
   - 工程技术参数确定
   - 设备选型建议
   - 投资估算参考

3. **方案优化**
   - 现有方案评估
   - 技术方案比选
   - 节水措施建议
   - 安全隐患分析

**请详细描述您的需求，包括：**
- 工程类型和规模
- 地理位置和条件
- 预算范围
- 特殊要求

我将为您提供专业的水利解决方案！

您刚才提到："{user_message}"

请问您具体想了解哪方面的内容？"""

    def _get_relevant_sources(self, user_message: str) -> Optional[List[str]]:
        """获取相关知识来源"""
        message_lower = user_message.lower()
        sources = []

        if "灌溉" in message_lower:
            sources.append("《灌溉与排水工程设计规范》GB 50288")
            sources.append("《节水灌溉工程技术规范》GB/T 50363")

        if "供水" in message_lower:
            sources.append("《室外给水设计规范》GB 50013")
            sources.append("《生活饮用水卫生标准》GB 5749")

        if "水库" in message_lower or "大坝" in message_lower:
            sources.append("《水利水电工程等级划分及洪水标准》SL 252")
            sources.append("《碾压式土石坝设计规范》SL 274")

        if "水质" in message_lower:
            sources.append("《生活饮用水卫生标准》GB 5749")
            sources.append("《农田灌溉水质标准》GB 5084")

        return sources if sources else None

    def add_knowledge_to_vector_store(self, texts: List[str], metadatas: List[dict] = None):
        """添加知识到知识库（简化版）"""
        # 简化版不需要向量化，直接存储到数据库即可
        return True
