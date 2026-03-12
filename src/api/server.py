"""
Web API Server - FastAPI 接口

提供 HTTP API 服务，便于将反向提示工程功能集成到其他系统。
"""

import os
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# 添加 src 目录到路径
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter


# ========== 请求/响应模型 ==========

class InvertRequest(BaseModel):
    """反向推断请求"""
    output: str = Field(..., description="LLM 的输出内容")
    model: Optional[str] = Field(default="gpt-4", description="使用的模型名称")
    provider: Optional[str] = Field(default="openai", description="LLM 提供商")
    confidence_score: Optional[bool] = Field(default=False, description="是否返回置信度")
    use_cache: Optional[bool] = Field(default=True, description="是否使用缓存")


class InvertResponse(BaseModel):
    """反向推断响应"""
    prompt: str = Field(..., description="推断出的 prompt")
    method: str = Field(..., description="使用的推理方法 (rule_based 或 llm_assisted)")
    confidence: Optional[float] = Field(default=None, description="置信度分数")
    details: Dict[str, Any] = Field(default_factory=dict, description="额外信息")


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str = Field(..., description="错误信息")


# ========== FastAPI 应用 ==========

app = FastAPI(
    title="Reverse Prompt Engineer API",
    description="给定 LLM 的输出，自动推测最可能的 prompt",
    version="1.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源，生产环境应限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", summary="API 根路径")
async def root():
    """返回 API 基本信息"""
    return {
        "name": "Reverse Prompt Engineer API",
        "version": "1.0.0",
        "description": "给定 LLM 的输出，自动推测最可能的 prompt"
    }


@app.get("/health", summary="健康检查")
async def health_check():
    """返回服务健康状态"""
    return {"status": "healthy"}


@app.post(
    "/api/invert",
    summary="反向推断单个输出",
    response_model=InvertResponse,
    responses={
        400: {"model": ErrorResponse, "description": "请求参数错误"},
        500: {"model": ErrorResponse, "description": "服务器内部错误"}
    }
)
async def invert_prompt(request: InvertRequest = Body(...)):
    """
    给定 LLM 的输出，自动推测最可能的 prompt

    - **output**: LLM 的输出内容（必填）
    - **model**: 使用的模型名称（默认 gpt-4）
    - **provider**: LLM 提供商（默认 openai）
    - **confidence_score**: 是否返回置信度（默认 false）
    - **use_cache**: 是否使用缓存（默认 true）
    """
    try:
        # 初始化 InversePrompter
        prompter = InversePrompter(
            model_name=request.model,
            provider=request.provider,
            use_cache=request.use_cache
        )

        # 执行推断
        result = prompter.infer(
            request.output,
            confidence_score=request.confidence_score
        )

        return InvertResponse(
            prompt=result["prompt"],
            method=result["method"],
            confidence=result.get("confidence"),
            details=result.get("details", {})
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post(
    "/api/invert/batch",
    summary="批量反向推断",
    response_model=Dict[str, Any]
)
async def invert_prompt_batch(
    requests: list[InvertRequest] = Body(..., description="请求列表"),
    output_dir: Optional[str] = None
):
    """
    批量处理多个输出

    - **requests**: 请求列表（每个包含 output 字段）
    - **output_dir**: 可选，指定输出目录保存结果为 JSON 文件
    """
    try:
        results = []

        for i, request in enumerate(requests):
            prompter = InversePrompter(
                model_name=request.model,
                provider=request.provider,
                use_cache=False  # 批处理禁用缓存
            )

            result = prompter.infer(
                request.output,
                confidence_score=request.confidence_score
            )

            item = {
                "index": i,
                "output": request.output,
                "prompt": result["prompt"],
                "method": result["method"]
            }

            if request.confidence_score:
                item["confidence"] = result.get("confidence")

            item["details"] = result.get("details", {})
            results.append(item)

        # 如果指定了输出目录，保存为文件
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            import json
            for item in results:
                idx = item["index"]
                output_file = os.path.join(output_dir, f"result_{idx}.json")
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(item, f, indent=2, ensure_ascii=False)

        return {
            "total": len(results),
            "results": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(
    "/api/providers",
    summary="获取支持的 LLM 提供商列表"
)
async def list_providers():
    """返回支持的 LLM 提供商"""
    return {
        "providers": [
            {"name": "openai", "description": "OpenAI GPT-4 系列模型"},
            {"name": "anthropic", "description": "Anthropic Claude 系列模型"},
            {"name": "local", "description": "本地/模拟模型（无 API 调用）"}
        ]
    }


@app.get(
    "/api/info",
    summary="获取服务信息"
)
async def get_info():
    """返回服务器和可用模型的信息"""
    return {
        "server_version": "1.0.0",
        "supported_providers": ["openai", "anthropic", "local"],
        "default_model": "gpt-4"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.server:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
