'''
Love It? Star It! ⭐ https://github.com/omkarcloud/google-maps-scraper/
'''

try:
    print('Type "Exit" then press "Enter Key" to abort execution.')
    keyword_ = str(input('Please input keyword then press "Enter Key" to search: '))
    if keyword_.upper() == 'EXIT':
        exit()
    limit_ = int(input('Please input the limit of results: '))
    if limit_ > 10000:
        limit_ = 1200  # set maximum as 1200
    elif limit_ == 0:
        limit_ = 1
except ValueError:
    print('Please enter a valid limit! Will abort immediately!')
    exit()

queries = [
    {
        "keyword": keyword_,
        "max_results": limit_,
        "select": ["title", "link", "website", ],
    }
]

number_of_scrapers = 16