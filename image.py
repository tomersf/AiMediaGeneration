"""Generate images through an OpenAI-style image Endpoint."""
import base64
import time

from common import request

MODEL = "Efficient-Large-Model/Sana_1600M_1024px_diffusers"


class ImageGenerator:
    def __init__(self, endpoint, token):
        self.endpoint = endpoint
        self.token = token
        self.last_s = None

    def generate_image(self, prompt, *, out, seed):
        body = {
            "model": MODEL,
            "prompt": prompt,
            "seed": seed,
            "size": "512x512",
            "n": 1,
            "response_format": "b64_json",
            "num_inference_steps": 20,
            "guidance_scale": 4.5,
            "negative_prompt": "",
        }
        start = time.perf_counter()
        payload = request(self.endpoint, self.token, "/v1/images/generations", body, timeout=300)
        self.last_s = time.perf_counter() - start
        print(f"Generated in {self.last_s:.1f} s")
        out.write_bytes(base64.b64decode(payload["data"][0]["b64_json"]))
        return out.resolve()
