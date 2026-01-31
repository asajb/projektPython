from bs4 import BeautifulSoup
import requests
import re
import pandas as pd
import string
from collections import Counter
import json
from wordfreq import word_frequency
import numpy as np
import matplotlib.pyplot as plt
from collections import deque
import time

headers = {
    "User-agent": "Python homework (piotr1wojtas@gmail.com)"
}
class Scraper:
    def __init__(self, url, phrase, use_local_html_file_instead):
        self.url = url
        self.phrase = "_".join(phrase.split())
        self.use_local_html_file_instead = use_local_html_file_instead

        try:
            if use_local_html_file_instead:
                self.soup = self.get_website_from_file(use_local_html_file_instead)
            else:
                self.soup = self.get_website(self.url + self.phrase)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching website: {e}")
            return

    def get_website(self, url):
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        html_doc = response.text
        return BeautifulSoup(html_doc, 'html.parser')
    
    def get_website_from_file(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            html_doc = f.read()
        return BeautifulSoup(html_doc, 'html.parser')
    
    def give_summary(self):
        for p in self.soup.find_all("p"):
            text = p.get_text(separator=" ", strip=True)
            if text:
                text = re.sub(r"\s+([.,!?])", r"\1", text)
                text = re.sub(r"\s+\)", ")", text)
                return text

    def give_table(self, idx, first_row_is_header):
        tables = self.soup.find_all("table")
        if(idx >= len(tables)):
            print(f"Error fetching index of table {idx} where there is {len(tables)} tables.")
            return None
        
        table_rows = tables[idx].find_all("tr")
        table_data = []

        for row in table_rows:
            cells = row.find_all(["th", "td"])
            row_data = [cell.get_text(separator=" ", strip=True) for cell in cells]
            if not row_data:
                continue
            table_data.append(row_data)

        if not table_data:
            print("Table is empty.")
            return None
        
        df = pd.DataFrame(table_data)

        if first_row_is_header:
            df.columns = df.iloc[0]
            df = df[1:]

        df.to_csv(self.phrase + ".csv", index=False)

        return df

    def give_count(self, soup):
        text = soup.get_text(separator=" ", strip=True)
        text = re.sub(r"\[\d+\]", "", text)
        text = re.sub(r"\s+([.,!?])", r"\1", text)
        text = text.translate(str.maketrans("", "", string.punctuation))

        print(text)

        words = text.lower().split()

        word_counts = Counter(words)

        with open("word-counts.json", "w", encoding="utf-8") as f:
            json.dump(word_counts, f, ensure_ascii=False, indent=2)

        return word_counts

    def analyze_freq(self, article=True, top_n=20, path=""):
        if path == "":
            path = f'{self.phrase}_frequency_plot'

        word_counts = self.give_count(self.soup)
        
        df = pd.DataFrame.from_dict(word_counts, orient='index', columns=['count'])
        df.index.name = 'word'

        df['doc_freq'] = df['count'] / df['count'].sum()
        df['lang_freq'] = df.index.map(lambda w: word_frequency(w, 'en'))

        df = df.reset_index()

        sort_col = 'doc_freq' if article else 'lang_freq'
        df_sorted = df.sort_values(by=sort_col, ascending=False).head(top_n)

        #df_sorted[['word', 'doc_freq', 'lang_freq']].to_csv(f'{path}.csv', index=False)

        print(df_sorted[['word', 'doc_freq', 'lang_freq']])

        ax = df_sorted.plot(
            x='word',
            y=['doc_freq', 'lang_freq'],
            kind="bar",
            figsize=(14, 6),
            color=['blue', 'red'],
            width=0.3,
            rot=45
        )

        ax.set_title(f'Top {top_n} Word Frequencies: Document vs English Language')
        ax.set_xlabel('Words', fontweight='bold')
        ax.set_ylabel('Frequency')
        ax.legend(['Frequency in Document', 'Frequency in English'])
        plt.xticks(ha='right')
        plt.tight_layout()

        plt.savefig(f'{path}.png', dpi=300, bbox_inches='tight')

        plt.show()

        return df_sorted[['word', 'doc_freq', 'lang_freq']]

    def soup_to_text(self, soup):
        text = soup.get_text(separator=" ", strip=True)
        text = re.sub(r"\[\d+\]", "", text)
        text = re.sub(r"\s+([.,!?])", r"\1", text)
        return text

    def get_links(self, soup):
        """Extract all valid wiki links from soup"""
        links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            # Check if link starts with /wiki/ (relative URL)
            if href.startswith('/wiki/'):
                # Skip special pages
                if not any(x in href for x in [':', 'Special:', 'File:', 'Help:', 'Template:']):
                    phrase = href.replace('/wiki/', '')
                    links.append(phrase)
        return links
    
    def is_valid_wiki_article_link(self, href):
        """Check if a link is a valid wiki article link"""
        if not href:
            return False
        if not href.startswith('/wiki/'):
            return False
        if any(x in href for x in [':', 'Special:', 'File:', 'Help:', 'Template:']):
            return False
        return True
    
    def count_depth(self, depth, wait=1):
        articles = {}
        soups = {}
        counts = {}
        depths = {}
        visited = set()

        articles[self.phrase] = self.soup_to_text(self.soup)
        counts[self.phrase] = self.give_count(self.soup)
        depths[self.phrase] = 0
        soups[self.phrase] = self.soup
        visited.add(self.phrase)

        q = deque([self.phrase])
        
        while q:
            u = q.popleft()
            
            current_phrase = u
            current_soup = soups[current_phrase]
            current_depth = depths[current_phrase]
            
            if current_depth >= depth:
                continue
            
            print(f"Processing: {current_phrase} (depth: {current_depth})")
            
            links = self.get_links(current_soup)
            
            for link_phrase in links:
                if link_phrase in visited:
                    continue
                
                visited.add(link_phrase)
                
                try:
                    time.sleep(wait)
                    link_url = self.url + link_phrase
                    link_soup = self.get_website(link_url)
                    
                    soups[link_phrase] = link_soup
                    articles[link_phrase] = self.soup_to_text(link_soup)
                    counts[link_phrase] = self.give_count(link_soup)
                    depths[link_phrase] = current_depth + 1
                    
                    q.append(link_phrase)
                    
                    print(f"Added: {link_phrase}, count: {counts[link_phrase]}")
                    
                except Exception as e:
                    print(f"Skipped {link_phrase}: {e}")
                    continue
        
        return {
            'articles': articles,
            'counts': counts,
            'depths': depths
        }
    


        
url = "https://bulbapedia.bulbagarden.net/wiki/"

def main():
    #scraper = Scraper(url, "Team Rocket", False)
    #print(scraper.give_summary())

    #scraper = Scraper(url, "Type", False)
    #scraper.give_table(1, True)

    #scraper = Scraper(url, "Team Rocket", False)
    #print(scraper.analyze_freq())

    #scraper = Scraper(url, "Pokémon Adventures volume 9", False)

    #word_count = scraper.give_count(scraper.soup)
    pass

if __name__ == "__main__":
    main()