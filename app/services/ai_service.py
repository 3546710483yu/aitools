# AI 调用服务

import json
import time
from typing import Optional, Dict, Any, List
import httpx
import hashlib
from urllib.parse import quote_plus
from loguru import logger
import asyncio

from app.config import settings


class AIService:
    """
    AI 服务统一接口
    支持多种 AI 提供者：通义千问（DashScope）、ChatGLM、OpenAI、DeepSeek
    """
    
    def __init__(self):
        self.timeout = settings.AI_TIMEOUT
        self.temperature = settings.AI_TEMPERATURE
        self.max_tokens = settings.AI_MAX_TOKENS

        logger.info(f"[DEBUG] AIService __init__")

    @property
    def provider(self):
        """动态获取当前 AI 提供者"""
        return settings.AI_PROVIDER
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> str:
        """
        统一的对话接口
        
        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}, ...]
            temperature: 生成温度（可选）
            max_tokens: 最大生成长度（可选）
            stream: 是否流式输出
            
        Returns:
            AI 生成的响应文本
        """
        temperature = temperature or self.temperature
        max_tokens = max_tokens or self.max_tokens
        
        try:
            if self.provider == "dashscope":
                return await self._chat_dashscope(messages, temperature, max_tokens)
            elif self.provider == "chatglm":
                return await self._chat_chatglm(messages, temperature, max_tokens)
            elif self.provider == "openai":
                return await self._chat_openai(messages, temperature, max_tokens)
            elif self.provider == "deepseek":
                return await self._chat_deepseek(messages, temperature, max_tokens)
            else:
                raise ValueError(f"Unsupported AI provider: {self.provider}. Available: dashscope, chatglm, openai, deepseek")
        
        except Exception as e:
            logger.error(f"AI chat error: {e}", exc_info=True)
            raise
    
    async def _chat_dashscope(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> str:
        """
        调用阿里云通义千问 API
        """
        try:
            import dashscope
            from dashscope import Generation
        except ImportError:
            raise ImportError("请安装 dashscope: pip install dashscope")
        
        if not settings.DASHSCOPE_API_KEY:
            raise ValueError("DASHSCOPE_API_KEY not configured")
        
        dashscope.api_key = settings.DASHSCOPE_API_KEY
        
        logger.info(f"Calling DashScope API with model: {settings.DASHSCOPE_MODEL}")
        
        response = Generation.call(
            model=settings.DASHSCOPE_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            result_format='message',
        )
        
        if response.status_code == 200:
            content = response.output.choices[0].message.content
            logger.info(f"DashScope response length: {len(content)} chars")
            return content
        else:
            logger.error(f"DashScope API error: {response}")
            raise ValueError(f"DashScope API error: {response.message}")
    
    async def _chat_chatglm(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> str:
        """
        调用智谱 ChatGLM API
        """
        if not settings.CHATGLM_API_KEY:
            raise ValueError("CHATGLM_API_KEY not configured")
        
        # ChatGLM 使用与 OpenAI 兼容的接口
        try:
            from openai import AsyncOpenAI
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")
        
        # 智谱AI的API地址
        client = AsyncOpenAI(
            api_key=settings.CHATGLM_API_KEY,
            base_url="https://open.bigmodel.cn/api/paas/v4"
        )
        
        logger.info(f"Calling ChatGLM API with model: {settings.CHATGLM_MODEL}")
        
        start_time = time.time()
        
        try:
            response = await client.chat.completions.create(
                model=settings.CHATGLM_MODEL,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            elapsed_time = time.time() - start_time
            content = response.choices[0].message.content
            
            logger.info(f"ChatGLM API response received in {elapsed_time:.2f}s")
            logger.info(f"ChatGLM response length: {len(content)} chars")
            return content
        
        except Exception as e:
            logger.error(f"ChatGLM API error: {e}")
            raise
    
    async def _chat_openai(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> str:
        """
        调用 OpenAI API（或兼容接口）
        """
        try:
            from openai import AsyncOpenAI
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")
        
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not configured")
        
        client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        
        logger.info(f"Calling OpenAI API with model: {settings.OPENAI_MODEL}")
        
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        content = response.choices[0].message.content
        logger.info(f"OpenAI response length: {len(content)} chars")
        return content
    
    async def _chat_deepseek(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> str:
        """
        调用 DeepSeek API（兼容 OpenAI 格式）
        """
        try:
            from openai import AsyncOpenAI
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")
        
        if not settings.DEEPSEEK_API_KEY:
            raise ValueError("DEEPSEEK_API_KEY not configured")
        
        start_time = time.time()
        
        # DeepSeek API 兼容 OpenAI 格式
        client = AsyncOpenAI(
            api_key=settings.DEEPSEEK_API_KEY,
            base_url=settings.DEEPSEEK_BASE_URL + "/v1"
        )
        
        logger.info(f"Calling DeepSeek API with model: {settings.DEEPSEEK_MODEL}")

        try:
            response = await client.chat.completions.create(
                model=settings.DEEPSEEK_MODEL,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except Exception as api_error:
            logger.error(f"DeepSeek API call failed: {api_error}", exc_info=True)
            raise ValueError(f"DeepSeek API call failed: {str(api_error)}")

        # Log the full response for debugging
        logger.debug(f"DeepSeek full response: {response}")
        logger.debug(f"DeepSeek response choices: {response.choices}")
        logger.debug(f"DeepSeek response usage: {getattr(response, 'usage', None)}")

        content = response.choices[0].message.content
        elapsed_time = time.time() - start_time

        logger.info(f"DeepSeek API response received in {elapsed_time:.2f}s")
        logger.info(f"DeepSeek response length: {len(content)} chars")
        logger.info(f"DeepSeek response content: {repr(content)}")

        # Check if the response indicates an error
        if not content or not content.strip():
            logger.error("DeepSeek API returned empty response")
            raise ValueError("AI 服务返回空响应")

        content_lower = content.strip().lower()
        if content_lower in ["error", "错误", "failed", "失败", "invalid", "unauthorized", "forbidden"]:
            logger.error(f"DeepSeek API 返回错误响应 - 内容: {repr(content)}")
            logger.error(f"DeepSeek API 可能的问题: 1) API密钥无效/过期 2) 请求参数错误 3) 账户余额不足 4) 服务暂时不可用")
            raise ValueError(f"AI 服务返回错误: {content.strip()}")

        return content
    
    async def generate_image(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        style: Optional[str] = None,
        aspect_ratio: Optional[str] = None,
        resolution: Optional[str] = None,
        num_images: int = 1,
        model: Optional[str] = None,
    ) -> List[str]:
        """
        统一的图片生成接口
        """
        if model and model.startswith("stable-"):
            # 如果指定了Stability AI模型，直接使用Stability AI
            return await self._generate_image_stability_ai(prompt, negative_prompt, style, aspect_ratio, resolution, num_images, model)
        elif self.provider == "openai":
            return await self._generate_image_openai(prompt, resolution, num_images, model)
        else:
            # 默认使用Stability AI进行图像生成
            return await self._generate_image_stability_ai(prompt, negative_prompt, style, aspect_ratio, resolution, num_images, model)

    async def _generate_image_openai(
        self, prompt: str, resolution: str, num_images: int, model: Optional[str]
    ) -> List[str]:
        """
        调用 OpenAI (DALL-E) 进行图片生成
        """
        try:
            from openai import AsyncOpenAI
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")

        if not settings.DALLE_API_KEY:
            if not settings.OPENAI_API_KEY:
                raise ValueError("DALLE_API_KEY or OPENAI_API_KEY not configured for image generation")
            api_key_to_use = settings.OPENAI_API_KEY
        else:
            api_key_to_use = settings.DALLE_API_KEY

        client = AsyncOpenAI(
            api_key=api_key_to_use,
            base_url=settings.OPENAI_BASE_URL # DALL-E 接口通常与OpenAI主接口一致
        )

        dalle_model = model or settings.DALLE_MODEL
        logger.info(f"Calling OpenAI DALL-E API for image generation with model: {dalle_model}")

        try:
            response = await client.images.generate(
                model=dalle_model,
                prompt=prompt,
                n=num_images,
                size=resolution, # 例如 "1024x1024"
            )
            image_urls = [img.url for img in response.data]
            logger.info(f"OpenAI DALL-E generated {len(image_urls)} image(s).")
            return image_urls
        except Exception as e:
            logger.error(f"OpenAI DALL-E API error: {e}")
            raise

    async def _generate_image_stability_ai(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        style: Optional[str] = None,
        aspect_ratio: Optional[str] = None,
        resolution: Optional[str] = None,
        num_images: int = 1,
        model: Optional[str] = None,
    ) -> List[str]:
        """
        调用 Stability AI 进行图片生成
        """
        if not settings.STABILITY_AI_API_KEY:
            raise ValueError("STABILITY_AI_API_KEY not configured")

        import asyncio
        import json
        from urllib.request import Request, urlopen
        from urllib.error import URLError, HTTPError

        # 解析分辨率
        width, height = 1024, 1024  # 默认分辨率
        if resolution:
            try:
                w, h = resolution.lower().replace("x", " ").split()
                width, height = int(w), int(h)
            except (ValueError, AttributeError):
                logger.warning(f"Invalid resolution format: {resolution}, using default 1024x1024")

        # 构建API请求
        url = f"https://api.stability.ai/v2beta/stable-image/generate/{settings.STABILITY_AI_MODEL}"

        headers = {
            "Authorization": f"Bearer {settings.STABILITY_AI_API_KEY}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        # 构建请求数据
        data = {
            "prompt": prompt,
            "output_format": "webp",
            "width": width,
            "height": height,
        }

        # 添加可选参数
        if negative_prompt:
            data["negative_prompt"] = negative_prompt

        if style:
            data["style_preset"] = style

        # Stability AI API 支持生成多张图片，但需要多次调用
        image_urls = []

        for i in range(num_images):
            try:
                logger.info(f"Calling Stability AI API for image generation (attempt {i+1}/{num_images})")

                # 将数据转换为JSON字符串
                json_data = json.dumps(data).encode('utf-8')

                # 创建请求
                req = Request(url, data=json_data, headers=headers, method='POST')

                # 发送请求（使用线程池执行器来避免阻塞）
                loop = asyncio.get_event_loop()
                response_data = await loop.run_in_executor(None, lambda: urlopen(req, timeout=self.timeout))

                # 读取响应
                response_content = response_data.read().decode('utf-8')
                result = json.loads(response_content)

                if "artifacts" in result and result["artifacts"]:
                    # Stability AI 返回base64编码的图片
                    import base64

                    artifact = result["artifacts"][0]
                    image_data = base64.b64decode(artifact["base64"])

                    # 这里简化处理，实际应该上传到云存储或本地存储
                    # 暂时返回一个占位符URL
                    image_url = f"data:image/webp;base64,{artifact['base64']}"
                    image_urls.append(image_url)
                    logger.info(f"Stability AI generated image {i+1}")
                else:
                    logger.error(f"Stability AI API returned no artifacts: {result}")
                    raise ValueError("Stability AI API returned no image data")

            except HTTPError as e:
                error_text = e.read().decode('utf-8') if e.fp else str(e)
                logger.error(f"Stability AI API HTTP error ({e.code}): {error_text}")
                raise ValueError(f"Stability AI API error: {e.code} - {error_text}")
            except URLError as e:
                logger.error(f"Stability AI API URL error: {e}")
                raise ValueError(f"Stability AI API connection error: {e}")
            except Exception as e:
                logger.error(f"Stability AI API call failed for image {i+1}: {e}")
                raise

        logger.info(f"Stability AI generated {len(image_urls)} image(s)")
        return image_urls

    async def generate_video(
        self,
        prompt: str,
        style: Optional[str] = None,
        duration_seconds: Optional[int] = None,
        frame_rate: Optional[int] = None,
        model: Optional[str] = None,
    ) -> str:
        """
        统一的视频生成接口
        """
        if self.provider == "pollinations" : # Pollinations.AI 图像生成（作为视频预览）
            return await self._generate_video_pollinations(prompt, style, duration_seconds, frame_rate, model)
        else:
            raise NotImplementedError(f"Video generation not supported for provider: {self.provider}")

    async def _generate_video_pollinations(
        self, prompt: str, style: Optional[str], duration_seconds: Optional[int], frame_rate: Optional[int], model: Optional[str]
    ) -> str:
        """
        使用 Pollinations.AI 生成视频预览图像（作为视频生成的替代）
        Pollinations.AI 主要支持图像生成，这里生成一个代表性的预览图像
        """
        # 使用 httpx 进行 HTTP 请求（仅在需要时导入）
        try:
            import httpx  # noqa: F401
        except ImportError:
            raise ImportError("请先安装 httpx: pip install httpx")

        try:
            # 更智能的提示词构建器
            def _compose_video_prompt(user_prompt: str, style: Optional[str], duration: Optional[int], fps: Optional[int]) -> str:
                """Compose a concise, information-dense prompt for Pollinations.

                - 保留用户原始提示词的核心（前120字符和最后30字符以保留结尾重点）
                - 添加简洁的风格、帧率、时长和镜头提示词
                - 避免重复和过度修饰以降低 URL 长度
                """
                up = user_prompt.strip()
                if len(up) > 150:
                    concise = up[:120].rstrip() + " ... " + up[-30:]
                else:
                    concise = up

                parts = [concise]
                # 简短风格标注
                if style:
                    parts.append(f"{style} style")

                # 时间与帧率简写
                if duration:
                    parts.append(f"{duration}s")
                if fps:
                    parts.append(f"{fps}fps")

                # 通用电影级关键词（短语形式以节省字符）
                parts.append("cinematic")
                parts.append("high detail")
                parts.append("film grain")
                # 将所有部分用逗号分隔，避免重复空格
                composed = ", ".join(dict.fromkeys([p for p in parts if p]))
                return composed

            video_prompt = _compose_video_prompt(prompt, style, duration_seconds, frame_rate)

            # URL 编码提示词（使用 quote_plus 以替换空格为 +，通常更短）
            encoded_prompt = quote_plus(video_prompt)

            # 构建 Pollinations.AI 图像生成 URL
            image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

            # 可选：添加更多参数（短键以节省长度）
            params = []
            if model:
                params.append(f"m={quote_plus(model)}")
            if duration_seconds:
                params.append(f"s={duration_seconds}")

            if params:
                image_url += "?" + "&".join(params)

            logger.info(f"使用 Pollinations.AI 生成视频预览图像，提示词（简化）: {video_prompt}")
            logger.debug(f"原始提示词长度: {len(prompt)} 字符, 简化后长度: {len(video_prompt)} 字符")
            logger.info(f"图像生成 URL: {image_url}")

            # 如果 URL 过长，尝试再压缩提示词：移除 film grain 等可选修饰
            if len(image_url) > 255:
                logger.warning(f"初始图像URL过长 ({len(image_url)} 字符)，尝试进一步压缩提示词")
                minimal_parts = [prompt.strip()[:120].rstrip()]
                if style:
                    minimal_parts.append(f"{style}")
                if duration_seconds:
                    minimal_parts.append(f"{duration_seconds}s")
                if frame_rate:
                    minimal_parts.append(f"{frame_rate}fps")
                minimal = ", ".join(minimal_parts)
                encoded_prompt = quote_plus(minimal)
                image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"
                if params:
                    image_url += "?" + "&".join(params)

            logger.info(f"最终图像URL长度: {len(image_url)} 字符")

            # 最后保护：若仍然超长，截断但保留尾部hash以便识别（注意：截断可能导致提示词不完整）
            if len(image_url) > 255:
                digest = hashlib.sha256(video_prompt.encode("utf-8")).hexdigest()[:8]
                logger.warning(f"图像URL仍然过长 ({len(image_url)} 字符)，将使用截断并添加摘要标识 {digest}")
                # 截断但保留摘要后缀
                max_len = 255 - (1 + len(digest))
                image_url = image_url[:max_len] + "~" + digest

            logger.info(f"视频预览图像生成成功: {image_url}")
            return image_url

        except Exception as e:
            logger.error(f"Pollinations.AI 调用失败: {str(e)}", exc_info=True)
            raise ValueError(f"Pollinations.AI 调用失败: {str(e)}")
    async def _simulate_delay(self, seconds: int):
        await asyncio.sleep(seconds)


    async def simple_chat(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        简单对话接口（单轮）

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词（可选）

        Returns:
            AI 响应
        """
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        return await self.chat(messages)
    
    async def health_check(self) -> Dict[str, Any]:
        """
        健康检查
        """
        try:
            if self.provider == "dashscope":
                return {
                    "status": "ok" if settings.DASHSCOPE_API_KEY else "not_configured",
                    "provider": "dashscope",
                    "model": settings.DASHSCOPE_MODEL
                }
            
            elif self.provider == "chatglm":
                return {
                    "status": "ok" if settings.CHATGLM_API_KEY else "not_configured",
                    "provider": "chatglm",
                    "model": settings.CHATGLM_MODEL
                }
            
            elif self.provider == "openai":
                return {
                    "status": "ok" if settings.OPENAI_API_KEY else "not_configured",
                    "provider": "openai",
                    "model": settings.OPENAI_MODEL,
                    "base_url": settings.OPENAI_BASE_URL
                }
            
            elif self.provider == "deepseek":
                return {
                    "status": "ok" if settings.DEEPSEEK_API_KEY else "not_configured",
                    "provider": "deepseek",
                    "model": settings.DEEPSEEK_MODEL,
                    "base_url": settings.DEEPSEEK_BASE_URL
                }

            elif self.provider == "pollinations":
                return {
                    "status": "ok",  # Pollinations.AI 不需要 API key
                    "provider": "pollinations",
                    "note": "Free AI generation service, no API key required"
                }

            else:
                return {
                    "status": "error",
                    "message": f"Unknown provider: {self.provider}. Available: dashscope, chatglm, openai, deepseek, pollinations"
                }
        
        except Exception as e:
            logger.error(f"AI health check failed: {e}", exc_info=True)
            return {
                "status": "error",
                "provider": self.provider,
                "error": str(e)
            }


# 全局 AI 服务实例 (将在 lifespan 中创建)
ai_service = None


def get_ai_service():
    """
    获取 AI 服务实例，如果不存在则创建
    如果配置发生变化，则更新提供者
    """
    global ai_service
    if ai_service is None:
        ai_service = AIService()
        logger.info(f"[DEBUG] ai_service created on demand with provider: {ai_service.provider}")
    else:
        # 检查配置是否发生变化，如果变化则更新
        if ai_service.provider != settings.AI_PROVIDER:
            logger.info(f"[DEBUG] AI provider changed from {ai_service.provider} to {settings.AI_PROVIDER}")
            ai_service.update_provider()
    return ai_service
