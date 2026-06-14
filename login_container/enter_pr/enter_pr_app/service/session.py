from requests.adapters import HTTPAdapter
import requests

session = requests.Session()
adapter = HTTPAdapter(pool_connections=50, pool_maxsize=100)
session.mount('http://', adapter)