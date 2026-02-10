import requests
from django.shortcuts import render, redirect
from urllib.parse import urlencode
from .utils import generate_ai_content, register_image_upload, upload_image_binary


def index(request):
    return render(request, "agent/index.html")


def linkedin_login(request):
    request.session['client_id'] = request.POST['client_id']
    request.session['client_secret'] = request.POST['client_secret']

    params = {
        "response_type": "code",
        "client_id": request.session['client_id'],
        "redirect_uri": "http://127.0.0.1:8000/link/linkedin/callback",
        "scope": "openid profile w_member_social email",
        "state": "123456"
    }

    url = "https://www.linkedin.com/oauth/v2/authorization?" + urlencode(params)
    return redirect(url)


def linkedin_callback(request):
    code = request.GET.get('code')

    token_url = "https://www.linkedin.com/oauth/v2/accessToken"

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": "http://127.0.0.1:8000/link/linkedin/callback",
        "client_id": request.session['client_id'],
        "client_secret": request.session['client_secret'],
    }

    response = requests.post(token_url, data=data).json()
    request.session['access_token'] = response['access_token']

    return redirect('content')


def content_page(request):
    headers = {
        "Authorization": f"Bearer {request.session['access_token']}"
    }

    profile = requests.get(
        "https://api.linkedin.com/v2/userinfo",
        headers=headers
    ).json()

    request.session['linkedin_id'] = profile.get('sub')

    return render(
        request,
        "agent/content.html",
        {
            "profile": profile
        }
    )


def post_to_linkedin(request):
    content = request.POST.get("content")
    image = request.FILES.get("image")

    # -------- AI Preview --------
    if request.POST.get("action") == "ai":
        ai_content = generate_ai_content(content)
        return render(request, "agent/review.html", {
            "content": ai_content
        })

    access_token = request.session['access_token']
    linkedin_id = request.session['linkedin_id']

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0"
    }

    # -------- SHARE CONTENT --------
    share_content = {
        "shareCommentary": {
            "text": content
        },
        "shareMediaCategory": "NONE"
    }

    # -------- IMAGE FLOW --------
    if image:
        upload_url, asset = register_image_upload(access_token, linkedin_id)
        upload_image_binary(upload_url, image)

        share_content["shareMediaCategory"] = "IMAGE"
        share_content["media"] = [{
            "status": "READY",
            "media": asset
        }]

    # -------- FINAL PAYLOAD --------
    payload = {
        "author": f"urn:li:person:{linkedin_id}",
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": share_content
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    }

    response = requests.post(
        "https://api.linkedin.com/v2/ugcPosts",
        headers=headers,
        json=payload
    )

    # -------- DEBUG OUTPUT --------
    print("LinkedIn Status:", response.status_code)
    print("LinkedIn Body:", response.text)

    if response.status_code == 201:
        return render(request, "agent/success.html")
    else:
        return render(request, "agent/error.html", {
            "error": response.text
        })