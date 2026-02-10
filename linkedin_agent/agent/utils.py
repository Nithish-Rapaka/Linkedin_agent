import requests

# ---------- AI CONTENT GENERATION ----------
import requests

def generate_ai_content(prompt):
    GROQ_API_KEY = "api_key"  # make sure this is correct

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(url, headers=headers, json=payload)

    try:
        data = response.json()
    except Exception:
        raise Exception("Groq API did not return JSON")

    # 🔍 DEBUG PRINT (VERY IMPORTANT)
    print("GROQ RESPONSE:", data)

    # ❌ Handle error responses safely
    if "choices" not in data:
        error_msg = data.get("error", {}).get("message", "Unknown Groq error")
        raise Exception(f"Groq API Error: {error_msg}")

    return data["choices"][0]["message"]["content"]

# ---------- LINKEDIN IMAGE HELPERS ----------
def register_image_upload(access_token, linkedin_id):
    url = "https://api.linkedin.com/v2/assets?action=registerUpload"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    payload = {
        "registerUploadRequest": {
            "recipes": ["urn:li:digitalmediaRecipe:feedshare-image"],
            "owner": f"urn:li:person:{linkedin_id}",
            "serviceRelationships": [{
                "relationshipType": "OWNER",
                "identifier": "urn:li:userGeneratedContent"
            }]
        }
    }

    response = requests.post(url, headers=headers, json=payload).json()

    upload_url = response["value"]["uploadMechanism"][
        "com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"
    ]["uploadUrl"]

    asset = response["value"]["asset"]

    return upload_url,asset


def upload_image_binary(upload_url, image_file):
    headers = {
        "Content-Type": image_file.content_type
    }

    requests.put(upload_url, headers=headers, data=image_file.read())
