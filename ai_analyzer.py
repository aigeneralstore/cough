"""
AI 分析模块
使用 Claude AI 分析咳嗽音频并提供医疗建议
"""
import os
from anthropic import Anthropic


class CoughAnalyzer:
    """使用 Claude AI 分析咳嗽的类"""

    def __init__(self, api_key: str = None):
        """
        初始化分析器

        Args:
            api_key: Anthropic API 密钥
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("未提供 Anthropic API 密钥")

        self.client = Anthropic(api_key=self.api_key)

    def analyze_cough(self, audio_description: str) -> dict:
        """
        分析咳嗽音频描述并提供诊断建议

        Args:
            audio_description: 用户对咳嗽的描述

        Returns:
            包含分析结果的字典
        """

        # 构建提示词
        prompt = f"""你是一位经验丰富的儿科医生，专门研究呼吸系统疾病。请基于以下儿童咳嗽的描述，提供专业的初步分析。

咳嗽描述：{audio_description}

请按照以下格式提供分析（使用中文）：

1. **可能的病因分析**：
   - 列出2-4种最可能的病因（如：病毒性上呼吸道感染、支气管炎、肺炎、喉炎、过敏性咳嗽等）
   - 每种病因给出可能性百分比
   - 说明判断依据

2. **严重程度评估**：
   - 评级：轻度/中度/重度
   - 详细说明严重程度的判断依据

3. **症状特征**：
   - 描述咳嗽的主要特征（干咳/湿咳、频率、音调等）
   - 可能伴随的其他症状

4. **就医建议**：
   - 是否需要立即就医（是/否/观察）
   - 如果需要就医，说明紧急程度
   - 推荐就医的科室

5. **家庭护理建议**：
   - 提供3-5条具体的家庭护理措施
   - 需要观察的症状变化

6. **预警信号**：
   - 列出需要立即就医的危险信号

请提供专业、客观、谨慎的分析。重要提醒：这只是初步分析，不能替代正式的医疗诊断。"""

        try:
            # 调用 Claude API
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2000,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            # 提取响应内容
            analysis_text = response.content[0].text

            # 解析响应并结构化
            result = {
                "success": True,
                "analysis": analysis_text,
                "raw_response": analysis_text,
                "disclaimer": "⚠️ 重要声明：本分析仅供参考，不构成医疗诊断或治疗建议。如有疑虑，请务必咨询专业医生。"
            }

            return result

        except Exception as e:
            return {
                "success": False,
                "error": f"AI 分析失败: {str(e)}",
                "analysis": None
            }

    def analyze_cough_with_details(self, audio_info: dict, user_description: str = "") -> dict:
        """
        综合分析咳嗽（包含音频信息和用户描述）

        Args:
            audio_info: 音频文件信息
            user_description: 用户提供的额外描述

        Returns:
            分析结果
        """
        # 构建完整的描述
        description_parts = []

        if user_description:
            description_parts.append(f"用户描述：{user_description}")

        if audio_info:
            duration = audio_info.get('duration', 'N/A')
            description_parts.append(f"音频时长：{duration}秒")

        if not description_parts:
            description_parts.append("儿童咳嗽音频分析")

        full_description = "\n".join(description_parts)

        return self.analyze_cough(full_description)

    def get_quick_advice(self, symptoms: list) -> dict:
        """
        基于症状列表快速提供建议

        Args:
            symptoms: 症状列表，如 ["持续咳嗽", "发热", "呼吸困难"]

        Returns:
            快速建议
        """
        symptoms_text = "、".join(symptoms)

        prompt = f"""儿童出现以下症状：{symptoms_text}

请简要回答（3-5句话）：
1. 这些症状提示什么问题？
2. 是否需要立即就医？
3. 最重要的注意事项是什么？"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                temperature=0.7,
                messages=[{"role": "user", "content": prompt}]
            )

            return {
                "success": True,
                "advice": response.content[0].text
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
