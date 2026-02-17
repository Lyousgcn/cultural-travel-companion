import dashscope
from dashscope import Generation
from app.core.config import settings
from typing import List, Dict, Any, Generator

class LLMService:
    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY
        dashscope.api_key = self.api_key

    def generate_response(
        self, 
        query: str, 
        context: str, 
        history: List[Dict[str, str]] = None,
        model: str = "qwen-max",
        temperature: float = 0.7,
        top_p: float = 0.8,
        max_tokens: int = 1500
    ) -> Generator[str, None, None]:
        if history is None:
            history = []

        # System prompt for RAG
        system_prompt = (
            "你是一个专业的文旅智能助手。请基于以下提供的参考内容回答用户的问题。\n"
            "要求：\n"
            "1. 如果参考内容中包含答案，请简洁明了地回答。\n"
            "2. 如果参考内容中没有相关信息，请礼貌地告知用户你不知道，不要胡编乱造。\n"
            "3. 回答语气要亲切、专业。\n"
            f"参考内容：\n{context}"
        )

        messages = [{"role": "system", "content": system_prompt}]
        
        # Add history
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})
            
        # Add current query
        messages.append({"role": "user", "content": query})

        responses = Generation.call(
            model=model,
            messages=messages,
            result_format='message',
            stream=True,
            incremental_output=True,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens
        )

        for response in responses:
            if response.status_code == 200:
                yield response.output.choices[0]['message']['content']
            else:
                yield f"Error: {response.message}"
