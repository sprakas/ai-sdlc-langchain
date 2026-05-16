from typing import Callable


def run_chain(
    chain, inputs: dict, stream_callback: Callable[[str], None] | None = None
) -> str:
    """Invoke a LangChain chain, optionally streaming tokens via *stream_callback*."""
    if stream_callback:
        result = ""
        for chunk in chain.stream(inputs):
            token = str(chunk.content) if hasattr(chunk, "content") else str(chunk)
            if token:
                result += token
                stream_callback(token)
        return result
    response = chain.invoke(inputs)
    return str(response.content)
