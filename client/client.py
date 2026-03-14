import requests
from requests.exceptions import HTTPError, Timeout
from configparser import ConfigParser
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

configParser = ConfigParser()
configParser.read("client-config.ini")

ENDPOINT = configParser.get("webserver", "endpoint")


def main() -> None:
    username = input("Please enter a Tetrio username:\n")
    results = getAggregatedUserStats(username)
    print(results)

# ————————————————————————————————————————————————————————————————————————————————————
# getAggregatedUserStats
# ————————————————————————————————————————————————————————————————————————————————————
@retry(stop=stop_after_attempt(3), 
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((ConnectionError, Timeout)),
        reraise=True)
def getAggregatedUserStats(username : str) -> dict:
    
    """
    username : a valid Tetrio username
    
    Returns data from Tetrio aggregated from all their played games.
    If the given username is not valid, an error of "no such username" is raised
    """

    try:

        url = ENDPOINT + "/getPrelimStats" + "/" + username

        response = requests.get(url)

        if (response.status_code == 200):
            return response.json()
        
        elif (response.status_code == 400):
            raise HTTPError("no such username")
            
        else:
            raise Exception(response.json()["message"])

    except Exception as err:

        print("ERROR: " + str(err))


main()