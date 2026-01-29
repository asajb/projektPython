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

headers = {
    "User-agent": "Python homework (piotr1wojtas@gmail.com)"
}
class Scraper:
    def __init__(self, url, phrase, use_local_html_file_instead):
        self.url = url
        self.phrase = "_".join(phrase.split())
        self.use_local_html_file_instead = use_local_html_file_instead

        try:
            self.soup = self.get_website(self.url + self.phrase)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching website: {e}")
            return

    def get_website(self, url):
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        html_doc = response.text
        return BeautifulSoup(html_doc, 'html.parser')
    
    def give_summary(self):
        for p in self.soup.find_all("p"):
            text = p.get_text(separator=" ", strip=True)
            if text:
                text = re.sub(r"\s+([.,!?])", r"\1", text)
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

    def give_count(self):
        text = self.soup.get_text(separator=" ", strip=True)
        text = re.sub(r"\[\d+\]", "", text)
        text = re.sub(r"\s+([.,!?])", r"\1", text)
        text = text.translate(str.maketrans("", "", string.punctuation))

        words = text.lower().split()

        word_counts = Counter(words)

        with open("word-counts.json", "w", encoding="utf-8") as f:
            json.dump(word_counts, f, ensure_ascii=False, indent=2)

        return word_counts

    def analyze_freq(self, top_n=20):
        word_counts = self.give_count()
        sum_words = sum(word_counts.values())

        word_freqs = {}
        for key, value in word_counts.items():
            freq = value / sum_words
            freq_in_language = word_frequency(key, 'en')
            word_freqs[key] = [freq, freq_in_language]
        
        sorted_words = sorted(word_freqs.items(), key=lambda x: x[1][0], reverse=True)[:top_n]
        words = [item[0] for item in sorted_words]
        doc_freqs = [item[1][0] for item in sorted_words]
        lang_freqs = [item[1][1] for item in sorted_words]
        
        # Create bar chart
        barWidth = 0.3
        r1 = np.arange(len(words))
        r2 = [x + barWidth for x in r1]

        plt.figure(figsize=(14, 6))
        plt.bar(r1, doc_freqs, color='blue', width=barWidth, edgecolor='grey', label='Frequency in Document')
        plt.bar(r2, lang_freqs, color='red', width=barWidth, edgecolor='grey', label='Frequency in English')
            
        plt.xlabel('Words', fontweight='bold')
        plt.xticks([r + barWidth/2 for r in range(len(words))], words, rotation=45, ha='right')
        plt.ylabel('Frequency')
        plt.title(f'Top {top_n} Word Frequencies: Document vs English Language')
        plt.legend()
        plt.tight_layout()
        
        # Save the plot
        plt.savefig(f'{self.phrase}_frequency_plot.png', dpi=300, bbox_inches='tight')
        plt.savefig(f'{self.phrase}_frequency_plot.pdf', bbox_inches='tight')
        
        plt.show()
        
        return word_freqs
        



url = "https://bulbapedia.bulbagarden.net/wiki/"

def main():
    #scraper = Scraper(url, "Team Rocket", False)
    #print(scraper.give_summary("Team Rocket"))

    #scraper = Scraper(url, "Type", False)
    #scraper.give_table(1, True)

    scraper = Scraper(url, "Team Rocket", False)
    print(scraper.analyze_freq())

main()