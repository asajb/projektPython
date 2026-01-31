from wiki_scraper import Scraper
import pytest
from bs4 import BeautifulSoup

url = "https://bulbapedia.bulbagarden.net/wiki/"

def test_give_summary():
    text = "Team Rocket (Japanese: ロケット 団 Rocket-dan, literally Rocket Gang) is a villainous team in pursuit of evil and the exploitation of Pokémon. The organization is based in the Kanto and Johto regions, with a small outpost in the Sevii Islands."

    scraper = Scraper(url, "Team Rocket", False)

    assert scraper.give_summary() == text

def test_give_summary_2():
    text2 = "(Japanese: 女ボス Madame Boss) is a former leader of Team Rocket and the mother of the current leader, Giovanni, in Pokémon the Series. She only appears in the audio drama, The Birth of Mewtwo."
    
    scraper = Scraper(url, "Madame Boss", False)
    
    assert scraper.give_summary() == text2

# Unit tests - no internet connection

def test_is_valid_wiki_article_link():
    """Test checking if a link is a valid wiki article"""
    scraper = Scraper(url, "Test", False)
    
    # Valid links
    assert scraper.is_valid_wiki_article_link("/wiki/Pikachu") == True
    assert scraper.is_valid_wiki_article_link("/wiki/Team_Rocket") == True
    
    # Invalid links
    assert scraper.is_valid_wiki_article_link("/wiki/File:Image.png") == False
    assert scraper.is_valid_wiki_article_link("/wiki/Special:Search") == False
    assert scraper.is_valid_wiki_article_link("/wiki/Help:Contents") == False
    assert scraper.is_valid_wiki_article_link("/wiki/Template:Something") == False
    assert scraper.is_valid_wiki_article_link("http://example.com") == False
    assert scraper.is_valid_wiki_article_link("") == False
    assert scraper.is_valid_wiki_article_link(None) == False

def test_soup_to_text():
    """Test extracting text from BeautifulSoup object"""
    scraper = Scraper(url, "Test", False)
    
    html = '<p>This is a test [1] with citation.</p><p>Another paragraph, with comma!</p>'
    soup = BeautifulSoup(html, 'html.parser')
    
    text = scraper.soup_to_text(soup)
    
    assert "This is a test" in text
    assert "with citation" in text
    assert "Another paragraph" in text
    assert "[1]" not in text  # Citations should be removed
    assert text.endswith("!")

def test_get_links():
    """Test extracting valid wiki links from soup"""
    scraper = Scraper(url, "Test", False)
    
    html = '''
    <div>
        <a href="/wiki/Pikachu">Pikachu</a>
        <a href="/wiki/Team_Rocket">Team Rocket</a>
        <a href="/wiki/File:Image.png">Image</a>
        <a href="/wiki/Special:Search">Search</a>
        <a href="http://example.com">External</a>
        <a href="/wiki/Bulbasaur">Bulbasaur</a>
    </div>
    '''
    soup = BeautifulSoup(html, 'html.parser')
    
    links = scraper.get_links(soup)
    
    assert "Pikachu" in links
    assert "Team_Rocket" in links
    assert "Bulbasaur" in links
    assert len(links) == 3  # Only valid wiki article links

def test_phrase_formatting():
    """Test that phrases with spaces are converted to underscores"""
    scraper1 = Scraper(url, "Team Rocket", False)
    assert scraper1.phrase == "Team_Rocket"
    
    scraper2 = Scraper(url, "Ash Ketchum", False)
    assert scraper2.phrase == "Ash_Ketchum"
    
    scraper3 = Scraper(url, "Single", False)
    assert scraper3.phrase == "Single"

def test_count_words():
    scraper = Scraper(url, "Pokémon Adventures volume 9", False)

    word_count = scraper.give_count(scraper.soup)

    assert word_count['manga'] == 8
