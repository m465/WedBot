from openai import AsyncOpenAI
from .db import get_user_profile

async def generate_creative_content(user_id: str, client: AsyncOpenAI, content_type: str, tone: str = "Heartfelt", details: str = ""):
    # 1. Fetch Context to make it personalized
    profile = get_user_profile(user_id)
    style = profile.get('style', 'Traditional')
    wedding_date = profile.get('wedding_date', 'our wedding day')
    venue = profile.get('venue', 'the venue')

    # 2. Construct the Writer Prompt
    system_prompt = f"""
    You are a world-class wedding speechwriter and poet.
    
    CONTEXT:
    - Wedding Style: {style}
    - Venue: {venue}
    - Date: {wedding_date}
    
    TASK:
    Write {content_type}.
    
    TONE: {tone}
    
    SPECIFIC USER DETAILS:
    {details}
    
    INSTRUCTIONS:
    - Do not output generic introductory text like "Here is a draft". Just write the content.
    - If names are missing, use placeholders like [Partner Name].
    - Keep it engaging and aligned with the requested tone.
    """

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Write it now."}
            ],
            temperature=0.7 
        )
        
        return response.choices[0].message.content

    except Exception as e:
        return f"Error generating content: {e}"

async def draft_vendor_email(user_id: str, client: AsyncOpenAI, vendor_name: str, inquiry_type: str):

    profile = get_user_profile(user_id)
    wedding_date = profile.get('wedding_date', '[Date TBD]')
    guest_count = profile.get('guest_count', '[Guest Count TBD]')
    venue = profile.get('venue', '[Venue Name]')
    
    system_prompt = f"""
    You are a professional wedding planner assistant.
    Draft a concise, polite inquiry email to a vendor named '{vendor_name}'.
    
    USER DETAILS TO INCLUDE:
    - Wedding Date: {wedding_date}
    - Guest Count: {guest_count}
    - Venue: {venue}
    
    INQUIRY TYPE: {inquiry_type} (e.g. 'Pricing', 'Availability', 'Portfolio')
    
    INSTRUCTIONS:
    - Subject Line: Clear and specific.
    - Body: Professional, mentioning the specific date and guest count so the vendor can check availability.
    - Call to Action: Ask for a quote, a meeting, or a brochure based on the inquiry type.
    - Sign-off: Use placeholders like "[Couple's Names]".
    """

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Draft the email."}
            ],
            temperature=0.3 # Keep it professional/standard
        )
        
        return response.choices[0].message.content

    except Exception as e:
        return f"Error drafting email: {e}"        