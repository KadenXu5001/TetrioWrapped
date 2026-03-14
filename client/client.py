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
    username = input("Please enter a Tetrio rank:\n")
    results = getRankData(username)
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
    If the given username is not valid, an error of "no such username" is raised.
    """

    try:

        url = ENDPOINT + f"/getPrelimStats/{username}"

        response = requests.get(url)

        if (response.status_code == 200):
            return response.json()
        
        elif (response.status_code == 400):
            raise HTTPError("no such username")
            
        else:
            raise Exception(response.json()["message"])

    except Exception as err:

        print("ERROR: " + str(err))


# ————————————————————————————————————————————————————————————————————————————————————
# getRankData
# ————————————————————————————————————————————————————————————————————————————————————
@retry(stop=stop_after_attempt(3), 
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((ConnectionError, Timeout)),
        reraise=True)
def getRankData(rank : str) -> dict:

    """
    rank : The rank (X+, X, S+, S, S-, A+, A, A-, B+, B, B-, C+, C, C-, D+, D)
    
    Returns a tuple containing the name of the archetype most similar to the user and
    the calculated similarity between 0.0 and 1.0.
    """

    try:

        url = ENDPOINT + f"/getRankData/{rank.upper()}"

        response = requests.get(url)

        if (response.status_code == 200):
            return response.json()
        
        elif (response.status_code == 400):
            raise HTTPError("no such rank")
            
        else:
            raise Exception(response.json()["message"])

    except Exception as err:

        print("ERROR: " + str(err))


# ————————————————————————————————————————————————————————————————————————————————————
# getUserArchetype
# ————————————————————————————————————————————————————————————————————————————————————
@retry(stop=stop_after_attempt(3), 
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((ConnectionError, Timeout)),
        reraise=True)
def getUserArchetype(
        relativeAPM : float = 0.0,
        relativePPS : float = 0.0,
        relativeVS : float = 0.0,
        relativeGarbageSent : float = 0.0,
        relativeGarbageReceived : float = 0.0,
        relativeWins : float = 0.0
) -> tuple[str, float]:
    
    """
    relativeAPM : the difference of the user's APM and the average APM of all users
    relativePPS : the difference of the user's PPS and the average PPS of all users
    relativeVS : the difference of the user's VS and the average VS of all users
    relativeGarbageSent : the difference of the user's garbage sent and the average
    garbage sent of all users
    relativeGarbageReceived : the difference of the user's garbage received and the
    average garbage received of all users
    relativeWins : the difference of the user's win rate and the average win rate of
    all users
    
    Returns a tuple containing the name of the archetype most similar to the user and
    the calculated similarity between 0.0 and 1.0.
    """

    try:

        url = ENDPOINT + f"/getUserArchetype/{relativeAPM}/{relativePPS}/{relativeVS}/{relativeGarbageSent}/{relativeGarbageReceived}/{relativeWins}"

        response = requests.get(url)

        if (response.status_code == 200):
            results = response.json()
            return (results["archetype"], results["similarity"])
        
        elif (response.status_code == 400):
            raise HTTPError("invalid input")
            
        else:
            raise Exception(response.json()["message"])

    except Exception as err:

        print("ERROR: " + str(err))


main()