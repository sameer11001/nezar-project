from dataclasses import dataclass
from fastapi import Request
import hashlib

from app.core.utils.enums.device_type import DeviceTypeEnum

@dataclass
class DeviceInfo:
    device_signature: str
    device_name: str
    device_type: DeviceTypeEnum
    ip_address: str
    user_agent: str

class DeviceHelper:
    @staticmethod
    def extract_device_info(request: Request) -> DeviceInfo:
        user_agent = request.headers.get("user-agent", "Unknown")
        ip_address = request.client.host if request.client else "Unknown"
        
        fingerprint_data = f"{user_agent}_{ip_address}"
        device_signature = hashlib.sha256(
            fingerprint_data.encode()
        ).hexdigest()[:32]
        
        device_type: DeviceTypeEnum = DeviceTypeEnum.WEB
        device_name = "Web Browser"
        
        ua_lower = user_agent.lower()
        if "mobile" in ua_lower or "android" in ua_lower:
            device_type = DeviceTypeEnum.MOBILE_ANDROID
            device_name = "Android Device"
        elif "iphone" in ua_lower or "ipad"  in ua_lower or "ios" in ua_lower: 
            device_type = DeviceTypeEnum.MOBILE_IOS
            device_name = "iOS Device"
        elif "chrome" in ua_lower:
            device_type = DeviceTypeEnum.CHROME
        elif "firefox" in ua_lower:
            device_type = DeviceTypeEnum.FIREFOX
        elif "safari" in ua_lower:
            device_type = DeviceTypeEnum.SAFARI
        
        return DeviceInfo(
            device_signature=device_signature,
            device_name=device_name,
            device_type=device_type,
            ip_address=ip_address,
            user_agent=user_agent
        )