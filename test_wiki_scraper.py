from wiki_scraper import Scraper
import pytest

url = "https://bulbapedia.bulbagarden.net/wiki/"

def test_give_summary():
    text = "Team Rocket (Japanese: ロケット 団 Rocket-dan, literally Rocket Gang) is a villainous team in pursuit of evil and the exploitation of Pokémon. The organization is based in the Kanto and Johto regions, with a small outpost in the Sevii Islands."

    scraper = Scraper(url, "Team Rocket", False)

    assert scraper.give_summary() == text

def test_give_summary_2():
    text2 = "(Japanese: 女ボス Madame Boss) is a former leader of Team Rocket and the mother of the current leader, Giovanni, in Pokémon the Series. She only appears in the audio drama, The Birth of Mewtwo."
    
    scraper = Scraper(url, "Madame Boss", False)
    
    assert scraper.give_summary() == text2

def test_count_words():
    scraper = Scraper(url, "Pokémon Adventures volume 9", False)

    word_count = scraper.give_count(scraper.soup)

    assert word_count['manga'] == 6
