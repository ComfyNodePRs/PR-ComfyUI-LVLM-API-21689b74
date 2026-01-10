import base64
import numpy as np
from PIL import Image
import io as pyio
from openai import OpenAI

class LLM_VLM_API:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "base_url": ("STRING", {"default": ""}),
                "api_key": ("STRING", {"default": ""}),
                "model": ("STRING", {"default": ""}),
            },
            "optional": {
                "temperature": ("FLOAT", {"forceInput": True}),
                "max_tokens": ("INT", {"forceInput": True}),
                "image": ("IMAGE",),
                "system prompt": ("STRING", {"forceInput": True}),
                "text": ("STRING", {"forceInput": True}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("response",)
    FUNCTION = "execute"
    CATEGORY = "LLM(VLM) API"

    def execute(self, base_url, api_key, model, **kwargs):
        system_prompt = kwargs.get("system prompt", None)
        image = kwargs.get("image", None)
        text = kwargs.get("text", None)
        temperature = kwargs.get("temperature", None)
        max_tokens = kwargs.get("max_tokens", None)

        if not text and image is None:
            return ("Error: No text or image provided.",)

        content = []
        if text:
            content.append({"type": "text", "text": text})

        if image is not None:
            img_np = (image[0].cpu().numpy() * 255).astype(np.uint8)
            pil_img = Image.fromarray(img_np)
            buf = pyio.BytesIO()
            pil_img.save(buf, format="PNG")
            img_b64 = base64.b64encode(buf.getvalue()).decode()
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{img_b64}"}
            })

        client = OpenAI(api_key=api_key, base_url=base_url)

        api_params = {
            "model": model,
            "messages": []
        }
        
        if temperature is not None:
            api_params["temperature"] = temperature
        if max_tokens is not None:
            api_params["max_tokens"] = max_tokens

        try:
            if system_prompt:
                api_params["messages"].append({"role": "system", "content": system_prompt})
            
            api_params["messages"].append({"role": "user", "content": content})

            resp = client.chat.completions.create(**api_params)
            result = resp.choices[0].message.content
        except Exception as e:
            result = str(e)

        return (result,)

class LLM_VLM_Prompt:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": ""}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text",)
    FUNCTION = "execute"
    CATEGORY = "LLM(VLM) API"

    def execute(self, prompt):
        return (prompt,)