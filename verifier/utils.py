import requests
import json
from decouple import config

def search_web_evidence(query):
    # Get a free key at serper.dev
    api_key = config('SERPER_API_KEY') 
    url = "https://google.serper.dev/search"
    
    payload = json.dumps({"q": query})
    headers = {
        'X-API-KEY': api_key,
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(url, headers=headers, data=payload)
        results = response.json()
        
        # Combine snippets from the top 3-4 news results
        evidence = ""
        for result in results.get('organic', [])[:4]:
            evidence += f"Source ({result['link']}): {result['snippet']}\n\n"
        
        return evidence if evidence else "No web results found."
    except Exception as e:
        return f"Search Error: {str(e)}"