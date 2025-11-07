# redmine_integration/redmine_client.py

#from redminelib import Redmine
#from decouple import config

#def get_redmine_client():
    #url = config('REDMINE_URL', default='http://localhost:3000')
    #api_key = config('REDMINE_API_KEY')
    #return Redmine(url, key=api_key)


from redminelib import Redmine
from decouple import config

def get_redmine_client():
    return Redmine(
        config('REDMINE_URL'),
        key=config('REDMINE_API_KEY')
    )

