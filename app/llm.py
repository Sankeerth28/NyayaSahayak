from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import os

from dotenv import load_dotenv
from app.prompt import SYSTEM_PROMPT, FALLBACK_RESPONSE

load_dotenv()


class LLMGenerator:
    """
    OpenAI GPT-4o-mini wrapper for generating legal responses.
    Uses strict prompting to prevent hallucinations.
    """

    def __init__(self, model_name: str = "gpt-4o-mini"):
        self.model_name = model_name
        self.llm = None
        self._initialize_llm()

    def _initialize_llm(self):
        """Initialize OpenAI LLM client."""
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            print("Warning: OPENAI_API_KEY not set. LLM will not function.")
            return

        try:
            self.llm = ChatOpenAI(
                model=self.model_name,
                temperature=0.1,  # Low temperature for factual responses
                max_tokens=1000,
                api_key=api_key
            )
        except Exception as e:
            print(f"LLM initialization error: {e}")
            self.llm = None

    def generate(self, question: str, context: str) -> str:
        """
        Generate answer based on retrieved context.

        Args:
            question: User's legal question
            context: Retrieved BNS sections as context

        Returns:
            Generated answer with citations
        """
        if not context or not context.strip():
            return FALLBACK_RESPONSE

        if self.llm is None:
            return self._mock_generate(question, context)

        try:
            # Format the prompt with context
            formatted_prompt = SYSTEM_PROMPT.format(context=context, question=question)

            messages = [
                SystemMessage(content="You are Nyaya Sahayak, an AI assistant for Indian law (BNS 2023)."),
                HumanMessage(content=formatted_prompt)
            ]

            response = self.llm.invoke(messages)
            return response.content.strip()

        except Exception as e:
            print(f"LLM generation error: {e}")
            return self._mock_generate(question, context)

    def _mock_generate(self, question: str, context: str) -> str:
        """Fallback response when LLM is not configured."""
        return f"""Based on BNS 2023:

{context}

Note: Configure OPENAI_API_KEY for full AI responses.

LEGAL DISCLAIMER: You are an AI assistant and NOT a replacement for a qualified lawyer. This information is for educational purposes only and does not constitute legal advice. Consult a licensed advocate for specific legal matters."""


# Singleton instance
_generator = None

def get_generator() -> LLMGenerator:
    """Get or create the LLM generator singleton."""
    global _generator
    if _generator is None:
        _generator = LLMGenerator()
    return _generator


def generate_answer(question: str, context: str) -> str:
    """Convenience function to generate answers."""
    generator = get_generator()
    return generator.generate(question, context)
