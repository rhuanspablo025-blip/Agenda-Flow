import httpx

from app.config import get_settings


async def send_whatsapp_message(phone: str, message: str) -> bool:
    settings = get_settings()
    if not all([settings.zapi_instance_id, settings.zapi_token, settings.zapi_client_token]):
        return False

    url = f"{settings.zapi_base_url}/instances/{settings.zapi_instance_id}/token/{settings.zapi_token}/send-text"
    headers = {"Client-Token": settings.zapi_client_token}
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(url, json={"phone": phone, "message": message}, headers=headers)
        response.raise_for_status()
    return True