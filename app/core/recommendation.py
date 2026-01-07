from app.core.db import supabase, get_user_profile
import json

async def find_vendors(user_id: str, category: str):

    profile = get_user_profile(user_id)
    user_style = profile.get('style', '').lower() 
    user_venue = profile.get('venue', '')
    
    print(f"Searching for {category} with style '{user_style}'...")

    # 2. Base Query: Filter by Category
    # Note: We use ilike for case-insensitive matching
    query = supabase.table("vendors").select("*").ilike("category", f"%{category}%")

    # 3. Apply Filters (Simulating 'Smart' Matching)
    # In a real app, you might filter by location too, but we keep it open for demo
    response = query.execute()
    all_vendors = response.data

    if not all_vendors:
        return f"No vendors found for category '{category}'."

    # 4. Python-side Ranking (The 'Recommendation Engine')
    # We score vendors based on if their tags match the user's style
    scored_vendors = []
    for v in all_vendors:
        score = 0
        tags = [t.lower() for t in v.get('style_tags', [])]
        
        # Point for Style Match
        if user_style in tags:
            score += 2
        elif user_style in v.get('description', '').lower():
            score += 1
            
        scored_vendors.append((score, v))

    # Sort by score (Highest match first)
    scored_vendors.sort(key=lambda x: x[0], reverse=True)

    # 5. Format Output for AI
    # We return the top 3 matches
    top_matches = [item[1] for item in scored_vendors[:3]]
    
    result_text = f"Found {len(top_matches)} matches for '{category}' (Style: {user_style}):\n"
    for v in top_matches:
        result_text += f"- {v['name']} (${v['min_price']}): {v['description']} [Tags: {', '.join(v['style_tags'])}]\n"
        
    return result_text
