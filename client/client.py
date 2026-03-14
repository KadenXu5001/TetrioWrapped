import requests
from requests.exceptions import HTTPError, Timeout
from configparser import ConfigParser
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

configParser = ConfigParser()
configParser.read("client-config.ini")

ENDPOINT = configParser.get("webserver", "endpoint")


def main() -> None:
    username = input("Please enter a Tetrio username:\n")
    results = getTetrioGameHistory(username)
    print(results)


@retry(stop=stop_after_attempt(3), 
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((ConnectionError, Timeout)),
        reraise=True)
def getTetrioGameHistory(username : str) -> dict:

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