import json
from app.core.db import supabase

async def add_to_shortlist(user_id: str, vendor_name: str):
    """
    Finds a vendor by name and adds them to the user's shortlist.
    """
    # 1. Find Vendor ID based on Name (Fuzzy Match)
    # We search the global vendors table first
    res = supabase.table("vendors").select("id, name").ilike("name", f"%{vendor_name}%").execute()
    
    if not res.data:
        return f"❌ I couldn't find a vendor named '{vendor_name}'. Please check the name."
    
    vendor = res.data[0] # Take first match
    
    # 2. Add to Shortlist
    try:
        supabase.table("vendor_shortlist").insert({
            "user_id": user_id,
            "vendor_id": vendor['id']
        }).execute()
        return f"✅ Saved **{vendor['name']}** to your shortlist."
    except Exception as e:
        # Likely a duplicate error due to the unique constraint
        return f"ℹ️ **{vendor['name']}** is already in your shortlist."

async def remove_from_shortlist(user_id: str, vendor_name: str):
    """
    Removes a vendor from the shortlist.
    """
    # 1. Find Vendor ID
    res = supabase.table("vendors").select("id").ilike("name", f"%{vendor_name}%").execute()
    if not res.data:
        return "Vendor not found."
        
    vendor_id = res.data[0]['id']
    
    # 2. Delete
    supabase.table("vendor_shortlist").delete()\
        .eq("user_id", user_id)\
        .eq("vendor_id", vendor_id)\
        .execute()
        
    return f"🗑️ Removed {vendor_name} from your shortlist."

async def get_shortlist_comparison_data(user_id: str, category: str = None):
    """
    Fetches FULL details of ONLY the shortlisted vendors.
    Optionally filters by category (e.g. only compare my Venues).
    """
    # 1. Get Shortlisted Vendor IDs
    shortlist_res = supabase.table("vendor_shortlist").select("vendor_id").eq("user_id", user_id).execute()
    print(shortlist_res.data)
    if not shortlist_res.data:
        return "Your shortlist is empty."
        
    vendor_ids = [item['vendor_id'] for item in shortlist_res.data]
    
    # 2. Fetch Details from Vendors Table
    query = supabase.table("vendors").select("*").in_("id", vendor_ids)
    
    if category:
        # If user says "Compare my Venues", filter by category
        query = query.ilike("category", f"%{category}%")
        
    vendors_res = query.execute()
    vendors = vendors_res.data
    
    if not vendors:
        return f"You have no {category or 'vendors'} in your shortlist to compare."

    # 3. Format for AI
    summary_data = []
    for v in vendors:
        summary_data.append({
            "Name": v['name'],
            "Price": f"{v['price_range']} (Min: ${v['min_price']})",
            "Location": v['location'],
            "Style": ", ".join(v['style_tags']),
            "Pros/Highlights": v['description']
        })
        
    return json.dumps(summary_data, indent=2)