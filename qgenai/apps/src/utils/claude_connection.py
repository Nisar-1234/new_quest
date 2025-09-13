"""
Advanced Anthropic Claude Connection with LangChain Integration
Structured output support and comprehensive error handling
"""

from typing import Optional, Any, Dict, List, Type, TypeVar
from langchain_anthropic import ChatAnthropic
from langchain.schema import BaseOutputParser, OutputParserException
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from pydantic import BaseModel
import json
import asyncio
from anthropic import AsyncAnthropic

from utils.config_service import get_settings
from app_logging.logger_config import ai_logger
from schemas import *

T = TypeVar('T', bound=BaseModel)

class ClaudeStructuredOutputParser(BaseOutputParser[T]):
    """Claude-specific parser for structured Pydantic outputs"""
    
    def __init__(self, pydantic_object: Type[T], max_retries: int = 3):
        self.pydantic_object = pydantic_object
        self.max_retries = max_retries
        self.logger = ai_logger
    
    def parse(self, text: str) -> T:
        """Parse Claude response to structured Pydantic object"""
        for attempt in range(self.max_retries):
            try:
                self.logger.log_step(
                    f"Claude parsing attempt {attempt + 1}",
                    text_length=len(text),
                    target_model=self.pydantic_object.__name__
                )
                
                # Claude often provides explanatory text before JSON
                json_str = self._extract_json_from_claude_response(text)
                json_data = json.loads(json_str)
                
                # Validate with Pydantic
                result = self.pydantic_object.parse_obj(json_data)
                
                self.logger.log_step(
                    "Successfully parsed Claude structured output",
                    model=self.pydantic_object.__name__,
                    attempt=attempt + 1
                )
                return result
                
            except (json.JSONDecodeError, ValueError, TypeError) as e:
                self.logger.log_error(
                    e,
                    f"claude_parse_attempt_{attempt + 1}",
                    text_sample=text[:300],
                    target_model=self.pydantic_object.__name__
                )
                
                if attempt == self.max_retries - 1:
                    raise OutputParserException(
                        f"Failed to parse {self.pydantic_object.__name__} from Claude after {self.max_retries} attempts: {e}"
                    )
        
        raise OutputParserException(f"Failed to parse Claude response after {self.max_retries} attempts")
    
    def _extract_json_from_claude_response(self, text: str) -> str:
        """Extract JSON from Claude's verbose response format"""
        
        # Strategy 1: Look for explicit JSON blocks
        json_markers = ["```json", "```JSON", "```", "<json>", "</json>"]
        
        for start_marker in json_markers[:2]:  # json code blocks
            if start_marker in text:
                start = text.find(start_marker) + len(start_marker)
                end = text.find("```", start)
                if end != -1:
                    return text[start:end].strip()
        
        # Strategy 2: Look for XML-style JSON tags
        if "<json>" in text and "</json>" in text:
            start = text.find("<json>") + 6
            end = text.find("</json>")
            return text[start:end].strip()
        
        # Strategy 3: Find the largest JSON object in the response
        json_candidates = []
        
        # Look for all potential JSON objects
        start_positions = [i for i, char in enumerate(text) if char == '{']
        
        for start in start_positions:
            brace_count = 0
            for i, char in enumerate(text[start:], start):
                if char == '{':
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        candidate = text[start:i+1]
                        try:
                            # Test if it's valid JSON
                            json.loads(candidate)
                            json_candidates.append(candidate)
                        except:
                            continue
                        break
        
        if json_candidates:
            # Return the longest valid JSON (likely the most complete)
            return max(json_candidates, key=len)
        
        # Strategy 4: Look for array format
        start = text.find("[")
        if start != -1:
            bracket_count = 0
            for i, char in enumerate(text[start:], start):
                if char == "[":
                    bracket_count += 1
                elif char == "]":
                    bracket_count -= 1
                    if bracket_count == 0:
                        candidate = text[start:i+1]
                        try:
                            json.loads(candidate)
                            return candidate
                        except:
                            break
        
        raise ValueError("No valid JSON found in Claude response")
    
    def get_format_instructions(self) -> str:
        """Generate Claude-specific format instructions"""
        schema = self.pydantic_object.schema()
        
        return f"""
You must respond with a valid JSON object that exactly matches this schema:

{json.dumps(schema, indent=2)}

CRITICAL INSTRUCTIONS FOR CLAUDE:
- Provide ONLY the JSON response, no additional commentary
- Use double quotes for all strings  
- Include ALL required fields from the schema
- Follow exact field names and data types
- Ensure proper JSON formatting with correct brackets and commas
- Do not include any explanatory text before or after the JSON
- Wrap your JSON in ```json ``` code blocks for clarity

Example format:
```json
{{
    "required_field": "value",
    "number_field": 123,
    "array_field": ["item1", "item2"],
    "boolean_field": true
}}
```

Respond with the JSON now:
"""

class ClaudeManager:
    """Advanced Claude manager with structured output support"""
    
    def __init__(self):
        self.settings = get_settings()
        self.ai_config = self.settings.get_ai_config()
        self.logger = ai_logger
        
        # Initialize clients
        self._chat_client = None
        self._async_client = None
        
        self.logger.log_step("Claude Manager initialized")
    
    def get_chat_client(self) -> ChatAnthropic:
        """Get LangChain ChatAnthropic client"""
        if self._chat_client is None:
            self._chat_client = ChatAnthropic(
                model=self.ai_config.anthropic_model,
                temperature=0.1,
                max_tokens=4096,
                anthropic_api_key=self.ai_config.anthropic_api_key,
                timeout=60,
                max_retries=3
            )
            
            self.logger.log_step(
                "ChatAnthropic client created",
                model=self.ai_config.anthropic_model
            )
        
        return self._chat_client
    
    def get_async_client(self) -> AsyncAnthropic:
        """Get async Anthropic client for direct API calls"""
        if self._async_client is None:
            self._async_client = AsyncAnthropic(
                api_key=self.ai_config.anthropic_api_key,
                timeout=60.0,
                max_retries=3
            )
            
            self.logger.log_step("Async Anthropic client created")
        
        return self._async_client
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate tokens for Claude (approximate)"""
        # Claude uses a different tokenizer, this is an approximation
        # Roughly 4 characters per token for English text
        return len(text) // 4
    
    def create_structured_chain(self,
                               prompt_template: str,
                               output_schema: Type[T],
                               system_message: Optional[str] = None) -> LLMChain:
        """Create a LangChain chain with structured output for Claude"""
        
        parser = ClaudeStructuredOutputParser(output_schema)
        chat_client = self.get_chat_client()
        
        # Build prompt for Claude's preferred format
        if system_message:
            full_system = f"{system_message}\n\n{parser.get_format_instructions()}"
        else:
            full_system = f"You are an expert educational AI assistant. {parser.get_format_instructions()}"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", full_system),
            ("human", prompt_template)
        ])
        
        chain = LLMChain(
            llm=chat_client,
            prompt=prompt,
            output_parser=parser,
            verbose=self.settings.debug
        )
        
        self.logger.log_step(
            "Claude structured chain created",
            output_schema=output_schema.__name__
        )
        
        return chain
    
    async def generate_structured_output(self,
                                       prompt: str,
                                       output_schema: Type[T],
                                       system_message: Optional[str] = None,
                                       **kwargs) -> T:
        """Generate structured output using Claude"""
        
        try:
            chain = self.create_structured_chain(prompt, output_schema, system_message)
            
            start_time = asyncio.get_event_loop().time()
            
            result = await chain.arun(**kwargs)
            
            end_time = asyncio.get_event_loop().time()
            duration = end_time - start_time
            
            # Estimate token usage
            input_text = prompt.format(**kwargs) if kwargs else prompt
            estimated_input_tokens = self.estimate_tokens(input_text)
            estimated_output_tokens = self.estimate_tokens(str(result))
            
            self.logger.log_ai_request(
                model=self.ai_config.anthropic_model,
                provider="anthropic",
                tokens_used=estimated_input_tokens + estimated_output_tokens,
                duration_seconds=duration,
                output_schema=output_schema.__name__
            )
            
            return result
            
        except Exception as e:
            self.logger.log_error(
                e,
                "claude_generate_structured_output",
                output_schema=output_schema.__name__,
                prompt_length=len(prompt)
            )
            raise
    
    async def validate_api_connection(self) -> bool:
        """Validate Anthropic API connection"""
        try:
            client = self.get_async_client()
            
            # Simple test call
            response = await client.messages.create(
                model=self.ai_config.anthropic_model,
                messages=[{"role": "user", "content": "Test connection"}],
                max_tokens=10
            )
            
            self.logger.log_step("Anthropic API connection validated")
            return True
            
        except Exception as e:
            self.logger.log_error(e, "validate_claude_connection")
            return False
    
    async def generate_with_retry(self,
                                prompt: str,
                                system_message: Optional[str] = None,
                                max_retries: int = 3) -> str:
        """Generate text with retry logic"""
        
        client = self.get_async_client()
        
        for attempt in range(max_retries):
            try:
                messages = []
                if system_message:
                    messages.append({"role": "system", "content": system_message})
                messages.append({"role": "user", "content": prompt})
                
                response = await client.messages.create(
                    model=self.ai_config.anthropic_model,
                    messages=messages,
                    max_tokens=4096,
                    temperature=0.1
                )
                
                content = response.content[0].text if response.content else ""
                
                self.logger.log_step(
                    "Claude generation successful",
                    attempt=attempt + 1,
                    response_length=len(content)
                )
                
                return content
                
            except Exception as e:
                self.logger.log_error(
                    e,
                    f"claude_generation_attempt_{attempt + 1}",
                    prompt_length=len(prompt)
                )
                
                if attempt == max_retries - 1:
                    raise
                
                # Exponential backoff
                await asyncio.sleep(2 ** attempt)
        
        raise Exception(f"Claude generation failed after {max_retries} attempts")

# Multi-model AI manager that can use both OpenAI and Claude
class MultiModelAIManager:
    """Manager that can use both OpenAI and Claude with fallback logic"""
    
    def __init__(self):
        self.openai_manager = None
        self.claude_manager = ClaudeManager()
        self.logger = ai_logger
        
        # Try to initialize OpenAI manager
        try:
            from .open_ai_connection import OpenAIManager
            self.openai_manager = OpenAIManager()
        except Exception as e:
            self.logger.log_error(e, "openai_manager_init")
    
    async def generate_structured_output_with_fallback(self,
                                                     prompt: str,
                                                     output_schema: Type[T],
                                                     system_message: Optional[str] = None,
                                                     prefer_model: str = "openai",
                                                     **kwargs) -> T:
        """Generate structured output with model fallback"""
        
        primary_manager = None
        fallback_manager = None
        
        if prefer_model == "openai" and self.openai_manager:
            primary_manager = self.openai_manager
            fallback_manager = self.claude_manager
        else:
            primary_manager = self.claude_manager
            fallback_manager = self.openai_manager
        
        # Try primary model
        try:
            self.logger.log_step("Attempting primary model", model=prefer_model)
            return await primary_manager.generate_structured_output(
                prompt, output_schema, system_message, **kwargs
            )
        except Exception as e:
            self.logger.log_error(e, f"primary_model_failed_{prefer_model}")
            
            # Try fallback model
            if fallback_manager:
                try:
                    fallback_model = "claude" if prefer_model == "openai" else "openai"
                    self.logger.log_step("Attempting fallback model", model=fallback_model)
                    
                    return await fallback_manager.generate_structured_output(
                        prompt, output_schema, system_message, **kwargs
                    )
                except Exception as fallback_error:
                    self.logger.log_error(fallback_error, f"fallback_model_failed_{fallback_model}")
            
            # Both models failed
            raise Exception(f"Both AI models failed. Primary: {e}")
    
    async def validate_connections(self) -> Dict[str, bool]:
        """Validate all AI service connections"""
        results = {}
        
        # Test Claude
        results["claude"] = await self.claude_manager.validate_api_connection()
        
        # Test OpenAI
        if self.openai_manager:
            results["openai"] = await self.openai_manager.validate_api_connection()
        else:
            results["openai"] = False
        
        self.logger.log_step("AI connections validated", results=results)
        return results

# Global instances
claude_manager = ClaudeManager()
multi_model_manager = MultiModelAIManager()

def get_claude_manager() -> ClaudeManager:
    """Get the global Claude manager instance"""
    return claude_manager

def get_multi_model_manager() -> MultiModelAIManager:
    """Get the global multi-model AI manager instance"""
    return multi_model_manager