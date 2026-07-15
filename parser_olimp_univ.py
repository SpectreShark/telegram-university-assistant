import requests
from bs4 import BeautifulSoup

url = 'https://studyinrussia.ru/study-in-russia/academic-olympics/'
response = requests.get(url)
page = BeautifulSoup(response.text, 'html.parser')
name_olimp = []

for element in page.find_all('h3'):
    name_olimp.append(element.text)
# print(name_olimp)

for element in page.find_all('p'):
    # print(element)
#     name_olimp.append(element.text)
# print((name_olimp))
    ...