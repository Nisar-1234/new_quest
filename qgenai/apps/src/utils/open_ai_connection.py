"""
Advanced OpenAI Connection with LangChain Integration
Structured output support and comprehensive error handling
"""

from typing import Optional, Any, Dict, List, Type, TypeVar
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.schema import BaseOutputParser, OutputParserException
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from pydantic import BaseModel
import json
import tiktoken
from openai import AsyncOpenAI
import asyncio

from utils.config_service import get_settings
from app_logging.logger_config import ai_logger
from schemas import *

T = TypeVar('T', bound=BaseModel)

class StructuredOutputParser(BaseOutputParser[T]):
    """Advanced parser for structured Pydantic outputs with retry logic"""
    
    def __init__(self, pydantic_object: Type[T], max_retries: int = 3):
        self.pydantic_object = pydantic_object
        self.max_retries = max_retries
        self.logger = ai_logger
    
    def parse(self, text: str) -> T:
        """Parse text to structured Pydantic object with retry logic"""
        for attempt in range(self.max_retries):
            try:
                self.logger.log_step(
                    f"Parsing attempt {attempt + 1}",
                    text_length=len(text),
                    target_model=self.pydantic_object.__name__
                )
                
                # Extract JSON from response
                json_str = self._extract_json(text)
                json_data = json.loads(json_str)
                
                # Validate with Pydantic
                result = self.pydantic_object.parse_obj(json_data)
                
                self.logger.log_step(
                    "Successfully parsed structured output",
                    model=self.pydantic_object.__name__,
                    attempt=attempt + 1
                )
                return result
                
            except (json.JSONDecodeError, ValueError, TypeError) as e:
                self.logger.log_error(
                    e, 
                    f"parse_attempt_{attempt + 1}",
                    text_sample=text[:200],
                    target_model=self.pydantic_object.__name__
                )
                
                if attempt == self.max_retries - 1:
                    raise OutputParserException(
                        f"Failed to parse {self.pydantic_object.__name__} after {self.max_retries} attempts: {e}"
                    )
        
        raise OutputParserException(f"Failed to parse after {self.max_retries} attempts")
    
    def _extract_json(self, text: str) -> str:
        """Extract JSON from text response with multiple strategies"""
        
        # Strategy 1: Look for JSON code blocks
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            if end != -1:
                return text[start:end].strip()
        
        # Strategy 2: Look for JSON object boundaries
        start = text.find("{")
        if start != -1:
            brace_count = 0
            for i, char in enumerate(text[start:], start):
                if char == "{":
                    brace_count += 1
                elif char == "}":
                    brace_count -= 1
                    if brace_count == 0:
                        return text[start:i+1]
        
        # Strategy 3: Look for array boundaries
        start = text.find("[")
        if start != -1:
            bracket_count = 0
            for i, char in enumerate(text[start:], start):
                if char == "[":
                    bracket_count += 1
                elif char == "]":
                    bracket_count -= 1
                    if bracket_count == 0:
                        return text[start:i+1]
        
        raise ValueError("No valid JSON found in response")
    
    def get_format_instructions(self) -> str:
        """Generate comprehensive format instructions"""
        schema = self.pydantic_object.schema()
        
        return f"""
Please provide your response as a valid JSON object that matches this exact schema:

{json.dumps(schema, indent=2)}

CRITICAL REQUIREMENTS:
- Use double quotes for all strings
- Include ALL required fields
- Follow exact field names and types
- Ensure all nested objects are properly formatted
- Wrap your JSON response in ```json ``` code blocks
- Do not include any text before or after the JSON

Example format:
```json
{{
    "field_name": "value",
    "another_field": 123
}}
```
"""

class OpenAIManager:
    """Advanced OpenAI manager with structured output support"""
    
    def __init__(self):
        self.settings = get_settings()
        self.ai_config = self.settings.get_ai_config()
        self.logger = ai_logger
        
        # Initialize clients
        self._chat_client = None
        self._async_client = None
        self._embeddings_client = None
        self._tokenizer = None
        
        self.logger.log_step("OpenAI Manager initialized")
    
    def get_chat_client(self) -> ChatOpenAI:
        """Get LangChain ChatOpenAI client"""
        if self._chat_client is None:
            self._chat_client = ChatOpenAI(
                model=self.ai_config.openai_model,
                temperature=0.1,
                max_tokens=4096,
                openai_api_key=self.ai_config.openai_api_key,
                request_timeout=60,
                max_retries=3
            )
            
            self.logger.log_step(
                "ChatOpenAI client created",
                model=self.ai_config.openai_model
            )
        
        return self._chat_client
    
    def get_async_client(self) -> AsyncOpenAI:
        """Get async OpenAI client for direct API calls"""
        if self._async_client is None:
            self._async_client = AsyncOpenAI(
                api_key=self.ai_config.openai_api_key,
                timeout=60.0,
                max_retries=3
            )
            
            self.logger.log_step("Async OpenAI client created")
        
        return self._async_client
    
    def get_embeddings_client(self) -> OpenAIEmbeddings:
        """Get OpenAI embeddings client"""
        if self._embeddings_client is None:
            self._embeddings_client = OpenAIEmbeddings(
                model=self.ai_config.embedding_model,
                openai_api_key=self.ai_config.openai_api_key
            )
            
            self.logger.log_step(
                "OpenAI embeddings client created",
                model=self.ai_config.embedding_model
            )
        
        return self._embeddings_client
    
    def get_tokenizer(self):
        """Get tokenizer for the current model"""
        if self._tokenizer is None:
            try:
                self._tokenizer = tiktoken.encoding_for_model(self.ai_config.openai_model)
            except KeyError:
                # Fallback to cl100k_base for newer models
                self._tokenizer = tiktoken.get_encoding("cl100k_base")
            
            self.logger.log_step("Tokenizer initialized")
        
        return self._tokenizer
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        tokenizer = self.get_tokenizer()
        return len(tokenizer.encode(text))
    
    def create_structured_chain(self, 
                               prompt_template: str,
                               output_schema: Type[T],
                               system_message: Optional[str] = None) -> LLMChain:
        """Create a LangChain chain with structured output"""
        
        parser = StructuredOutputParser(output_schema)
        chat_client = self.get_chat_client()
        
        # Build prompt messages
        messages = []
        
        if system_message:
            messages.append(("system", system_message + "\n\n" + parser.get_format_instructions()))
        else:
            messages.append(("system", parser.get_format_instructions()))
        
        messages.append(("human", prompt_template))
        
        prompt = ChatPromptTemplate.from_messages(messages)
        
        chain = LLMChain(
            llm=chat_client,
            prompt=prompt,
            output_parser=parser,
            verbose=self.settings.debug
        )
        
        self.logger.log_step(
            "Structured chain created",
            output_schema=output_schema.__name__
        )
        
        return chain
    
    async def generate_structured_output(self,
                                       prompt: str,
                                       output_schema: Type[T],
                                       system_message: Optional[str] = None,
                                       **kwargs) -> T:
        """Generate structured output directly"""
        
        try:
            chain = self.create_structured_chain(prompt, output_schema, system_message)
            
            start_time = asyncio.get_event_loop().time()
            
            result = await chain.arun(**kwargs)
            
            end_time = asyncio.get_event_loop().time()
            duration = end_time - start_time
            
            # Estimate token usage
            input_text = prompt.format(**kwargs) if kwargs else prompt
            estimated_input_tokens = self.count_tokens(input_text)
            estimated_output_tokens = self.count_tokens(str(result))
            
            self.logger.log_ai_request(
                model=self.ai_config.openai_model,
                provider="openai",
                tokens_used=estimated_input_tokens + estimated_output_tokens,
                duration_seconds=duration,
                output_schema=output_schema.__name__
            )
            
            return result
            
        except Exception as e:
            self.logger.log_error(
                e,
                "generate_structured_output",
                output_schema=output_schema.__name__,
                prompt_length=len(prompt)
            )
            raise
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts"""
        try:
            embeddings_client = self.get_embeddings_client()
            
            start_time = asyncio.get_event_loop().time()
            
            embeddings = await embeddings_client.aembed_documents(texts)
            
            end_time = asyncio.get_event_loop().time()
            duration = end_time - start_time
            
            # Estimate token usage for embeddings
            total_tokens = sum(self.count_tokens(text) for text in texts)
            
            self.logger.log_ai_request(
                model=self.ai_config.embedding_model,
                provider="openai_embeddings",
                tokens_used=total_tokens,
                duration_seconds=duration,
                embeddings_count=len(embeddings)
            )
            
            return embeddings
            
        except Exception as e:
            self.logger.log_error(
                e,
                "generate_embeddings",
                texts_count=len(texts)
            )
            raise
    
    async def validate_api_connection(self) -> bool:
        """Validate OpenAI API connection"""
        try:
            client = self.get_async_client()
            
            # Simple test call
            response = await client.chat.completions.create(
                model=self.ai_config.openai_model,
                messages=[{"role": "user", "content": "Test connection"}],
                max_tokens=5
            )
            
            self.logger.log_step("OpenAI API connection validated")
            return True
            
        except Exception as e:
            self.logger.log_error(e, "validate_api_connection")
            return False

# Global OpenAI manager instance
openai_manager = OpenAIManager()

def get_openai_manager() -> OpenAIManager:
    """Get the global OpenAI manager instance"""
    return openai_manager