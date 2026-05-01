import httpx
from typing import List, Dict, Optional

class OllamaClient:
    def __init__(self, base_url: str = "http://ollama:11434"):
        self.base_url = base_url
        self.timeout = 120.0
    
    async def generate(self, model: str, prompt: str, context: str = "") -> str:
        """Generate text using Ollama"""
        full_prompt = prompt
        if context:
            full_prompt = f"Context:\n{context}\n\nQuestion: {prompt}\n\nAnswer based on the context provided:"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": model,
                        "prompt": full_prompt,
                        "stream": False
                    }
                )
                response.raise_for_status()
                result = response.json()
                return result.get("response", "")
            except httpx.HTTPError as e:
                raise Exception(f"Ollama API error: {str(e)}")
    
    async def list_models(self) -> List[str]:
        """List available models"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                result = response.json()
                models = result.get("models", [])
                return [model["name"] for model in models]
            except httpx.HTTPError:
                # Return default models if Ollama is not available
                return ["llama3", "mistral"]
    
    async def get_model_info(self, model: str) -> Dict:
        """Get model information"""
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/api/show",
                    json={"name": model}
                )
                response.raise_for_status()
                result = response.json()
                
                # Extract context length from modelfile or use default
                context_length = 4096  # Default
                if "modelfile" in result:
                    # Parse context length from modelfile
                    for line in result["modelfile"].split("\n"):
                        if "num_ctx" in line:
                            try:
                                context_length = int(line.split()[-1])
                            except:
                                pass
                
                return {
                    "name": model,
                    "context_length": context_length,
                    "size": result.get("size", 0)
                }
            except httpx.HTTPError:
                # Return default info if model not found
                return {
                    "name": model,
                    "context_length": 4096,
                    "size": 0
                }
    
    async def health_check(self) -> bool:
        """Check if Ollama is running"""
        async with httpx.AsyncClient(timeout=5.0) as client:
            try:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
            except:
                return False
