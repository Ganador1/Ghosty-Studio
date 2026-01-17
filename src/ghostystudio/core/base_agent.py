"""
Base Agent class with Ollama integration and knowledge base access.

All specialist agents inherit from this base class which provides:
- Async Ollama chat completion
- Access to shared knowledge base
- Dynamic system prompt construction
- Structured output parsing with Pydantic
- Inter-agent messaging protocol
"""

import json
import os
import random
import re
import time
from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

import ollama
from pydantic import BaseModel, Field, ValidationError
from rich.console import Console

from ghostystudio.core.knowledge_base import KnowledgeBase

console = Console()

T = TypeVar("T", bound=BaseModel)


class AgentConfig(BaseModel):
    """Configuration for an agent."""

    name: str
    role: str
    model: str = "qwen3:32b"
    temperature: float = 0.7
    max_tokens: int = 4096


class AgentMessage(BaseModel):
    """Message passed between agents."""

    from_agent: str
    to_agent: str
    content: Any
    metadata: dict[str, Any] = Field(default_factory=dict)


class BaseAgent(ABC, Generic[T]):
    """
    Base class for all GhostyStudio agents.

    Each agent has:
    - A specific role in the production pipeline
    - Access to the shared knowledge base
    - Ability to generate structured outputs
    - Communication with other agents
    """

    def __init__(
        self,
        config: AgentConfig,
        knowledge_base: KnowledgeBase,
    ) -> None:
        self.config = config
        self.knowledge_base = knowledge_base
        self._client = ollama.Client()
        self._conversation_history: list[dict[str, str]] = []

    @property
    def name(self) -> str:
        return self.config.name

    @property
    def role(self) -> str:
        return self.config.role

    @property
    def model(self) -> str:
        # Allow environment override
        return os.environ.get("GHOSTYSTUDIO_MODEL", self.config.model)

    @abstractmethod
    def get_system_prompt(self) -> str:
        """
        Build the system prompt for this agent.
        Should include role description and relevant knowledge.
        """
        pass

    @abstractmethod
    def get_output_schema(self) -> type[T]:
        """Return the Pydantic model for structured output."""
        pass

    def _build_messages(self, user_prompt: str) -> list[dict[str, str]]:
        """Build the message list for Ollama."""
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            *self._conversation_history,
            {"role": "user", "content": user_prompt},
        ]
        return messages

    def _fix_json_issues(self, content: str) -> str:
        """Fix common JSON issues from LLM outputs."""
        # Remove trailing commas before } or ]
        content = re.sub(r',(\s*[}\]])', r'\1', content)

        # Remove JavaScript-style comments
        content = re.sub(r'//.*?\n', '\n', content)
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)

        # Escape unescaped control characters inside JSON strings.
        # LLMs frequently emit literal newlines/tabs inside quoted strings,
        # which makes otherwise-valid JSON fail to parse.
        def _escape_control_chars_in_strings(text: str) -> str:
            out: list[str] = []
            in_string = False
            is_escaped = False

            for ch in text:
                if in_string:
                    if is_escaped:
                        out.append(ch)
                        is_escaped = False
                        continue

                    if ch == "\\":
                        out.append(ch)
                        is_escaped = True
                        continue

                    if ch == '"':
                        out.append(ch)
                        in_string = False
                        continue

                    if ch == "\n":
                        out.append("\\n")
                        continue
                    if ch == "\r":
                        out.append("\\r")
                        continue
                    if ch == "\t":
                        out.append("\\t")
                        continue

                    if ord(ch) < 0x20:
                        out.append(f"\\u{ord(ch):04x}")
                        continue

                    out.append(ch)
                else:
                    out.append(ch)
                    if ch == '"':
                        in_string = True

            return "".join(out)

        content = _escape_control_chars_in_strings(content)

        return content

    def _extract_json_from_response(self, content: str) -> dict[str, Any]:
        """Extract JSON from response, handling markdown code blocks and common issues."""
        original_content = content
        content = content.strip()
        # Some providers prepend BOM/zero-width characters which break json.loads at column 1.
        content = content.lstrip("\ufeff\u200b\u2060")
        original_content = original_content.lstrip("\ufeff\u200b\u2060")

        # Strategy 1: Try to find JSON in ```json code blocks using regex
        json_block_match = re.search(r'```json\s*([\s\S]*?)```', content)
        if json_block_match:
            content = json_block_match.group(1).strip()
        else:
            # Strategy 2: Try generic code blocks
            code_block_match = re.search(r'```\s*([\s\S]*?)```', content)
            if code_block_match:
                extracted = code_block_match.group(1).strip()
                # Only use if it looks like JSON
                if extracted.startswith('{') or extracted.startswith('['):
                    content = extracted

        # Strategy 3: Find JSON object by matching braces
        if not content.startswith("{") and not content.startswith("["):
            start = content.find("{")
            if start >= 0:
                # Find matching closing brace
                depth = 0
                for i, char in enumerate(content[start:], start):
                    if char == "{":
                        depth += 1
                    elif char == "}":
                        depth -= 1
                        if depth == 0:
                            content = content[start : i + 1]
                            break

        # Still no valid JSON start? Try original content
        if not content or (not content.startswith("{") and not content.startswith("[")):
            content = original_content

        # Fix common JSON issues
        content = self._fix_json_issues(content)

        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Fallback: attempt to repair slightly malformed JSON (e.g., missing commas)
            try:
                from json_repair import repair_json  # type: ignore

                repaired_obj = repair_json(content, return_objects=True)
                if isinstance(repaired_obj, (dict, list)):
                    return repaired_obj  # type: ignore[return-value]
            except Exception:
                pass

            # Fallback: find any JSON object in the original content
            json_match = re.search(r'\{[\s\S]*\}', original_content)
            if json_match:
                extracted = json_match.group(0)
                extracted = self._fix_json_issues(extracted)
                try:
                    return json.loads(extracted)
                except json.JSONDecodeError:
                    try:
                        from json_repair import repair_json  # type: ignore

                        repaired_obj = repair_json(extracted, return_objects=True)
                        if isinstance(repaired_obj, (dict, list)):
                            return repaired_obj  # type: ignore[return-value]
                    except Exception:
                        pass
                    return json.loads(extracted)
            raise

    def run(self, input_data: Any, context: dict[str, Any] | None = None) -> T:
        """
        Execute the agent with given input.

        Args:
            input_data: The input for this agent (varies by agent type)
            context: Additional context from previous agents

        Returns:
            Structured output matching the agent's schema
        """
        # Build the user prompt
        user_prompt = self._build_user_prompt(input_data, context)

        console.print(f"[bold blue]🤖 {self.name}[/bold blue] processing...", style="dim")

        # Get response from Ollama
        messages = self._build_messages(user_prompt)

        def _is_transient_ollama_error(err: Exception) -> bool:
            name = err.__class__.__name__
            msg = str(err).lower()
            status = getattr(err, "status_code", None)
            if isinstance(status, int) and status in {408, 409, 425, 429}:
                return True
            if isinstance(status, int) and status >= 500:
                return True
            # Ollama cloud errors often show up only in the message text.
            if "status code: 5" in msg or "status_code=5" in msg:
                return True
            if "status code: 429" in msg or "status_code=429" in msg:
                return True
            if name == "ResponseError" and (
                "connection reset" in msg
                or "timed out" in msg
                or "timeout" in msg
                or "temporarily unavailable" in msg
            ):
                return True
            if "connection reset" in msg or "timed out" in msg or "timeout" in msg:
                return True
            return False

        def _chat_with_retries(*, model: str, messages: list[dict[str, str]], temperature: float, num_predict: int):
            max_attempts = int(os.environ.get("GHOSTYSTUDIO_CHAT_RETRIES", "10"))
            backoff_base = float(os.environ.get("GHOSTYSTUDIO_CHAT_BACKOFF_BASE", "10"))
            backoff_cap = float(os.environ.get("GHOSTYSTUDIO_CHAT_BACKOFF_CAP", "120"))

            last_err: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return self._client.chat(
                        model=model,
                        messages=messages,
                        format="json",
                        options={
                            "temperature": temperature,
                            "num_predict": num_predict,
                        },
                    )
                except Exception as e:
                    last_err = e
                    if not _is_transient_ollama_error(e) or attempt >= max_attempts:
                        raise

                    # Backoff on transient/provider hiccups (exponential + jitter)
                    sleep_s = min(backoff_cap, backoff_base * (2 ** (attempt - 1)))
                    sleep_s = sleep_s * random.uniform(0.75, 1.25)
                    console.print(
                        f"  ↻ Transient API error in {self.name}; retrying in {sleep_s:.0f}s (attempt {attempt + 1}/{max_attempts})...",
                        style="dim",
                    )
                    time.sleep(sleep_s)
            if last_err:
                raise last_err
            raise RuntimeError("Unknown chat failure")

        response = _chat_with_retries(
            model=self.model,
            messages=messages,
            temperature=self.config.temperature,
            num_predict=self.config.max_tokens,
        )

        content = response["message"]["content"]

        # Store in conversation history
        self._conversation_history.append({"role": "user", "content": user_prompt})
        self._conversation_history.append({"role": "assistant", "content": content})

        def _parse_or_raise(raw: str) -> T:
            json_data = self._extract_json_from_response(raw)
            output_schema = self.get_output_schema()
            return output_schema.model_validate(json_data)

        # Parse structured output (with a single retry for malformed/empty JSON)
        try:
            result = _parse_or_raise(content)
            console.print(f"[bold green]✓[/bold green] {self.name} completed", style="dim")
            return result
        except Exception as e:
            should_retry = isinstance(e, (json.JSONDecodeError, ValidationError))
            if should_retry:
                console.print(f"  ↻ Retrying {self.name} with stricter JSON output...", style="dim")
                retry_prompt = (
                    user_prompt
                    + "\n\nIMPORTANT: Output ONLY valid JSON (no markdown, no commentary)."
                    + "\nReturn an object that matches the required schema exactly."
                )
                retry_messages = self._build_messages(retry_prompt)
                retry_response = _chat_with_retries(
                    model=self.model,
                    messages=retry_messages,
                    temperature=max(0.0, float(self.config.temperature) - 0.2),
                    num_predict=self.config.max_tokens,
                )
                retry_content = retry_response["message"]["content"]
                self._conversation_history.append({"role": "user", "content": retry_prompt})
                self._conversation_history.append({"role": "assistant", "content": retry_content})

                try:
                    result = _parse_or_raise(retry_content)
                    console.print(f"[bold green]✓[/bold green] {self.name} completed", style="dim")
                    return result
                except Exception:
                    pass

            console.print(f"[bold red]✗[/bold red] {self.name} failed to parse output: {e}")
            console.print(f"Raw response:\n{content[:500]}...", style="dim")
            raise

    @abstractmethod
    def _build_user_prompt(self, input_data: Any, context: dict[str, Any] | None) -> str:
        """Build the user prompt for this specific agent."""
        pass

    def send_message(self, to_agent: str, content: Any, metadata: dict[str, Any] | None = None) -> AgentMessage:
        """Create a message to send to another agent."""
        return AgentMessage(
            from_agent=self.name,
            to_agent=to_agent,
            content=content,
            metadata=metadata or {},
        )

    def reset_conversation(self) -> None:
        """Clear conversation history."""
        self._conversation_history = []
