import requests

headers = {'User-agent': 'Python homework (piotr1wojtas@gmail.com)'}
url = 'https://bulbapedia.bulbagarden.net/wiki/Team_Rocket'
 
response = requests.get(url, headers=headers)
html = response.text

with open('team_rocket.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('Saved Team Rocket HTML to team_rocket.html')
print(f'File size: {len(html)} bytes')