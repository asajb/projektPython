from bs4 import BeautifulSoup
import requests
import re

headers = {
    "User-agent": "Python homework (piotr1wojtas@gmail.com)"
}

url = "https://bulbapedia.bulbagarden.net/wiki/"

class Scraper:
    def __init__(self, url, phrase, use_local_html_file_instead):
        self.url = url
        self.phrase = phrase
        self.use_local_html_file_instead = use_local_html_file_instead
    
    def get_website(self, url):
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        html_doc = response.text
        return BeautifulSoup(html_doc, 'html.parser')
    
    def give_summary(self, phrase):
        phrase = "_".join(phrase.split())

        try:
            soup = self.get_website(self.url + phrase)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching website: {e}")
            return
        
        for p in soup.find_all("p"):
            text = p.get_text(strip=True)
            if text:
                return text

    #def give_table():

    #def give_count():

    #def analyze_freq():

def main():
    scraper = Scraper(url, "Team Rocket", False)
    print(scraper.give_summary("Team Rocket"))

main()