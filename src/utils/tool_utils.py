import asyncio
from typing import Callable, Awaitable


def handlerChunk(is_thinking, chunk):
    if is_thinking is None:
        is_thinking = False  # 初始为非思考状态

    # 2. 根据 chunk 内容和思考状态判断类型
    state = "generating"  # 默认是生成正文
    # 处理模型思考的分隔符 ``
    if '<think>' in chunk:
        is_thinking = True
        if chunk.strip() == '<think>':
            return None, is_thinking  # 跳过纯分隔符chunk
        state = "thinking"
    elif '</think>' in chunk:
        is_thinking = False
        if chunk.strip() == '</think>':
            return None, is_thinking  # 跳过纯分隔符chunk
        state = "generating"
    elif is_thinking:
        # 处于思考状态时，后续chunk均为思考内容
        state = "thinking"
    return state, is_thinking


def is_rate_limit_error(error: Exception) -> bool:
    message = str(error).lower()
    return "429" in message or "rate limit" in message or "too many requests" in message


def is_transient_network_error(error: Exception) -> bool:
    message = str(error).lower()
    return (
        "remoteprotocolerror" in message
        or "incomplete chunked read" in message
        or "peer closed connection" in message
        or "connection reset" in message
    )


async def run_with_retry(
    func: Callable[[], Awaitable],
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 10.0,
):
    for attempt in range(max_retries):
        try:
            return await func()
        except Exception as exc:
            if attempt >= max_retries - 1 or not (is_rate_limit_error(exc) or is_transient_network_error(exc)):
                raise
            delay = min(max_delay, base_delay * (2 ** attempt))
            await asyncio.sleep(delay)


async def stream_with_retry(
    stream_factory: Callable[[], Awaitable],
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 10.0,
):
    for attempt in range(max_retries):
        try:
            async for chunk in stream_factory():
                yield chunk
            break
        except Exception as exc:
            if attempt >= max_retries - 1 or not (is_rate_limit_error(exc) or is_transient_network_error(exc)):
                raise
            delay = min(max_delay, base_delay * (2 ** attempt))
            await asyncio.sleep(delay)
