from slugify import slugify
import uuid

def generate_slug(text: str, append_uuid: bool = False) -> str:
    base_slug = slugify(text)
    if append_uuid:
        short_uuid = str(uuid.uuid4())[:8]
        return f"{base_slug}-{short_uuid}"
    return base_slug
