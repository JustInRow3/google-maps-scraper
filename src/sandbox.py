import misc
all_url = r'http://www.yoga-mobilemassage-shiatsu.com/impressum'
from retrying import retry
from ratelimit import limits, sleep_and_retry
import requests
from bs4 import BeautifulSoup

misc.getall3(all_url)
