"""
Day 1: Raw Ollama API Client
Using httpx (not requests) — async-ready from day 0.
This is what FastAPI docs recommend for external HTTP calls.
"""

import httpx
import json
import time
import os
from typing import Optional, Dict, Any
from pydantic import BaseModel


class OllamaResponse(BaseModel):
    """Structured response from Ollama API."""
    model: str
    response: str
    done: bool
    total_duration: Optional[float] = None
    load_duration: Optional[float] = None
    prompt_eval_count: Optional[int] = None
    eval_count: Optional[int] = None
    eval_duration: Optional[float] = None
    
    @property
    def tokens_per_second(self) -> Optional[float]:
        """Calculate generation speed."""
        if self.eval_count and self.eval_duration and self.eval_duration > 0:
            return self.eval_count / (self.eval_duration / 1e9)
        return None


class OllamaClient:
    """
    Raw Ollama client using httpx.
    Supports both sync and async patterns for FastAPI compatibility.
    """
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url.rstrip('/')
        self.generate_url = f"{self.base_url}/api/generate"
        self.chat_url = f"{self.base_url}/api/chat"
        # httpx.Client has the same API as requests.Session but is async-ready
        self.client = httpx.Client(timeout=120.0)
        
    def generate(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        top_p: float = 0.9,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        format_schema: Optional[Dict[str, Any]] = None,
    ) -> OllamaResponse:
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": temperature,
                "top_p": top_p,
            }
        }
        
        if system:
            payload["system"] = system
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens
        if format_schema:
            payload["format"] = format_schema
            
        # httpx.post() has the same signature as requests.post()
        response = self.client.post(self.generate_url, json=payload)
        response.raise_for_status()
        
        data = response.json()
        return OllamaResponse(**data)
    
    def chat(
        self,
        model: str,
        messages: list,
        temperature: float = 0.7,
        stream: bool = False,
    ) -> Dict[str, Any]:
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "options": {"temperature": temperature},
        }
        response = self.client.post(self.chat_url, json=payload)
        response.raise_for_status()
        return response.json()
    
    def list_models(self) -> list:
        response = self.client.get(f"{self.base_url}/api/tags")
        response.raise_for_status()
        return response.json().get("models", [])
    
    def close(self):
        """Always close the client when done."""
        self.client.close()


def benchmark_models():
    client = OllamaClient()
    try:
        test_prompt = (
            "Explain what a RAG (Retrieval-Augmented Generation) pipeline is, "
            "including its main components, in exactly 3 sentences."
        )
        
        models = {
            "gemma3:1b": "FAST — Development, testing, quick iterations",
            "phi4-mini": "STRONG — Final generation, reasoning, evaluation",
        }
        
        results = []
        
        print("=" * 70)
        print("DAY 1: MODEL BENCHMARK (httpx + Pydantic v2)")
        print("=" * 70)
        
        for model, description in models.items():
            print(f"\n{'='*70}")
            print(f"Testing: {model}")
            print(f"Role:  {description}")
            print(f"{'='*70}")
            
            try:
                start = time.time()
                result = client.generate(
                    model=model,
                    prompt=test_prompt,
                    system="You are a helpful AI engineering tutor. Be concise and accurate.",
                    temperature=0.3,
                    max_tokens=200,
                )
                wall_time = time.time() - start
                
                print(f"Response:\n{result.response}\n")
                print(f"Tokens generated:    {result.eval_count}")
                print(f"Generation speed:    {result.tokens_per_second:.1f} tok/s" if result.tokens_per_second else "Generation speed:    N/A")
                print(f"Wall clock time:     {wall_time:.2f}s")
                
                results.append({
                    "model": model,
                    "description": description,
                    "response": result.response,
                    "tokens": result.eval_count,
                    "tokens_per_second": result.tokens_per_second,
                    "wall_time_seconds": wall_time,
                    "success": True,
                })
                
            except Exception as e:
                print(f"ERROR: {e}")
                results.append({
                    "model": model,
                    "description": description,
                    "error": str(e),
                    "success": False,
                })
        
        os.makedirs("data", exist_ok=True)
        with open("data/day1_benchmark.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n{'='*70}")
        print("Benchmark complete. Results saved to data/day1_benchmark.json")
        print(f"{'='*70}")
        
    finally:
        client.close()


if __name__ == "__main__":
    benchmark_models()