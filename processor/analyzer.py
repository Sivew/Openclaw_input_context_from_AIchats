"""
Orchestrate AI API calls to extract signals and synthesise profile documents.

Two providers supported:
  - Gemini  (recommended): 1M context → NO chunking, one call per document, fast.
  - Anthropic (fallback):  30k token/min rate limit → small chunks + retry backoff.

Each generator module defines:
  DOCUMENT_NAME: str
  FILENAME: str
  CHUNK_EXTRACTION_PROMPT: str  (placeholder: {conversations})
  SYNTHESIS_PROMPT: str         (placeholder: {signals})
"""

from __future__ import annotations

import asyncio
import io
import time
import zipfile
from typing import Callable, List

from .loader import Conversation
from .chunker import chunk_conversations

# ── Model constants ────────────────────────────────────────────────────────────
MODEL_ANTHROPIC = "claude-sonnet-4-6"
MODEL_GEMINI    = "gemini-3.1-pro-preview"

MAX_TOKENS_CHUNK     = 2048
MAX_TOKENS_SYNTHESIS = 8192

SYSTEM_PROMPT = (
    "You are an expert behavioural analyst and psychologist. "
    "You build detailed, evidence-based profiles of people from their "
    "AI conversation history. Be specific, cite evidence, and make every "
    "insight immediately actionable for an AI personal assistant."
)

# ── Anthropic rate-limit settings ──────────────────────────────────────────────
# Free / Tier-1: 30 000 input tokens/min.
# 7k-token chunks + 2k prompt overhead ≈ 9k tokens/call → sleep 22 s → ~21k tpm
ANTHROPIC_CHUNK_CHARS  = 28_000   # ≈ 7 000 tokens
ANTHROPIC_SLEEP_S      = 22       # seconds between Anthropic calls
ANTHROPIC_MAX_RETRIES  = 4

# Gemini: 1M context, generous rate limits — one call per document, small sleep
GEMINI_SLEEP_S = 4


# ── Helpers ────────────────────────────────────────────────────────────────────

def _convs_to_text(conversations: List[Conversation]) -> str:
    return "\n\n".join(conv.to_text() for conv in conversations)


# ══════════════════════════════════════════════════════════════════════════════
# GEMINI PATH
# ══════════════════════════════════════════════════════════════════════════════

def _call_gemini(api_key: str, prompt: str, max_tokens: int) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL_GEMINI,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            max_output_tokens=max_tokens,
            temperature=0.3,
        ),
    )
    return response.text


async def _generate_doc_gemini(
    api_key: str,
    generator_module,
    all_conv_text: str,
    progress: Callable[[str], None],
) -> str:
    """
    Gemini: send ALL conversations in a single extraction call,
    then a synthesis call. Two API calls total per document.
    """
    # Step 1: extract signals from the full conversation corpus
    progress(f"[{generator_module.DOCUMENT_NAME}] Extracting signals (Gemini) …")
    extraction_prompt = generator_module.CHUNK_EXTRACTION_PROMPT.format(
        conversations=all_conv_text
    )
    signals = await asyncio.to_thread(
        _call_gemini, api_key, extraction_prompt, MAX_TOKENS_CHUNK
    )
    await asyncio.sleep(GEMINI_SLEEP_S)

    # Step 2: synthesise the final document
    progress(f"[{generator_module.DOCUMENT_NAME}] Synthesising document (Gemini) …")
    synthesis_prompt = generator_module.SYNTHESIS_PROMPT.format(signals=signals)
    document = await asyncio.to_thread(
        _call_gemini, api_key, synthesis_prompt, MAX_TOKENS_SYNTHESIS
    )
    await asyncio.sleep(GEMINI_SLEEP_S)
    return document


async def _generate_master_gemini(
    api_key: str,
    generator_module,
    other_docs: dict[str, str],
    progress: Callable[[str], None],
) -> str:
    combined = "\n\n===\n\n".join(
        f"# {name}\n{content}" for name, content in other_docs.items()
    )
    progress(f"[{generator_module.DOCUMENT_NAME}] Extracting key facts (Gemini) …")
    extraction_prompt = generator_module.CHUNK_EXTRACTION_PROMPT.format(
        conversations=combined
    )
    signals = await asyncio.to_thread(
        _call_gemini, api_key, extraction_prompt, MAX_TOKENS_CHUNK
    )
    await asyncio.sleep(GEMINI_SLEEP_S)

    progress(f"[{generator_module.DOCUMENT_NAME}] Synthesising master context …")
    synthesis_prompt = generator_module.SYNTHESIS_PROMPT.format(signals=signals)
    document = await asyncio.to_thread(
        _call_gemini, api_key, synthesis_prompt, MAX_TOKENS_SYNTHESIS
    )
    return document


# ══════════════════════════════════════════════════════════════════════════════
# ANTHROPIC PATH (chunked + retry)
# ══════════════════════════════════════════════════════════════════════════════

def _call_anthropic(client, prompt: str, max_tokens: int) -> str:
    import anthropic  # local import so the module loads even without anthropic installed
    response = client.messages.create(
        model=MODEL_ANTHROPIC,
        max_tokens=max_tokens,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def _call_anthropic_with_retry(client, prompt: str, max_tokens: int) -> str:
    """Exponential back-off on 429 Rate Limit errors."""
    import anthropic

    for attempt in range(ANTHROPIC_MAX_RETRIES):
        try:
            return _call_anthropic(client, prompt, max_tokens)
        except anthropic.RateLimitError:
            if attempt == ANTHROPIC_MAX_RETRIES - 1:
                raise
            wait = 65 * (2 ** attempt)   # 65 s → 130 s → 260 s → raise
            time.sleep(wait)

    raise RuntimeError("Max retries exceeded")


async def _generate_doc_anthropic(
    client,
    generator_module,
    conversations: List[Conversation],
    progress: Callable[[str], None],
) -> str:
    chunks = chunk_conversations(conversations, max_chars=ANTHROPIC_CHUNK_CHARS)
    total = len(chunks)
    all_signals: List[str] = []

    for i, chunk in enumerate(chunks, 1):
        progress(
            f"[{generator_module.DOCUMENT_NAME}] "
            f"Extracting signals — chunk {i}/{total} …"
        )
        prompt = generator_module.CHUNK_EXTRACTION_PROMPT.format(
            conversations=_convs_to_text(chunk)
        )
        signals = await asyncio.to_thread(
            _call_anthropic_with_retry, client, prompt, MAX_TOKENS_CHUNK
        )
        all_signals.append(signals)

        if i < total:
            progress(
                f"[{generator_module.DOCUMENT_NAME}] "
                f"Waiting {ANTHROPIC_SLEEP_S}s (rate limit) …"
            )
            await asyncio.sleep(ANTHROPIC_SLEEP_S)

    progress(f"[{generator_module.DOCUMENT_NAME}] Synthesising document …")
    synthesis_prompt = generator_module.SYNTHESIS_PROMPT.format(
        signals="\n\n---\n\n".join(all_signals)
    )
    document = await asyncio.to_thread(
        _call_anthropic_with_retry, client, synthesis_prompt, MAX_TOKENS_SYNTHESIS
    )
    await asyncio.sleep(ANTHROPIC_SLEEP_S)
    return document


async def _generate_master_anthropic(
    client,
    generator_module,
    other_docs: dict[str, str],
    progress: Callable[[str], None],
) -> str:
    combined = "\n\n===\n\n".join(
        f"# {name}\n{content}" for name, content in other_docs.items()
    )
    progress(f"[{generator_module.DOCUMENT_NAME}] Extracting key facts …")
    prompt = generator_module.CHUNK_EXTRACTION_PROMPT.format(conversations=combined)
    signals = await asyncio.to_thread(
        _call_anthropic_with_retry, client, prompt, MAX_TOKENS_CHUNK
    )
    await asyncio.sleep(ANTHROPIC_SLEEP_S)

    progress(f"[{generator_module.DOCUMENT_NAME}] Synthesising master context …")
    synthesis_prompt = generator_module.SYNTHESIS_PROMPT.format(signals=signals)
    document = await asyncio.to_thread(
        _call_anthropic_with_retry, client, synthesis_prompt, MAX_TOKENS_SYNTHESIS
    )
    return document


# ══════════════════════════════════════════════════════════════════════════════
# MAIN PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

async def run_pipeline(
    conversations: List[Conversation],
    progress: Callable[[str], None],
    gemini_key: str = "",
    anthropic_key: str = "",
) -> bytes:
    """
    Run all generators and return a ZIP archive as bytes.

    Prefers Gemini if a key is provided; falls back to Anthropic.
    """
    from generators import (
        character, skills_matrix, communication, knowledge_base,
        goals, frustrations, learning_style, master_context,
    )

    use_gemini = bool(gemini_key)
    standard_generators = [
        character, skills_matrix, communication, knowledge_base,
        goals, frustrations, learning_style,
    ]

    generated_docs: dict[str, str] = {}

    if use_gemini:
        provider_label = "Gemini"
        all_conv_text = _convs_to_text(conversations)
        progress(f"Provider: {provider_label} ({MODEL_GEMINI}) — no chunking needed")

        for gen in standard_generators:
            doc = await _generate_doc_gemini(
                gemini_key, gen, all_conv_text, progress
            )
            generated_docs[gen.FILENAME] = doc

        master_doc = await _generate_master_gemini(
            gemini_key, master_context, generated_docs, progress
        )

    else:
        import anthropic as _anthropic
        provider_label = "Anthropic"
        client = _anthropic.Anthropic(api_key=anthropic_key)
        progress(
            f"Provider: {provider_label} ({MODEL_ANTHROPIC}) — "
            f"chunked mode, ~{ANTHROPIC_SLEEP_S}s between calls"
        )

        for gen in standard_generators:
            doc = await _generate_doc_anthropic(client, gen, conversations, progress)
            generated_docs[gen.FILENAME] = doc

        master_doc = await _generate_master_anthropic(
            client, master_context, generated_docs, progress
        )

    generated_docs[master_context.FILENAME] = master_doc

    progress("Packaging documents into ZIP …")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for filename, content in generated_docs.items():
            zf.writestr(filename, content)
    return buf.getvalue()
