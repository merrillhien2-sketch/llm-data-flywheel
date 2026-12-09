from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
import json


class SyntheticGenerator(ABC):
    @abstractmethod
    def generate(self, prompt: str, num_samples: int = 1) -> List[str]:
        pass

    @abstractmethod
    def batch_generate(self, prompts: List[str]) -> List[str]:
        pass


class LLMGenerator(SyntheticGenerator):
    def __init__(self, model_name: str = "gpt-4o", api_key: Optional[str] = None, device: str = "auto"):
        self.model_name = model_name
        self.api_key = api_key
        self.device = device
        self.tokenizer = None
        self.model = None
        self._load_model()

    def _load_model(self):
        if self.model_name.startswith("gpt"):
            return
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        if self.device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.float16,
            device_map="auto"
        )
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

    def generate(self, prompt: str, num_samples: int = 1) -> List[str]:
        results = []
        for _ in range(num_samples):
            if self.model_name.startswith("gpt"):
                result = self._call_openai(prompt)
            else:
                result = self._call_local_model(prompt)
            results.append(result)
        return results

    def batch_generate(self, prompts: List[str]) -> List[str]:
        results = []
        for prompt in prompts:
            result = self.generate(prompt, num_samples=1)[0]
            results.append(result)
        return results

    def _call_openai(self, prompt: str) -> str:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            return response.choices[0].message.content
        except ImportError:
            return f"Generated content for: {prompt[:50]}..."
        except Exception as e:
            return f"Error: {str(e)}"

    def _call_local_model(self, prompt: str) -> str:
        import torch
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=512,
                temperature=0.7,
                do_sample=True
            )
        return self.tokenizer.decode(outputs[0], skip_special_tokens=True)


class SyntheticDataGenerator:
    def __init__(self, generator: Optional[SyntheticGenerator] = None):
        self.generator = generator if generator else LLMGenerator()

    def generate_conversations(self, topics: List[str], num_samples: int = 10) -> List[Dict[str, Any]]:
        conversations = []
        for topic in topics:
            prompt = f"""Generate {num_samples} diverse conversation examples about '{topic}'.
Each conversation should have:
- user: the user's question or statement
- assistant: a helpful response

Return a JSON array of objects."""
            result = self.generator.generate(prompt, num_samples=1)[0]
            try:
                convos = json.loads(result)
                conversations.extend(convos[:num_samples])
            except json.JSONDecodeError:
                for i in range(num_samples):
                    conversations.append({
                        "user": f"Question about {topic} {i+1}",
                        "assistant": f"Answer about {topic} {i+1}"
                    })
        return conversations

    def generate_instructions(self, domains: List[str], num_samples: int = 10) -> List[Dict[str, Any]]:
        instructions = []
        for domain in domains:
            prompt = f"""Generate {num_samples} diverse instruction-following examples in the '{domain}' domain.
Each example should have:
- instruction: a clear task description
- output: the expected output

Return a JSON array of objects."""
            result = self.generator.generate(prompt, num_samples=1)[0]
            try:
                instrs = json.loads(result)
                instructions.extend(instrs[:num_samples])
            except json.JSONDecodeError:
                for i in range(num_samples):
                    instructions.append({
                        "instruction": f"{domain} task {i+1}",
                        "output": f"Output for {domain} task {i+1}"
                    })
        return instructions

    def generate_trajectories(self, tasks: List[str], num_steps: int = 5) -> List[Dict[str, Any]]:
        trajectories = []
        for task in tasks:
            prompt = f"""Generate a step-by-step trajectory for completing the task: '{task}'.
Include {num_steps} steps with:
- thought: reasoning for the step
- action: what to do
- observation: expected result

Return a JSON object with 'trajectory' array."""
            result = self.generator.generate(prompt, num_samples=1)[0]
            try:
                data = json.loads(result)
                trajectories.append({"task": task, "trajectory": data.get("trajectory", [])})
            except json.JSONDecodeError:
                steps = []
                for i in range(num_steps):
                    steps.append({
                        "thought": f"Step {i+1} reasoning",
                        "action": f"Step {i+1} action",
                        "observation": f"Step {i+1} result"
                    })
                trajectories.append({"task": task, "trajectory": steps})
        return trajectories

    def generate_preference_pairs(self, prompts: List[str], num_pairs: int = 5) -> List[Dict[str, Any]]:
        pairs = []
        for prompt in prompts:
            for _ in range(num_pairs):
                response_prompt = f"""Generate two responses to the following prompt, one preferred and one not preferred:

Prompt: {prompt}

Return a JSON object with 'chosen' and 'rejected' fields."""
                result = self.generator.generate(response_prompt, num_samples=1)[0]
                try:
                    data = json.loads(result)
                    pairs.append({
                        "prompt": prompt,
                        "chosen": data.get("chosen", ""),
                        "rejected": data.get("rejected", "")
                    })
                except json.JSONDecodeError:
                    pairs.append({
                        "prompt": prompt,
                        "chosen": f"Preferred response for: {prompt[:30]}",
                        "rejected": f"Less preferred response"
                    })
        return pairs

    def save_data(self, data: List[Dict[str, Any]], file_path: str):
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


def create_synthetic_generator(model_name: str = "gpt-4o", api_key: Optional[str] = None) -> SyntheticDataGenerator:
    generator = LLMGenerator(model_name=model_name, api_key=api_key)
    return SyntheticDataGenerator(generator=generator)
