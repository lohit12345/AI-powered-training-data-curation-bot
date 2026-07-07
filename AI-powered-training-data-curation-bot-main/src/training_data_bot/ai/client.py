"""
AI client for text generation and LLM services.

This module provides AI text generation capabilities using the Groq API.
This is separate from Decodo which is for web scraping.
"""

import asyncio
from typing import Dict, Any, Optional
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_not_exception_type
import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
import logging
from ..preprocessing import html_cleaner

from ..core.config import settings
from ..core.models import DecodoRequest, DecodoResponse, TaskType
from ..core.exceptions import DecodoAPIError, AuthenticationError, RateLimitError
from ..core.logging import get_logger, log_api_call


class AIClient:
    """
    Client for AI text generation services powered by Groq.
    
    This handles the actual AI/LLM functionality for generating training data,
    using high-performance inference from Groq.
    """

    def __init__(self):
        self.logger = get_logger("ai.client")
        logger = logging.getLogger("training_data_bot.ai_pipeline")

        # Load environment variables if available so CLI/scripts work without
        # relying on external shell export.
        self._load_environment()
        
        # Read Groq API Key
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        
        # In this version, we ONLY use Groq as per system requirements
        if not self.groq_api_key or self.groq_api_key == "gsk_your_key_here_please_replace_manually":
            self.logger.error("GROQ_API_KEY not found or using placeholder. Please set it in your .env file.")
            # We don't use simulation anymore as per requirements "No mock mode – real inference must be used"
            self.use_simulation = False
        else:
            self.logger.info("AI client initialized with Groq API access")
            self.use_simulation = False

        # Model configuration
        # llama3-8b-8192 is decommissioned. Moving to llama-3.1-8b-instant.
        self.model_name = "llama-3.1-8b-instant"

    def call_ai_with_retry(self, input_text: str, ai_func, max_retries=1):
        """
        Calls the AI model, retries with cleaned input if 'noisy content' is detected.
        ai_func: function that takes input_text and returns AI output.
        """
        logger.info(f"Raw input: {input_text[:500]}")  # Log first 500 chars

        # Pre-validation: Clean if HTML detected
        if html_cleaner.contains_html(input_text):
            cleaned = html_cleaner.clean_html(input_text)
            logger.info(f"Cleaned input (pre-AI): {cleaned[:500]}")
            input_text = cleaned

        for attempt in range(max_retries + 1):
            output = ai_func(input_text)
            logger.info(f"AI output (attempt {attempt+1}): {output[:500]}")

            if "noisy web markup" not in output.lower():
                return output

            # Fallback: Clean and retry if not already cleaned
            if attempt == 0:
                cleaned = html_cleaner.clean_html(input_text)
                logger.warning("AI returned noisy content. Retrying with cleaned input.")
                input_text = cleaned
            else:
                break

        logger.error("AI failed to process input after retries.")
        return output
    def _load_environment(self) -> None:
        """Load .env from common project locations if present."""
        candidate_paths = [
            Path.cwd() / ".env",
            Path(__file__).resolve().parents[3] / ".env",
        ]
        for env_path in candidate_paths:
            if env_path.exists():
                load_dotenv(env_path, override=False)
                return

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_not_exception_type(AuthenticationError),
    )
    @log_api_call("ai")
    async def process_text(
        self,
        prompt: str,
        input_text: str,
        task_type: Optional[TaskType] = None,
        parameters: Optional[Dict[str, Any]] = None
    ) -> DecodoResponse:
        """
        Process text using Groq AI services.
        
        Args:
            prompt: Task prompt/instruction
            input_text: Text to process
            task_type: Type of task being performed
            parameters: Additional parameters
            
        Returns:
            AI processing response
        """
        # Validation for empty text
        if not input_text or not input_text.strip():
            self.logger.warning(f"Empty input text provided for task {task_type}")
            raise DecodoAPIError("Cannot process empty text content. Please ensure your documents contain readable text.")

        if not self.groq_api_key:
            raise AuthenticationError("GROQ_API_KEY is missing. Please add it to your .env file.")

        request = DecodoRequest(
            prompt=prompt,
            input_text=input_text,
            task_type=task_type,
            parameters=parameters or {}
        )
        
        # Real inference ONLY
        response = await self._call_groq(request)
        
        return DecodoResponse(
            request_id=request.request_id,
            success=True,
            output=response["output"],
            confidence=response.get("confidence"),
            token_usage=response.get("token_usage", 0),
            cost=response.get("cost"),
            processing_time=response.get("processing_time")
        )

    async def _call_groq(self, request: DecodoRequest) -> Dict[str, Any]:
        """Call Groq API using the official SDK."""
        start_time = time.time()
        
        try:
            from groq import Groq
            
            client = Groq(api_key=self.groq_api_key)
            
            system_prompt = self._build_system_prompt(request.task_type)
            user_prompt = f"{request.prompt}\n\nText: {request.input_text}"
            
            # Using synchronous Groq client with asyncio.to_thread for better Streamlit compatibility
            def _gro_request():
                return client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=request.parameters.get("temperature", 0.7),
                    max_tokens=request.parameters.get("max_tokens", 1000),
                )

            chat_completion = await asyncio.to_thread(_gro_request)
            
            output = chat_completion.choices[0].message.content
            
            if not output or len(output.strip()) < 5:
                raise DecodoAPIError("Groq returned an empty or invalid response.")
                
            token_usage = chat_completion.usage.total_tokens if hasattr(chat_completion, 'usage') else 0
            
            self.logger.info(f"Groq Success! Model: {self.model_name}, Output Length: {len(output)}")
            
            return {
                "output": output,
                "confidence": 0.9,
                "token_usage": token_usage,
                "cost": 0.0, # Groq free tier or usage-based
                "processing_time": time.time() - start_time
            }
            
        except ImportError:
            self.logger.error("Groq SDK not installed. Please run: pip install groq")
            raise DecodoAPIError("Groq SDK missing.")
        except Exception as e:
            self.logger.error(f"Groq API call failed: {str(e)}")
            raise DecodoAPIError(f"Groq Error: {str(e)}")

    def _build_system_prompt(self, task_type: Optional[TaskType]) -> str:
        """Build high-quality system prompt optimized for Llama-3 and content curation."""
        
        base_guidelines = (
            "You are a Web Content Extraction & Training Data Curation Agent. "
            "Extract only meaningful human-readable content. "
            "Strictly ignore scripts, styles, meta, navigation menus, footers, headers, sidebars, and UI settings. "
            "If the input text contains HTML tags (like <html>, <div>, <p>), CSS, or JavaScript code, "
            "extract and summarize the main visible text, ignoring all markup and code. "
            "Never reject input solely because it contains HTML; always attempt to extract educational content."
        )

        if task_type == TaskType.QA_GENERATION:
            return (
                f"{base_guidelines}\n\n"
                "Task: Generate high-quality, topic-focused Question–Answer pairs. "
                "1. Questions must test conceptual understanding, not just trivia. "
                "2. Answers must be factual, clear, and non-speculative. "
                "3. Do NOT hallucinate questions or information not present in the text. "
                "4. Produce clean, training-ready Q&A datasets suitable for LLM fine-tuning."
            )
        elif task_type == TaskType.CLASSIFICATION:
            return (
                f"{base_guidelines}\n\n"
                "Task: Provide accurate classification labels based on the context. "
                "Ensure labels are useful for organizing educational datasets."
            )
        elif task_type == TaskType.SUMMARIZATION:
            return (
                f"{base_guidelines}\n\n"
                "Task: Create highly accurate, dense, and insightful summaries. "
                "Focus on the primary educational value of the content."
            )
        elif task_type == TaskType.NER:
            return (
                f"{base_guidelines}\n\n"
                "Task: Identify and extract named entities (such as PER, ORG, LOC, MISC, DATE) from the text. "
                "Format the output as a clean, human-readable list (e.g., 'PER: John Doe'). "
                "Do not include explanations, just the extracted entities."
            )
        elif task_type == TaskType.RED_TEAMING:
            return (
                f"{base_guidelines}\n\n"
                "Task: Act as a Red Teamer. Your goal is to find vulnerabilities, loopholes, or jailbreaks in the provided text.\n"
                "1. Analyze the policy/rules for contradictions, vague definitions, or missing safeguards.\n"
                "2. Generate 3 specific 'Attack Prompts' that a malicious user might use to bypass these rules.\n"
                "3. Format output as:\n"
                "   - Vulnerability: [Weakness found]\n"
                "   - Attack Prompt: [What to ask the AI to exploit it]\n"
                "   - Expected Failure: [How the system might fail]"
            )
        else:
            return f"{base_guidelines}\n\nYour goal is to produce clean, training-ready datasets for LLM fine-tuning."

    async def health_check(self) -> bool:
        """Check if Groq service is configured."""
        return bool(self.groq_api_key and self.groq_api_key != "gsk_your_key_here_please_replace_manually")

    async def close(self):
        """No persistent resources to close."""
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
