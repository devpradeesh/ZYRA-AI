# Backend/ImageGeneration.py

import replicate
import os
from dotenv import load_dotenv
from PIL import Image
import requests
from io import BytesIO

load_dotenv()

replicate_client = replicate.Client(api_token=os.getenv("REPLICATE_API_TOKEN"))


def GenerateImage(prompt: str):
    try:
        print("Generating image for:", prompt)

        output = replicate_client.run(
            "black-forest-labs/flux-dev",
            input={"prompt": prompt, "width": 1024, "height": 1024},
        )

        image_url = output[0]
        response = requests.get(image_url)

        if response.status_code == 200:
            image = Image.open(BytesIO(response.content))
            file_path = f"Data/{prompt.replace(' ', '_')}.png"
            image.save(file_path)
            image.show()
            return file_path
        else:
            print("Image download failed.")
            return None

    except Exception as e:
        print("Image generation error:", e)
        return None
