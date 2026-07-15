import requests
from bs4 import BeautifulSoup
import sqlite3

# db = sqlite3.connect('shows.db', check_same_thread=False)
# cur = db.cursor()
# cur.execute("INSERT INTO Shows VALUES ('universities', 'university_name', 'Test')")


url = 'https://vuzopedia.ru/individualnye-dostizheniya'
response = requests.get(url)
page = BeautifulSoup(response.text, 'html.parser')
spisok_univers = []
univer_bal = []
spisok_ballov = []
# Вывод названий университетов
for element in page.find_all('div', class_= 'col-lg-6 col-md-6 col-sm-6 col-xs-12 vuzRateOpiton'):
    spisok_univers.append(element.text)

# Вывод названий университетов и баллов 
for element in page.find_all('div', class_= 'vuzRateOpiton'):
    univer_bal.append(element.text)

# Вывод баллов
for element in page.find_all('div', class_= 'inOpt'):
    spisok_ballov.append(element.text)
    # print(spisok_ballov)

a = -6
c = 0
i = -1
b = {}
abcd = 0

while i != 899:
    i = i + 1
    a = a + 6
    c = c + 6
    b[spisok_univers[i]] = spisok_ballov[a:c]
spisok_ballov.clear()
for key in b:
    abcd = abcd + 1
    spisok_ballov.append(f'{abcd} {key} {" ".join(b[key])}')
for i in range(len(spisok_ballov)):
    spisok_ballov[i]=spisok_ballov[i].replace('\n','')
print(str(spisok_ballov.split()))

# print(tuple(new_spis))

# TODO: spisok_ballov выводить с tuple
# print(spisok_ballov)