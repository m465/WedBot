wedding_tools = [
    {
        "type": "function",
        "function": {
            "name": "update_wedding_details",
            "description": "Extracts and saves wedding details to the user's profile. Use this whenever the user mentions their budget, date, venue, guest count, or style.",
            "parameters": {
                "type": "object",
                "properties": {
                    "budget": {
                        "type": "number",
                        "description": "The total budget for the wedding in USD (e.g. 5000)"
                    },
                    "wedding_date": {
                        "type": "string",
                        "description": "The date of the wedding in YYYY-MM-DD format"
                    },
                    "guest_count": {
                        "type": "integer",
                        "description": "Number of guests invited"
                    },
                    "venue": {
                        "type": "string",
                        "description": "The name or type of venue (e.g. 'Beach', 'Grand Hotel')"
                    },
                    "style": {
                        "type": "string",
                        "description": "The theme or style (e.g. 'Rustic', 'Modern', 'Boho')"
                    }
                },
                "required": [] # No field is strictly required, update what you find
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "edit_timeline",
            "description": "Updates a specific event in the wedding timeline. Use this when the user says 'Change ceremony to 4pm', 'switch cake cutting with dance(it will switch the event's time, if there's one event out of them in the DATABASE, then it will replace it with the new event)', or 'Move cake cutting to 8:30'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "time": {
                        "type": "string",
                        "description": "The time of the event (e.g. '16:00' or '4:00 PM')"
                    },
                    "new_event_name": {
                        "type": "string",
                        "description": "The new name or description of the event"
                    }
                },
                "required": ["time", "new_event_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_budget_category",
            "description": "Updates the estimated cost for a specific wedding budget category. Use when user says 'Change flowers to $500' or 'Set venue budget to 5000'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "The category name (e.g. 'Flowers', 'Venue', 'Catering')"
                    },
                    "amount": {
                        "type": "number",
                        "description": "The new dollar amount (e.g. 500)"
                    }
                },
                "required": ["category", "amount"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_todo_task",
            "description": "Adds a new item to the user's wedding to-do list. Use when user says 'Remind me to call mom' or 'Add buy shoes to list'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string", 
                        "description": "The task description (e.g. 'Call Florist')"
                    }
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mark_task_complete",
            "description": "Marks a task as done. Use when user says 'I booked the venue' or 'Mark flowers as done'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_name": {
                        "type": "string", 
                        "description": "A keyword or name of the task to complete (e.g. 'Venue')"
                    }
                },
                "required": ["task_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "recommend_vendors",
            "description": "Searches for vendors based on category and user preferences. Use when user says 'Find me a photographer' or 'I need a venue'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "The type of vendor (e.g. 'Photographer', 'Venue', 'Florist', 'DJ')"
                    }
                },
                "required": ["category"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_to_shortlist",
            "description": "Saves a vendor to the user's shortlist. Use when user says 'Save this vendor' or 'Add Sunset Barns to my list'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "vendor_name": { "type": "string" }
                },
                "required": ["vendor_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_shortlist",
            "description": "Compares vendors specifically from the user's saved shortlist. Use when user says 'Compare my vendors', 'Which of my saved venues is better?', or 'Show my shortlist'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string", 
                        "description": "Optional category to filter by (e.g. 'Venue', 'Photographer'). If omitted, compares everything."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "remove_from_shortlist",
            "description": "Removes a vendor from the user's saved shortlist. Use when user says 'Remove Sunset Barns' or 'I don't like that vendor anymore'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "vendor_name": {
                        "type": "string",
                        "description": "The name of the vendor to remove"
                    }
                },
                "required": ["vendor_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_wedding_content",
            "description": "Generates creative text content like vows, speeches, thank-you notes, or programs. Use when user says 'Write my vows' or 'Draft a speech'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "content_type": {
                        "type": "string",
                        "description": "The specific thing to write (e.g. 'Wedding Vows', 'Best Man Speech', 'Thank you note to guests', 'Ceremony Program')"
                    },
                    "tone": {
                        "type": "string",
                        "description": "The desired mood (e.g. 'Funny', 'Romantic', 'Formal', 'Short'). Defaults to 'Heartfelt' if not specified."
                    },
                    "details": {
                        "type": "string",
                        "description": "Any specific stories, names, or details the user mentioned (e.g. 'Mention we met at a coffee shop')."
                    }
                },
                "required": ["content_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "draft_vendor_email",
            "description": "Drafts a professional email inquiry to a specific vendor. Use when user says 'Email Sunset Barns for a quote' or 'Ask the photographer about packages'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "vendor_name": {
                        "type": "string",
                        "description": "The name of the vendor (e.g. 'Sunset Barns')"
                    },
                    "inquiry_type": {
                        "type": "string",
                        "description": "What to ask about (e.g. 'Pricing', 'Availability', 'Full Package Details')"
                    }
                },
                "required": ["vendor_name", "inquiry_type"]
            }
        }
    }
]