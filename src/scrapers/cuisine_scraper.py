from src.utils.base_scraper import BaseScraper
import json

class CuisineScraper(BaseScraper):
    CUISINE_SOURCES = {
        'indian': [
            'https://en.wikipedia.org/wiki/Indian_cuisine',
            'https://www.vegrecipesofindia.com/'
        ],
        'chinese': [
            'https://en.wikipedia.org/wiki/Chinese_cuisine',
            'https://www.thespruceeats.com/chinese-food-4157721'
        ],
        'western': [
            'https://en.wikipedia.org/wiki/Western_cuisine',
            'https://www.allrecipes.com/'
        ],
        'arabic': [
            'https://en.wikipedia.org/wiki/Arab_cuisine',
            'https://www.themediterraneandish.com/'
        ],
        'australian': [
            'https://en.wikipedia.org/wiki/Australian_cuisine',
            'https://www.taste.com.au/'
        ],
        'continental': [
            'https://en.wikipedia.org/wiki/Continental_cuisine',
            'https://www.epicurious.com/'
        ]
    }
    
    def scrape_cuisine_overview(self, cuisine_type):
        sources = self.CUISINE_SOURCES.get(cuisine_type, [])
        data = {'cuisine': cuisine_type, 'sources': []}
        
        for url in sources[:1]:
            soup = self.get_page(url)
            if soup:
                data['sources'].append({
                    'url': url,
                    'title': self.extract_text(soup, 'h1'),
                    'content': soup.get_text()[:3000]
                })
                self.rate_limit()
        return data
