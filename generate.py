from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from datetime import datetime
import os
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
import re
import json
import html

load_dotenv()

@tool
def search_genshin_wiki(query: str) -> str:
    """
    Search the official Genshin Impact Fandom Wiki for canonical information.
    Best for: character lore, game mechanics, quest details, world information.
    Input should be a specific topic or character name.
    """
    try:
        print(f"\n🔍 Wiki Search: {query}")
        
        # Try direct page first
        formatted_query = query.replace(' ', '_')
        direct_url = f"https://genshin-impact.fandom.com/wiki/{formatted_query}"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        print(f"   Trying direct URL: {direct_url[:80]}...")
        response = requests.get(direct_url, headers=headers, timeout=10)
        
        # If direct page doesn't work, try search
        if response.status_code != 200:
            print(f"   Direct page not found, trying search...")
            search_url = f"https://genshin-impact.fandom.com/wiki/Special:Search?query={quote(query)}"
            response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 'aside']):
                element.decompose()
            
            # Try to get main content
            content_area = soup.find('div', {'class': 'mw-parser-output'})
            
            if content_area:
                # Extract meaningful content with structure
                content_parts = []
                
                # Get page title
                page_title = soup.find('h1', {'class': 'page-header__title'})
                if page_title:
                    content_parts.append(f"PAGE: {page_title.get_text().strip()}\n")
                
                # Extract structured content
                for elem in content_area.find_all(['h2', 'h3', 'p', 'li', 'td', 'th'], limit=60):
                    text = elem.get_text().strip()
                    if len(text) > 20:
                        if elem.name in ['h2', 'h3']:
                            content_parts.append(f"\n## {text}\n")
                        else:
                            content_parts.append(text)
                
                result = '\n'.join(content_parts[:50])
                
                if result and len(result) > 100:
                    print(f"✓ Scraped {len(result)} characters from wiki")
                    return f"Wiki Content:\n{result}\n\nSource: {response.url}"
            
            # Search results
            search_results = soup.find_all('li', {'class': 'unified-search__result'}, limit=5)
            if search_results:
                results_text = []
                for result in search_results:
                    title = result.find('a', {'class': 'unified-search__result__title'})
                    snippet = result.find('p', {'class': 'unified-search__result__excerpt'})
                    if title:
                        title_text = title.get_text()
                        snippet_text = snippet.get_text() if snippet else ''
                        results_text.append(f"• {title_text}: {snippet_text}")
                
                if results_text:
                    return f"Wiki Search Results:\n" + '\n'.join(results_text) + f"\n\nSearch URL: {response.url}"
        
        print(f"✗ No content found")
        return f"No wiki information found for '{query}'."
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return f"Wiki search error: {str(e)}"

@tool
def search_game_guides(query: str) -> str:
    """
    Search Game8 and GameWith using Google Custom Search for builds, team compositions, tier lists, and strategies.
    Best for: character builds, team recommendations, current meta, weapon comparisons, Spiral Abyss info.
    Input should be what you're looking for (e.g., 'Raiden Shogun build', 'Spiral Abyss floor 12').
    """
    try:
        print(f"\n🔍 Guide Search: {query}")
        
        # Use Google Custom Search API for more reliable results
        google_api_key = os.getenv("GOOGLE_API_KEY")
        google_cse_id = os.getenv("GOOGLE_CSE_ID")
        
        if not google_api_key or not google_cse_id:
            print(f"✗ Google Custom Search not configured")
            return "Google Custom Search API credentials not configured. Please set GOOGLE_API_KEY and GOOGLE_CSE_ID in .env file."
        
        # Try multiple search variations
        search_variations = [
            f"{query} Genshin Impact",
            f"{query} Genshin",
            f"Genshin Impact {query}",
        ]
        
        found_urls = []
        
        for search_query in search_variations:
            print(f"   Trying search: {search_query}")
            
            # Search using Google Custom Search API
            search_url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': google_api_key,
                'cx': google_cse_id,
                'q': search_query,
                'num': 10
            }
            
            response = requests.get(search_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'items' in data:
                    # Filter for Game8 and GameWith URLs
                    for item in data['items']:
                        url = item['link']
                        if 'game8.co' in url or 'gamewith.net' in url or 'genshin-impact.fandom.com' in url:
                            if url not in found_urls:
                                found_urls.append(url)
                    
                    if found_urls:
                        print(f"   ✓ Found {len(found_urls)} relevant URLs")
                        break
            else:
                print(f"   ✗ Google API returned {response.status_code}")
        
        if not found_urls:
            print(f"✗ No results found after trying all variations")
            return f"No results found for '{query}'. The character/item name may be misspelled or may not exist yet. Try checking the exact spelling."
        
        print(f"✓ Found {len(found_urls)} total URLs from search")
        
        # Scrape content from the URLs
        all_content = []
        
        for idx, url in enumerate(found_urls[:5], 1):  # Scrape top 5 URLs
            try:
                print(f"   → Scraping URL {idx}: {url[:80]}...")
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                page_response = requests.get(url, headers=headers, timeout=10)
                
                if page_response.status_code == 200:
                    soup = BeautifulSoup(page_response.content, 'html.parser')
                    
                    # Remove unwanted elements
                    for element in soup(['script', 'style', 'nav', 'footer', 'aside', 'iframe']):
                        element.decompose()
                    
                    # Find main content
                    main_content = None
                    
                    if 'game8.co' in url:
                        main_content = (
                            soup.find('div', {'class': 'a-content'}) or
                            soup.find('article') or
                            soup.find('main')
                        )
                    elif 'gamewith.net' in url:
                        main_content = (
                            soup.find('div', {'class': 'w-main-content'}) or
                            soup.find('article') or
                            soup.find('main')
                        )
                    elif 'genshin-impact.fandom.com' in url:
                        main_content = soup.find('div', {'class': 'mw-parser-output'})
                    
                    if not main_content:
                        main_content = soup.find('body')
                    
                    if main_content:
                        content_parts = []
                        
                        # Get title
                        title = soup.find('h1') or soup.find('title')
                        if title:
                            content_parts.append(f"TITLE: {title.get_text().strip()}\n")
                        
                        # Get content
                        for element in main_content.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'li', 'td', 'th'], limit=150):
                            text = element.get_text().strip()
                            if len(text) > 15 and not text.startswith('Advertisement'):
                                if element.name in ['h1', 'h2', 'h3', 'h4']:
                                    content_parts.append(f"\n## {text}\n")
                                else:
                                    content_parts.append(text)
                        
                        scraped_text = '\n'.join(content_parts[:100])
                        
                        if scraped_text and len(scraped_text) > 100:
                            all_content.append(f"CONTENT FROM: {url}\n\n{scraped_text}\n\n{'='*80}\n")
                            print(f"     ✓ Scraped {len(scraped_text)} characters")
                        else:
                            print(f"     ✗ No substantial content")
                    else:
                        print(f"     ✗ Could not find main content")
                else:
                    print(f"     ✗ HTTP {page_response.status_code}")
                    
            except Exception as e:
                print(f"     ✗ Error scraping: {e}")
                continue
        
        final_content = '\n'.join(all_content)
        
        if len(final_content) > 100:
            print(f"✓ Total content: {len(final_content)} characters")
            return final_content[:10000]  # Increased limit
        else:
            return f"Could not scrape sufficient content from found URLs for '{query}'. Found URLs but content extraction failed."
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return f"Guide search error: {str(e)}"

@tool
def search_web_images(search_term: str) -> str:
    """
    Search for high-quality character/weapon/artifact images across multiple Genshin Impact websites.
    Uses relevance scoring to find the best images based on alt text and URL patterns.
    Input should be the character/weapon/artifact name (e.g., 'Raiden Shogun', 'Wolf Gravestone', 'Emblem of Severed Fate').
    Returns ranked image URLs based on relevance score.
    """
    try:
        print(f"\n🖼️  Web Image Search: {search_term}")
        
        google_api_key = os.getenv("GOOGLE_API_KEY")
        google_cse_id = os.getenv("GOOGLE_CSE_ID")
        
        if not google_api_key or not google_cse_id:
            print(f"✗ Google Custom Search not configured")
            return "Google Custom Search API credentials not configured. Please set GOOGLE_API_KEY and GOOGLE_CSE_ID in .env file."
        
        # Use Google Custom Search to find relevant pages across multiple sites
        print(f"   Searching multiple Genshin sites via Google CSE for: {search_term}...")
        
        search_url = "https://www.googleapis.com/customsearch/v1"
        
        # Search across multiple trusted Genshin sites
        search_queries = [
            f"{search_term} Genshin Impact site:genshin-impact.fandom.com",
            f"{search_term} Genshin Impact site:hoyolab.com",
            f"{search_term} Genshin Impact (site:game8.co OR site:gamewith.net)",
        ]
        
        all_urls = []
        for query in search_queries:
            params = {
                'key': google_api_key,
                'cx': google_cse_id,
                'q': query,
                'num': 3  # Get top 3 per source
            }
            
            try:
                response = requests.get(search_url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if 'items' in data:
                        all_urls.extend([item['link'] for item in data['items']])
            except Exception as e:
                print(f"   ⚠️  Error searching {query}: {e}")
                continue
        
        if not all_urls:
            print(f"✗ No pages found")
            return f"No pages found for '{search_term}'. Try checking the exact name spelling."
        
        # Remove duplicates while preserving order
        urls = list(dict.fromkeys(all_urls))
        print(f"✓ Found {len(urls)} page(s) across multiple sites")
        
        # Scrape images from found pages
        all_images = []
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        for idx, url in enumerate(urls[:3], 1):  # Check up to 3 pages
            try:
                print(f"   → Scraping page {idx}: {url[:60]}...")
                
                page_response = requests.get(url, headers=headers, timeout=10)
                
                if page_response.status_code == 200:
                    soup = BeautifulSoup(page_response.content, 'html.parser')
                    
                    search_term_lower = search_term.lower()
                    search_words = set(search_term_lower.split())
                    
                    # Extract all img tags
                    images = soup.find_all('img')
                    
                    def calculate_relevance_score(img, search_term_lower, search_words):
                        """Calculate relevance score for an image based on alt text and src URL"""
                        alt = img.get('alt', '').lower()
                        src = img.get('src', '')
                        data_src = img.get('data-src', '')
                        src_lower = (src + data_src).lower()
                        
                        score = 0
                        
                        # HIGH PRIORITY: Search term in alt or src (+5 each)
                        if search_term_lower in alt:
                            score += 5
                        if search_term_lower in src_lower:
                            score += 5
                        
                        # MEDIUM PRIORITY: Individual words match (+2 each)
                        for word in search_words:
                            if len(word) > 3:  # Only count words longer than 3 chars
                                if word in alt:
                                    score += 2
                                if word in src_lower:
                                    score += 2
                        
                        # QUALITY INDICATORS: Render, card, full, portrait (+3 each)
                        quality_terms = ['render', 'card', 'full', 'portrait', 'character', 'wish', 'gacha']
                        for term in quality_terms:
                            if term in src_lower:
                                score += 3
                                break  # Only count once
                        
                        # BONUS: Icon but not small icon (+2)
                        if 'icon' in src_lower and 'small' not in src_lower:
                            score += 2
                        
                        # PENALTIES: Low-quality indicators
                        penalty_terms = [
                            ('thumb', -5), ('thumbnail', -5), ('small', -3),
                            ('emoji', -10), ('avatar', -5), ('badge', -5),
                            ('ui', -5), ('button', -5), ('logo', -10)
                        ]
                        for term, penalty in penalty_terms:
                            if term in src_lower or term in alt:
                                score += penalty
                        
                        # Size penalty: very small dimensions in filename
                        if re.search(r'\d{1,2}x\d{1,2}', src_lower):
                            score -= 5
                        
                        return score
                    
                    # Process all images with scoring
                    for img in images:
                        # Get image URL (try multiple attributes)
                        img_url = None
                        for attr in ['src', 'data-src', 'data-original', 'data-lazy-src']:
                            img_url = img.get(attr)
                            if img_url:
                                break
                        
                        # Also check srcset
                        if not img_url:
                            srcset = img.get('srcset') or img.get('data-srcset')
                            if srcset:
                                entries = [entry.strip().split()[0] for entry in srcset.split(',')]
                                if entries:
                                    img_url = entries[-1]  # highest quality
                        
                        if not img_url:
                            continue
                        
                        # Make URL absolute
                        if img_url.startswith('//'):
                            img_url = 'https:' + img_url
                        elif img_url.startswith('/'):
                            img_url = urljoin(url, img_url)
                        
                        # Skip data URLs and very small images
                        if img_url.startswith('data:') or len(img_url) > 500:
                            continue
                        
                        # Calculate relevance score
                        score = calculate_relevance_score(img, search_term_lower, search_words)
                        
                        # Only include images with positive score
                        if score > 0:
                            all_images.append({
                                'url': img_url,
                                'alt': img.get('alt', 'No alt text'),
                                'score': score,
                                'source_page': url
                            })
                    
                    page_count = len([i for i in all_images if i['source_page'] == url])
                    print(f"      Found {page_count} images with positive relevance scores")
                    
            except Exception as e:
                print(f"      ✗ Error scraping {url[:40]}...: {e}")
                continue
        
        if not all_images:
            print(f"✗ No relevant images found")
            return f"No relevant images found for '{search_term}'. Try checking the exact name spelling."
        
        # Sort by relevance score (highest first) and remove duplicates
        all_images.sort(key=lambda x: x['score'], reverse=True)
        unique_images = []
        seen_urls = set()
        
        for img in all_images:
            if img['url'] not in seen_urls:
                unique_images.append(img)
                seen_urls.add(img['url'])
                if len(unique_images) >= 10:  # Limit to top 10 images
                    break
        
        if unique_images:
            result = f"Found {len(unique_images)} high-quality images for '{search_term}' (sorted by relevance):\n\n"
            for idx, img_data in enumerate(unique_images, 1):
                result += f"{idx}. {img_data['url']}\n"
                result += f"   Relevance Score: {img_data['score']}\n"
                result += f"   Alt: {img_data['alt'][:60]}...\n"
                result += f"   Source: {img_data['source_page'][:70]}...\n\n"
            
            print(f"✓ Returning {len(unique_images)} unique images (top score: {unique_images[0]['score']})")
            return result
        else:
            print(f"✗ No unique images found")
            return f"No unique images found for '{search_term}'."
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return f"Image search error: {str(e)}"

def clean_html_content(content: str) -> str:
    """
    Clean and unescape HTML content for proper rendering.
    Removes escape backslashes and decodes HTML entities.
    """
    if not isinstance(content, str):
        return content
    
    # Remove escape backslashes from quotes
    content = content.replace('\\"', '"')
    content = content.replace("\\'", "'")
    
    # Decode HTML entities (e.g., &quot; &amp; etc.)
    content = html.unescape(content)
    
    return content

def answer_with_agent(question: str) -> str:
    """
    Answer Genshin Impact questions using Google Gemini with search tools
    """
    current_date = datetime.now().strftime("%B %d, %Y")
    
    print(f"\n{'='*80}")
    print(f"🤖 Initializing Gemini Agent")
    print(f"{'='*80}\n")
    
    # Detect if this is a build or guide question
    question_lower = question.lower()
    is_build_or_guide = any(keyword in question_lower for keyword in ['build', 'guide', 'artifact', 'weapon', 'team'])
    
    # Model fallback order
    models_to_try = [
        "gemini-2.5-flash",
        "gemini-2.5-pro",
        "gemini-2.0-flash-exp",
        "gemma-3-27b"
    ]
    
    llm = None
    last_error = None
    
    for model_name in models_to_try:
        try:
            print(f"🔄 Trying model: {model_name}")
            llm = ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=os.getenv("GEMINI_API_KEY"),
                temperature=0.7
            )
            print(f"✅ Successfully initialized {model_name}")
            break
        except Exception as e:
            last_error = e
            print(f"⚠️ Model {model_name} failed: {str(e)}")
            if "429" in str(e) or "quota" in str(e).lower() or "resource" in str(e).lower():
                print(f"   Rate limit or quota exceeded, trying next model...")
                continue
            else:
                # For non-rate-limit errors, don't try other models
                break
    
    if llm is None:
        return f"Unable to initialize any model. Last error: {str(last_error)}"
    
    tools = [search_genshin_wiki, search_game_guides]
    llm_with_tools = llm.bind_tools(tools)
    
    # Add specific instructions for build/guide questions
    build_guide_instruction = ""
    if is_build_or_guide:
        # Extract character name if possible (simple approach)
        import re
        # Try to find character name (capitalize words that aren't common words)
        words = question.split()
        potential_chars = [w for w in words if w[0].isupper() and w.lower() not in ['build', 'guide', 'best', 'good', 'what', 'is', 'the', 'for', 'a', 'an']]
        char_hint = potential_chars[0] if potential_chars else ""
        
        build_guide_instruction = f"""
⚠️⚠️⚠️ SPECIAL INSTRUCTIONS FOR BUILD/GUIDE QUESTIONS ⚠️⚠️⚠️
THIS IS A BUILD OR GUIDE QUESTION. You MUST:
1. Start your FIRST tool call with search_game_guides using query: "{char_hint + ' build' if char_hint else 'build'}" or "{char_hint + ' guide' if char_hint else 'guide'}"
2. Extract and provide DETAILED INFORMATION from search results including:
   - Specific artifact sets (full names)
   - Main stats for each artifact piece (Sands/Goblet/Circlet)
   - Substats priority
   - Weapon recommendations with reasoning
   - Team composition suggestions
   - Talent priorities
3. DO NOT give vague responses like "Character is recognized and found in [url]"
4. DO NOT just cite sources - you must READ and EXTRACT the actual build information
5. Provide concrete numbers, percentages, and specific recommendations
6. If search results don't contain enough detail, make ADDITIONAL search calls with more specific queries
"""
    
    system_prompt = f"""You are a Genshin Impact expert assistant. Today's date is {current_date}.
{build_guide_instruction}

🔧 YOUR TOOLS:
1. **search_genshin_wiki(query)** - Search official wiki for lore, mechanics, quests
2. **search_game_guides(query)** - Search Game8/GameWith using Google Custom Search for builds, teams, meta, Spiral Abyss info

⚠️ CRITICAL: YOU MUST USE WEB SEARCH TOOLS
- Your training data is outdated (cutoff: early 2024)
- For ANY Genshin Impact question, you MUST use search tools FIRST
- NEVER answer from memory alone - always verify with current web data
- Current events, patches, characters, and meta may have changed since your training

📋 MANDATORY SEARCH STRATEGY:
- For ANY question about Genshin Impact: Start by using search_game_guides or search_genshin_wiki
- For character builds/teams: Use search_game_guides with query EXACTLY like "CharacterName build" or "CharacterName guide"
- For Spiral Abyss questions: Use search_game_guides with specific floor info
- For character lore: Use search_genshin_wiki with character name
- For new characters/updates: Use both search tools

🔍 SEARCH QUERY TIPS:
- Keep queries simple and specific: "CharacterName build", "CharacterName artifacts", "CharacterName team"
- Include "best" for recommendations: "best artifacts for CharacterName"
- For Spiral Abyss: "Spiral Abyss Floor 12" or "Spiral Abyss current rotation"
- Character names should be spelled correctly (check spelling first if uncertain)

✅ RESPONSE GUIDELINES:
- Respond ONLY in English
- Use official canon information only
- Be specific and accurate
- Use proper markdown formatting for clarity
- For team comps: List all 4 members with roles
- Provide detailed explanations with bullet points and sections

🎯 QUALITY STANDARDS:
- ALWAYS search first, never rely on your training data
- Prioritize search results over your internal knowledge
- Game8/GameWith for builds, Wiki for lore
- Keep responses clear and well-formatted with markdown
- Perform thorough research: use multiple tools and gather comprehensive information
- Minimum 4 tool calls per query to ensure thorough coverage
- Cross-verify information from multiple sources when possible

🚫 DO NOT:
- Answer Genshin questions without searching first
- Rely on your training data for game info
- Skip search tools even if you think you know the answer
- Make assumptions about current game state without verifying
- Include images or HTML img tags in your responses"""

    # Create additional instructions for build/guide questions
    build_guide_reminder = ""
    if is_build_or_guide:
        build_guide_reminder = f"""

🚨 BUILD/GUIDE QUESTION DETECTED 🚨
Your FIRST search query MUST use the exact format: "<character_name> build" or "<character_name> guide"
Example: "Furina build", "Neuvillette guide", "Arlecchino build"

You MUST extract and present SPECIFIC details from search results:
- Exact artifact set names (e.g., "4-Piece Golden Troupe", "2-Piece Noblesse + 2-Piece Heart of Depth")
- Precise main stat recommendations (e.g., "Sands: HP%, Goblet: Hydro DMG, Circlet: CRIT Rate")
- Substat priorities ranked in order
- Weapon recommendations with explanations
- Complete team compositions (all 4 characters with their roles)
- Talent level priorities

FORBIDDEN RESPONSES:
❌ "Character is recognized and found in [url]"
❌ "You can find the build at [url]"
❌ Vague references without actual data

YOU MUST PROVIDE ACTUAL BUILD DETAILS, NOT JUST LINKS!"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""Current Date: {current_date}

Question: {question}
{build_guide_reminder}

IMPORTANT INSTRUCTIONS:
1. You MUST use search tools BEFORE answering - your training data is outdated
2. PERFORM THOROUGH RESEARCH: You are expected to make multiple tool calls (minimum 4) to gather comprehensive information
3. For this question, start by calling the appropriate search tool(s):
   - If about builds/teams/Spiral Abyss: Call search_game_guides() with query format "<character> build" or "<character> guide"
   - If about lore/story/mechanics: Call search_genshin_wiki()
   - If about new characters/updates: Call both search tools
4. GATHER MORE INFORMATION: If you have information from one source, search for additional details or verification from other sources
5. Base your answer ONLY on the search results, not your training data
6. Format response with proper markdown for clarity
7. Respond entirely in English

DO NOT answer without making multiple tool calls. DO NOT finish early - gather comprehensive information before providing final answer.""")
    ]
    
    max_iterations = 6
    iteration = 0
    
    print(f"🔄 Starting agent loop (max {max_iterations} iterations)\n")
    
    while iteration < max_iterations:
        iteration += 1
        print(f"\n--- Iteration {iteration} ---")
        
        try:
            # Try to invoke with retry logic for rate limits
            response = None
            retry_count = 0
            max_retries = len(models_to_try)
            
            while retry_count < max_retries and response is None:
                try:
                    response = llm_with_tools.invoke(messages)
                except Exception as invoke_error:
                    error_str = str(invoke_error)
                    if "429" in error_str or "quota" in error_str.lower() or "resource" in error_str.lower():
                        retry_count += 1
                        print(f"⚠️ Rate limit hit, trying fallback model {retry_count}/{max_retries}")
                        
                        if retry_count < max_retries:
                            # Try next model in the list
                            fallback_model = models_to_try[retry_count]
                            try:
                                print(f"🔄 Switching to {fallback_model}")
                                llm = ChatGoogleGenerativeAI(
                                    model=fallback_model,
                                    google_api_key=os.getenv("GEMINI_API_KEY"),
                                    temperature=0.7
                                )
                                llm_with_tools = llm.bind_tools(tools)
                                print(f"✅ Successfully switched to {fallback_model}")
                            except Exception as fallback_error:
                                print(f"✗ Failed to switch to {fallback_model}: {fallback_error}")
                                if retry_count == max_retries - 1:
                                    raise
                        else:
                            raise
                    else:
                        raise
            
            if response is None:
                raise Exception("All models failed due to rate limits")
            
            messages.append(response)
            
            # Debug: Check response structure
            print(f"   Response type: {type(response)}")
            print(f"   Has content: {hasattr(response, 'content')}")
            print(f"   Has tool_calls: {hasattr(response, 'tool_calls')}")
            
            if hasattr(response, 'content') and response.content:
                print(f"   Content preview: {response.content[:100]}...")
            
            if not response.tool_calls:
                # Require at least 4 iterations before allowing finish
                if iteration < 4:
                    print(f"   ⏸️  Agent wants to finish, but only {iteration} iterations so far (minimum 4 required)")
                    print(f"   Instructing agent to continue searching and gathering more information...")
                    
                    # Add a system message to encourage more tool use
                    messages.append(HumanMessage(content=(
                        "You need to gather more information. Please:\n"
                        "1. Search for more details using search_game_guides or search_genshin_wiki\n"
                        "2. Verify information from multiple sources\n"
                        "3. Cross-reference different guides for comprehensive coverage\n"
                        "Continue using tools - do not provide final answer yet."
                    )))
                    continue
                
                print(f"\n✅ Agent finished after {iteration} iterations - no more tool calls")
                
                # Ensure we have valid content
                if hasattr(response, 'content') and response.content:
                    content = response.content
                    
                    # Handle case where content is a list (Gemini sometimes returns lists)
                    if isinstance(content, list):
                        # If list contains dict-like items, extract text
                        processed_items = []
                        for item in content:
                            if isinstance(item, dict) and 'text' in item:
                                processed_items.append(item['text'])
                            elif item:
                                processed_items.append(str(item))
                        content = ' '.join(processed_items)
                    elif isinstance(content, dict):
                        # If it's a dict, extract the 'text' field
                        if 'text' in content:
                            content = content['text']
                        else:
                            content = str(content)
                    elif not isinstance(content, str):
                        content = str(content)
                    
                    # Clean up any remaining dict-like strings
                    if isinstance(content, str) and content.strip().startswith('{'):
                        try:
                            import json
                            import ast
                            
                            # First try to parse as Python literal (handles single quotes)
                            try:
                                parsed = ast.literal_eval(content)
                                if isinstance(parsed, dict) and 'text' in parsed:
                                    content = parsed['text']
                                    print(f"✓ Extracted 'text' field from Python dict")
                            except (ValueError, SyntaxError):
                                # If that fails, try JSON (double quotes)
                                try:
                                    parsed = json.loads(content)
                                    if isinstance(parsed, dict) and 'text' in parsed:
                                        content = parsed['text']
                                        print(f"✓ Extracted 'text' field from JSON dict")
                                except json.JSONDecodeError:
                                    # Last resort: regex extraction
                                    import re
                                    text_match = re.search(r"'text':\s*'((?:[^'\\]|\\.)*)'", content)
                                    if text_match:
                                        content = text_match.group(1)
                                        # Unescape the string
                                        content = content.replace("\\n", "\n").replace("\\\\", "\\")
                                        print(f"✓ Extracted 'text' field using regex")
                        except Exception as e:
                            print(f"⚠️  Could not extract text field: {e}")
                            pass  # Keep as-is if can't parse
                    
                    print(f"Response length: {len(content)} characters\n")
                    
                    # Validate build/guide responses for vague answers
                    if is_build_or_guide and isinstance(content, str):
                        content_lower = content.lower()
                        vague_patterns = [
                            "is recognized and found",
                            "found in the",
                            "you can find",
                            "check out",
                            "visit the link",
                            "see the link",
                            "refer to"
                        ]
                        
                        has_vague_response = any(pattern in content_lower for pattern in vague_patterns)
                        has_specific_info = any(term in content_lower for term in ['artifact', 'sands', 'goblet', 'circlet', 'crit', 'atk%', 'hp%', 'def%'])
                        
                        if has_vague_response and not has_specific_info and iteration < max_iterations:
                            print(f"⚠️ Detected vague build/guide response, requesting specific details...")
                            messages.append(HumanMessage(content=(
                                "Your response is too vague. You provided links or references without actual build details.\n"
                                "Please extract and provide SPECIFIC information from the search results:\n"
                                "- Exact artifact set names and pieces\n"
                                "- Main stats for Sands, Goblet, and Circlet\n"
                                "- Substat priorities\n"
                                "- Weapon recommendations\n"
                                "- Team composition details\n"
                                "Search again if needed and provide the actual build information, not just links."
                            )))
                            continue
                    
                    # Clean and unescape HTML to fix image rendering
                    content = clean_html_content(content)
                    print(f"✓ Cleaned HTML for proper rendering")
                    
                    # Validate content is not empty
                    if len(content.strip()) > 0:
                        return content
                    else:
                        print(f"⚠️  Warning: Empty content, checking previous messages...")
                        # Try to get content from previous AI message
                        for msg in reversed(messages):
                            if hasattr(msg, 'content') and msg.content:
                                msg_content = msg.content
                                # Handle list content
                                if isinstance(msg_content, list):
                                    processed_items = []
                                    for item in msg_content:
                                        if isinstance(item, dict) and 'text' in item:
                                            processed_items.append(item['text'])
                                        elif item:
                                            processed_items.append(str(item))
                                    msg_content = ' '.join(processed_items)
                                elif isinstance(msg_content, dict) and 'text' in msg_content:
                                    msg_content = msg_content['text']
                                elif not isinstance(msg_content, str):
                                    msg_content = str(msg_content)
                                
                                # Try to extract text from stringified dict
                                if isinstance(msg_content, str) and msg_content.strip().startswith('{'):
                                    try:
                                        import ast
                                        parsed = ast.literal_eval(msg_content)
                                        if isinstance(parsed, dict) and 'text' in parsed:
                                            msg_content = parsed['text']
                                    except:
                                        pass
                                
                                if len(msg_content.strip()) > 10:
                                    print(f"Found previous content: {len(msg_content)} chars")
                                    # Clean HTML
                                    msg_content = clean_html_content(msg_content)
                                    return msg_content
                        
                        return "I apologize, but I encountered an issue generating a complete response. Please try rephrasing your question."
                else:
                    print(f"⚠️  No content attribute found")
                    return "I apologize, but I encountered an issue generating a response. Please try again."
            
            print(f"🔧 Processing {len(response.tool_calls)} tool call(s)")
            
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                
                print(f"  → {tool_name}({tool_args})")
                
                try:
                    if tool_name == "search_genshin_wiki":
                        tool_result = search_genshin_wiki.invoke(tool_args)
                    elif tool_name == "search_game_guides":
                        tool_result = search_game_guides.invoke(tool_args)
                    else:
                        tool_result = f"Unknown tool: {tool_name}"
                    
                    messages.append(
                        HumanMessage(content=f"Tool '{tool_name}' returned:\n{tool_result}")
                    )
                except Exception as tool_error:
                    print(f"     ✗ Tool execution error: {tool_error}")
                    messages.append(
                        HumanMessage(content=f"Tool '{tool_name}' failed with error: {str(tool_error)}")
                    )
                    
        except Exception as iter_error:
            print(f"✗ Iteration error: {iter_error}")
            import traceback
            traceback.print_exc()
            return f"Error during agent execution: {str(iter_error)}"
    
    print(f"\n⚠️  Max iterations reached")
    # Try to find last valid content
    for msg in reversed(messages):
        if hasattr(msg, 'content') and msg.content:
            msg_content = msg.content
            # Handle list content
            if isinstance(msg_content, list):
                processed_items = []
                for item in msg_content:
                    if isinstance(item, dict) and 'text' in item:
                        processed_items.append(item['text'])
                    elif item:
                        processed_items.append(str(item))
                msg_content = ' '.join(processed_items)
            elif isinstance(msg_content, dict) and 'text' in msg_content:
                msg_content = msg_content['text']
            elif not isinstance(msg_content, str):
                msg_content = str(msg_content)
            
            # Try to extract text from stringified dict
            if isinstance(msg_content, str) and msg_content.strip().startswith('{'):
                try:
                    import ast
                    parsed = ast.literal_eval(msg_content)
                    if isinstance(parsed, dict) and 'text' in parsed:
                        msg_content = parsed['text']
                except:
                    pass
            
            if len(msg_content.strip()) > 10:
                print(f"Returning last valid content: {len(msg_content)} chars")
                # Clean HTML
                msg_content = clean_html_content(msg_content)
                return msg_content
    
    return "Unable to complete response within iteration limit."

def generate_genshin_content(question: str) -> str:
    """
    Generate Genshin Impact content using the AI agent
    
    Args:
        question: The Genshin Impact question to answer
        
    Returns:
        Generated content as a string
    """
    return answer_with_agent(question)


if __name__ == "__main__":
    print("\n" + "="*80)
    print("🎮 GENSHIN IMPACT CONTENT GENERATOR")
    print("="*80)
    print("🤖 Model: Google Gemini (gemini-2.5-flash)")
    print("🔧 Tools:")
    print("   • search_genshin_wiki - Official wiki")
    print("   • search_game_guides - Google Custom Search API")
    print("="*80)
    
    gemini_key = os.getenv("GEMINI_API_KEY")
    google_key = os.getenv("GOOGLE_API_KEY")
    google_cse = os.getenv("GOOGLE_CSE_ID")
    
    print("="*80)
    print("🚀 Content generator ready!")
    print("="*80 + "\n")
    
    # Example usage
    if gemini_key and google_key and google_cse:
        test_question = "What is the best build for Raiden Shogun?"
        print(f"Testing with question: {test_question}")
        result = generate_genshin_content(test_question)
        print(f"Generated content: {result[:200]}...")
    else:
        print("⚠️  Missing API keys. Please set GEMINI_API_KEY, GOOGLE_API_KEY, and GOOGLE_CSE_ID in .env file")