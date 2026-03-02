import os
import re
import requests
from bs4 import BeautifulSoup
import concurrent.futures
from retrying import retry
from ratelimit import limits, sleep_and_retry
import csv
from gender_guesser import detector as gender


def file_():
    # Get the current directory
    current_directory = os.getcwd()

    # Get the path to the parent directory (one level above)
    rel_path = r'output/'
    abs_file_path = os.path.join(current_directory, rel_path)
    return abs_file_path

def find_email(html):
    email_pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,4}"
    emails = re.findall(email_pattern, html)
    print(emails)
    return emails

def getcontactnumbers(text):
    pattern1 = r'(Festnetz*[.:\0-9-\s]+)'
    pattern2 = r'(Handy*[.:\0-9-\s]+)'
    pattern3 = r'(Telefon*[.:\0-9-\s]+)'
    pattern4 = r'(Mobil*[.:\0-9-\s]+)'
    pattern5 = r'(Tel*[.:\0-9-\s]+)'
    pattern6 = r'(Fon*[.:\0-9-\s]+)'
    pattern7 = r'(Telefax*[.:\0-9-\s]+)'
    pattern8 = r'(Fax*[.:\0-9-\s]+)'
    pattern9 = r'\+49[().:\0-9-\s]+'
    pattern_list = [pattern9, pattern8, pattern7, pattern6, pattern5, pattern4, pattern3, pattern2, pattern1]
    collected = []
    for pattern in pattern_list:
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        valid_search = [valid for valid in matches if valid != []]
        for match in valid_search:
            if len(match) > 9:
                new_string = ''.join(re.findall(r'\w+', match))
                collected.append(new_string)
            else:
                pass
    print('Numbers')
    print(collected)
    return collected

def check_readability(soup):
    needs_selenium = 'Just a moment...Enable JavaScript and cookies to continue'
    if soup.text == needs_selenium:
        return True
    else:
        return False

def get_links(url):
    possible_url = ['impressum.html', 'Impressum.html', 'impressum', 'about', 'about+us', 'aboutus', 'kontakt.html', 'kontakt']
    links = [(url + '/' + pos) for pos in possible_url]
    return links

def checkgender(text):
    # Create a gender detector
    d = gender.Detector()
    first = text.split(' ')
    genderfound = d.get_gender(first[0])
    name_gender = str(text) + ' - ' + genderfound
    print('Name-gender= ' + name_gender)
    return (name_gender, genderfound)

def getnames4(text):
    pattern1 = "([A-ZÄÖÜß][a-zäßöü]+\s)(von|Von|da|Da|de|De|d'|du|Della|del|Del|della|di|y|Y'|[A-Z].)(\s[A-ZÄÖÜß][a-zäßöü,]+|[A-ZÄÖÜß][a-zäßöü,]+)"  # Von/von--Good
    pattern2 = '([A-ZÄÖÜß][a-zäöüéàèéùâêßîôûçëïü]+[- ][A-ZÄÖÜß][a-zäßöüééàèùâêîôûçëïü]+)'  # -- 2words
    pattern3 = '([A-ZÄÖÜß][a-zäöüééàèùâßêîôûçëïü]+[- ][A-ZÄÖÜß][a-zäöüééàèùâêßîôûçëïü]+[ -][A-ZÄÖÜß][a-zäöüéàèùâêßîôûçëïü]+)'  # --3words
    pattern4 = '([A-ZÄÖÜß][a-zäöüéàèùâßêîôûçëïü]+ [- ][A-ZÄÖÜß][a-zäöüéàèéùâßêîôûçëïü]+[ -][A-ZÄÖÜß][a-zäöüééàèùâêîôûçßëïü]+[ -][A-ZÄÖÜß][a-zäöüéàèùâßêîéôûçëïü]+)'  # 4words
    pat_regex = re.compile("|".join("({})".format(x) for x in [pattern4, pattern3, pattern2, pattern1]))
    matches = pat_regex.findall(text)
    for_filter = list(set(matches))
    name = []
    genders = []
    for_filter2 = [list(set(x)) for x in for_filter if x]
    for elem in for_filter2:
        for sub in elem:
            if len(sub.split(' ')) > 1 and sub.split(' ')[0] != '' and sub.split(' ')[1] != '':
                print(sub)
                name.append(sub)
    print(name)
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = []
        for first_name in name:
            futures.append(
                executor.submit(
                    checkgender, text = first_name
                )
            )
        concurrent.futures.wait(futures)
        for future in futures:
            result = future.result()
            if result != None and result[1] != 'unknown':
                genders.append(result[0])
    return genders
def getalltext2(url, timeout):
    # Define the rate limit (requests per second)
    @sleep_and_retry
    @limits(calls=5, period=1)  # 5 requests per second
    # Define a retry decorator with exponential backoff
    @retry(wait_exponential_multiplier=1000, wait_exponential_max=10000, stop_max_attempt_number=5)
    def make_request(url):
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/74.0.3729.169 Safari/537.36'}
        session = requests.Session()
        html = session.get(url, headers=headers, timeout=timeout)
        html.raise_for_status()  # Check for HTTP errors
        return html
    try:
        html = make_request(url)
        soup = BeautifulSoup(html.content, 'html.parser')
        print('Found:' + url)
        Email = find_email(soup.text)
        Name = getnames4(soup.text)
        return (Email, Name)
    except requests.exceptions.RequestException as e:
        print(f"Request failed after retries: {e}")

def mainpage2(all_url, filename):
    results = []
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = []
        for url in all_url:
            # Submit tasks to the executor
            futures.append(executor.submit(getall3, url))
        concurrent.futures.wait(futures)
        for future in futures:
            result = future.result()
            if result != None:
                results.append(result)
    print(results)
    data = []
    email = [x[0] if len(list(x)) != 0 else None for x in results]
    name_gender = [y[1] if len(list(y)) != 0 else None for y in results]
    file_path = file_() + filename + '.csv'
    # Open the CSV file in write mode with a newline parameter
    with open(file_path, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            data.append(row)
    for i, record in enumerate(data):
        record['email'] = email[i]
        record['name-gender'] = name_gender[i]
    with open(file_path, mode='w', newline='', encoding='utf-8') as file:
        fieldnames = list(data[0].keys())  # Get the column names from the existing data

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()  # Write the header row with column names

        for record in data:
            writer.writerow(record)

def getall3(url_main):
    results = []
    if url_main == None:
        pass
    else:
        all_url = get_links(url_main)
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = []
            for url in all_url:
                # Submit tasks to the executor
                futures.append(executor.submit(getalltext2, url, 30))
            concurrent.futures.wait(futures)
            for future in futures:
                result = future.result()
                if result != None:
                    results.append(result)
    print(results)
    output_list = [sum(sublist, []) for sublist in zip(*results)]
    clean_list = ['; '.join(list(set(x))) for x in output_list]
    print(clean_list)
    return clean_list