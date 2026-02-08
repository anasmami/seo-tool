from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote, urlparse
import xml.etree.ElementTree as ET

app = Flask(__name__)
CORS(app)

# 1. TECHNICAL AUDITOR FUNCTION
def audit_site(url):
    try:
        res = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        soup = BeautifulSoup(res.text, 'html.parser')
        
        # Comprehensive Check
        audit = {
            "title": soup.title.string if soup.title else "Missing",
            "title_len": len(soup.title.string) if soup.title else 0,
            "meta_desc": soup.find('meta', attrs={'name': 'description'})['content'] if soup.find('meta', attrs={'name': 'description'}) else "Missing",
            "h1": [h.get_text().strip() for h in soup.find_all('h1')],
            "h2_count": len(soup.find_all('h2')),
            "images_no_alt": len([img for img in soup.find_all('img') if not img.get('alt')]),
            "links_internal": len([a for a in soup.find_all('a', href=True) if urlparse(url).netloc in a['href']]),
            "status_code": res.status_code
        }
        return audit
    except Exception as e:
        return {"error": str(e)}

# 2. RECURSIVE KEYWORD GENERATOR (Semrush-style)
def get_keywords(seed):
    keywords = []
    # Fetches from Google's XML Suggest API
    url = f"http://google.com/complete/search?output=toolbar&q={quote(seed)}"
    try:
        res = requests.get(url)
        root = ET.fromstring(res.content)
        for child in root.findall('toplevel/CompleteSuggestion/suggestion'):
            keywords.append(child.attrib['data'])
        return keywords
    except:
        return []

@app.route('/seo-tool', methods=['POST'])
def seo_tool():
    req_data = request.get_json()
    action = req_data.get('action')
    query = req_data.get('query')

    if action == 'audit':
        return jsonify(audit_site(query))
    elif action == 'keywords':
        return jsonify({"keywords": get_keywords(query)})
    return jsonify({"error": "Invalid Action"})

if __name__ == '__main__':
    app.run(port=5000)