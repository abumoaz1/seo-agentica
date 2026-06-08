"""
Day 2: Structured Output Mastery
Using Pydantic v2 + Ollama JSON Schema mode.
This guarantees 100% schema compliance — no regex hacks.
"""

import httpx
import json
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ValidationError
from enum import Enum


class RAGComponent(BaseModel):
    """A single component of a RAG pipeline."""
    name: str = Field(description="Name of the component, e.g., 'Vector Database'")
    purpose: str = Field(description="What this component does in one sentence")
    input_type: str = Field(description="What data goes into this component")
    output_type: str = Field(description="What data comes out of this component")


class RAGPipelineAnalysis(BaseModel):
    """
    Structured analysis of a RAG pipeline.
    This schema forces the model to think in structured components.
    """
    pipeline_name: str = Field(description="A short name for this pipeline")
    description: str = Field(description="One-sentence summary of how RAG works")
    components: List[RAGComponent] = Field(
        min_length=3,
        max_length=6,
        description="Core components of the RAG pipeline"
    )
    data_flow: List[str] = Field(
        description="Ordered list showing how data moves through components"
    )
    challenges: List[str] = Field(
        min_length=2,
        description="Key engineering challenges when building this pipeline"
    )
    confidence_score: float = Field(
        ge=0.0, le=1.0,
        description="Model's confidence in this analysis (0.0 to 1.0)"
    )


class StructuredOllamaClient:
    """
    Ollama client with guaranteed structured output.
    Uses JSON Schema mode (not just json_object) for 100% compliance.
    """
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url.rstrip('/')
        self.generate_url = f"{self.base_url}/api/generate"
        self.client = httpx.Client(timeout=120.0)
    
    def generate_structured(
        self,
        model: str,
        prompt: str,
        output_schema: type[BaseModel],
        system: Optional[str] = None,
        temperature: float = 0.3,  # Lower temp for structured output
        max_retries: int = 2,
    ) -> BaseModel:
        """
        Generate structured output guaranteed to match the Pydantic schema.
        
        Args:
            model: Ollama model name
            prompt: User prompt
            output_schema: Pydantic v2 model class defining the expected output
            system: System prompt
            temperature: Use LOW (0.1-0.3) for structured tasks
            max_retries: Retry on validation failure
        
        Returns:
            Instance of output_schema, fully validated
        """
        # Pydantic v2: model_json_schema() generates JSON Schema
        schema = output_schema.model_json_schema()
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "format": schema,  # Ollama JSON Schema mode — not just "json"
            "options": {
                "temperature": temperature,
                "top_p": 0.9,
                "num_predict": 800,
            }
        }
        
        if system:
            payload["system"] = system
        
        last_error = None
        for attempt in range(max_retries + 1):
            try:
                response = self.client.post(self.generate_url, json=payload)
                response.raise_for_status()
                data = response.json()
                
                raw_text = data["response"].strip()
                
                # Ollama with JSON Schema should return valid JSON directly
                # But sometimes there's markdown wrapping — clean it
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:]
                if raw_text.startswith("```"):
                    raw_text = raw_text[3:]
                if raw_text.endswith("```"):
                    raw_text = raw_text[:-3]
                raw_text = raw_text.strip()
                
                # Parse and validate with Pydantic v2
                parsed = output_schema.model_validate_json(raw_text)
                return parsed
                
            except (ValidationError, json.JSONDecodeError) as e:
                last_error = e
                if attempt < max_retries:
                    # Slightly raise temp on retry to break deterministic loops
                    payload["options"]["temperature"] += 0.1
                    continue
                else:
                    raise RuntimeError(
                        f"Failed to generate valid structured output after {max_retries + 1} attempts.\n"
                        f"Last raw response: {raw_text[:500]}\n"
                        f"Error: {last_error}"
                    )
    
    def close(self):
        self.client.close()


def test_structured_output():
    """
    Day 2 Test: Run 10 structured extractions and measure schema compliance.
    """
    client = StructuredOllamaClient()
    
    prompt = """
    Analyze a standard Retrieval-Augmented Generation (RAG) pipeline.
    Identify the core components, how data flows between them, and key engineering challenges.
    Be specific and technical — this is for an AI engineering interview.
    """
    
    system = """You are a senior AI engineer explaining RAG architecture.
    Always respond using the exact JSON schema provided.
    Be precise, technical, and thorough."""
    
    # Test both models
    models = ["gemma3:1b", "phi4-mini"]
    results = []
    
    print("=" * 70)
    print("DAY 2: STRUCTURED OUTPUT COMPLIANCE TEST")
    print("=" * 70)
    
    for model in models:
        print(f"\n{'='*70}")
        print(f"Testing: {model}")
        print(f"{'='*70}")
        
        successes = 0
        failures = 0
        outputs = []
        
        for i in range(5):  # 5 runs per model
            try:
                result = client.generate_structured(
                    model=model,
                    prompt=prompt,
                    output_schema=RAGPipelineAnalysis,
                    system=system,
                    temperature=0.2,
                )
                successes += 1
                outputs.append({
                    "run": i + 1,
                    "components_count": len(result.components),
                    "challenges_count": len(result.challenges),
                    "confidence": result.confidence_score,
                    "component_names": [c.name for c in result.components],
                })
                print(f"  Run {i+1}: ✅ {len(result.components)} components, confidence={result.confidence_score:.2f}")
                
            except Exception as e:
                failures += 1
                outputs.append({"run": i + 1, "error": str(e)[:100]})
                print(f"  Run {i+1}: ❌ {str(e)[:80]}")
        
        compliance_rate = successes / (successes + failures) * 100
        results.append({
            "model": model,
            "successes": successes,
            "failures": failures,
            "compliance_rate": compliance_rate,
            "outputs": outputs,
        })
        
        print(f"\n  Compliance Rate: {compliance_rate:.0f}% ({successes}/{successes+failures})")
    
    # Save results
    import os
    os.makedirs("data", exist_ok=True)
    with open("data/day2_structured_output.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print("Day 2 complete. Results saved to data/day2_structured_output.json")
    print(f"{'='*70}")
    
    client.close()
    return results


def compare_json_modes():
    """
    Compare JSON Schema mode vs simple JSON mode.
    JSON Schema mode (what we use) has higher compliance.
    """
    client = httpx.Client(timeout=30.0)
    
    prompt = "List 3 RAG pipeline components as JSON with keys: name, purpose"
    
    # Mode 1: Simple JSON mode (just asks for JSON, no schema enforcement)
    payload_simple = {
        "model": "gemma3:1b",
        "prompt": prompt + "\nRespond with valid JSON only.",
        "stream": False,
        "format": "json",  # Ollama JSON mode — no schema validation
    }
    
    # Mode 2: JSON Schema mode (our structured approach)
    schema = {
        "type": "object",
        "properties": {
            "components": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "purpose": {"type": "string"}
                    },
                    "required": ["name", "purpose"]
                }
            }
        },
        "required": ["components"]
    }
    
    payload_schema = {
        "model": "gemma3:1b",
        "prompt": prompt,
        "stream": False,
        "format": schema,
    }
    
    print("\n" + "=" * 70)
    print("COMPARISON: JSON Mode vs JSON Schema Mode")
    print("=" * 70)
    
    # Test simple mode
    r1 = client.post("http://localhost:11434/api/generate", json=payload_simple)
    text1 = r1.json()["response"].strip()
    print(f"\nSimple 'json' mode:\n{text1[:200]}...")
    
    # Test schema mode
    r2 = client.post("http://localhost:11434/api/generate", json=payload_schema)
    text2 = r2.json()["response"].strip()
    print(f"\nJSON Schema mode:\n{text2[:200]}...")
    
    # Validate schema mode output
    try:
        parsed = json.loads(text2)
        print(f"\nSchema mode validation: ✅ Parsed successfully")
        print(f"Components found: {len(parsed.get('components', []))}")
    except json.JSONDecodeError:
        print(f"\nSchema mode validation: ❌ Invalid JSON")
    
    client.close()


if __name__ == "__main__":
    test_structured_output()
    compare_json_modes()