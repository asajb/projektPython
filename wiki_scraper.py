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

    def give_count(self, soup, name="word-counts.json", save=True):
        text = self.soup_to_text(soup)
        text = text.translate(str.maketrans("", "", string.punctuation))

        #print(text)

        words = text.lower().split()

        word_counts = Counter(words)


        if save:
            with open(name, "w", encoding="utf-8") as f:
                json.dump(word_counts, f, ensure_ascii=False, indent=2)

        return word_counts

    def analyze_freq(self, article=True, top_n=20, path=""):

        word_counts = self.give_count(self.soup, save=False)
        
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

        if path:
            plt.savefig(f'{path}.png', dpi=300, bbox_inches='tight')

        plt.show()

        return df_sorted[['word', 'doc_freq', 'lang_freq']]

    def soup_to_text(self, soup):
        text = soup.get_text(separator=" ", strip=True)
        text = re.sub(r"\[\d+\]", "", text)
        text = re.sub(r"\s+([.,!?])", r"\1", text)
        return text

    def is_valid_wiki_article_link(self, href):
        if not href:
            return False
        if not href.startswith('/wiki/'):
            return False
        if any(x in href for x in [':', 'Special:', 'File:', 'Help:', 'Template:']):
            return False
        return True
    
    def get_links(self, soup):
        links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            if self.is_valid_wiki_article_link(href):
                phrase = href.replace('/wiki/', '')
                links.append(phrase)
        return links
    
    def count_depth(self, depth, wait=1):
        counts = {}
        depths = {}
        visited = set()

        counts[self.phrase] = self.give_count(self.soup, save=False)
        depths[self.phrase] = 0
        visited.add(self.phrase)

        q = deque([self.phrase])
        
        while q:
            time.sleep(wait)

            u = q.popleft()
            
            current_phrase = u
            current_depth = depths[current_phrase]

            try:    
                current_soup = self.get_website(self.url + current_phrase)
                counts[current_phrase] = self.give_count(current_soup, save=False)
            except Exception as e:
                continue

            if current_depth >= depth:
                continue
            
            print(f"Processing: {current_phrase} (depth: {current_depth})")
            
            links = self.get_links(current_soup)
            
            for link_phrase in links:
                if link_phrase in visited:
                    continue
                
                visited.add(link_phrase)
                depths[link_phrase] = current_depth + 1
                q.append(link_phrase)
                #print(f"Added: {link_phrase}")

        return {
            'counts': counts,
            'depths': depths
        }
    

url = "https://bulbapedia.bulbagarden.net/wiki/"

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Bulbapedia scraper tool')
    
    # --summary
    parser.add_argument('--summary', type=str, help='Get summary of a Bulbapedia article')
    
    # --table
    parser.add_argument('--table', type=str, help='Extract table from Bulbapedia article')
    parser.add_argument('--number', type=int, help='Table index number (0-based)')
    parser.add_argument('--first-row-is-header', action='store_true', help='Treat first row as header')
    
    # --count-words
    parser.add_argument('--count-words', type=str, help='Count words in Bulbapedia article')
    
    # --analyze-relative-word-frequency
    parser.add_argument('--analyze-relative-word-frequency', type=str,
                        help='Analyze relative word frequency for given phrase')
    parser.add_argument('--mode', type=str, choices=['article', 'language'], default='article',
                        help='Mode: "article" or "language"')
    parser.add_argument('--count', type=int, default=20, help='Number of top words to display')
    parser.add_argument('--chart', type=str, help='Path to save the chart (without extension)')
    
    # --auto-count-words
    parser.add_argument('--auto-count-words', type=str, help='Starting phrase for auto word counting')
    parser.add_argument('--depth', type=int, help='Depth for auto word counting')
    parser.add_argument('--wait', type=float, default=1.0, help='Wait time between requests in seconds')
    
    # Optional: local file
    parser.add_argument('--local-file', type=str, help='Use local HTML file instead of fetching from web')
    
    args = parser.parse_args()
    
    # Handle --summary
    if args.summary:
        scraper = Scraper(url, args.summary, args.local_file)
        summary = scraper.give_summary()
        print(summary)
    
    # Handle --table
    elif args.table:
        if args.number is None:
            print("Error: --table requires --number argument")
            return
        scraper = Scraper(url, args.table, args.local_file)
        df = scraper.give_table(args.number - 1, args.first_row_is_header)
        if df is not None:
            print(df)
    
    # Handle --count-words
    elif args.count_words:
        scraper = Scraper(url, args.count_words, args.local_file)
        word_count = scraper.give_count(scraper.soup, name="word-counts.json", save=True)
        print(f"Word count saved to word-counts.json")
        print(f"Total words: {sum(word_count.values())}")
        print(f"Unique words: {len(word_count)}")
    
    # Handle --analyze-relative-word-frequency
    elif args.analyze_relative_word_frequency:
        scraper = Scraper(url, args.analyze_relative_word_frequency, args.local_file)
        
        mode_article = (args.mode == 'article')
        chart_path = args.chart if args.chart else ""
        top_n = args.count
        
        df_result = scraper.analyze_freq(article=mode_article, top_n=top_n, path=chart_path)
        print(df_result)
    
    # Handle --auto-count-words
    elif args.auto_count_words:
        if args.depth is None:
            print("Error: --auto-count-words requires --depth argument")
            return
        
        scraper = Scraper(url, args.auto_count_words, args.local_file)
        result = scraper.count_depth(args.depth, wait=args.wait)
        
        print(f"\nProcessed {len(result['counts'])} articles")
        print(f"Depth levels: 0 to {max(result['depths'].values())}")
        
        # Save combined word counts
        combined_counts = Counter()
        for phrase, counts in result['counts'].items():
            combined_counts.update(counts)
        
        with open("auto-word-counts.json", "w", encoding="utf-8") as f:
            json.dump(dict(combined_counts), f, ensure_ascii=False, indent=2)
        
        print(f"Combined word counts saved to auto-word-counts.json")
        print(f"Total words: {sum(combined_counts.values())}")
        print(f"Unique words: {len(combined_counts)}")
    
    else:
        parser.print_help()

def check():
    #scraper = Scraper(url, "Team Rocket", False)
    #print(scraper.give_summary())

    #scraper = Scraper(url, "Type", False)
    #print(scraper.give_table(1, True))

    #scraper = Scraper(url, "Team Rocket", False)

    #print(scraper.give_count(scraper.soup, save=True))

    #scraper.analyze_freq(article=False)

    scraper = Scraper(url, "Team Rocket", False)
    scraper.count_depth(2)




if __name__ == "__main__":
    main()
    